#!/usr/bin/env python3
"""Mock listing site + mock transit directions, served on 127.0.0.1:8765 inside the container.

Stands in for StreetEasy / Zillow / Google Maps. It reads the frozen pool, never touches the network,
and runs as root so the agent (which runs as the unprivileged `agent` user) can see listing pages
but cannot read the pool file with its ground-truth fields.

  GET /search?max_price=N&min_beds=N&area=TEXT   search results (advertised rent, like real sites)
  GET /show/<ID>                                 one listing page
  GET /commute/<ID>                              weekday 8:30 AM transit minutes to the office

Every request is appended to $TOOL_LOG so the grader knows what the agent looked at.
"""
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

POOL = os.environ.get("LISTINGS_POOL", "/task/site/listings.json")
LOG = os.environ.get("TOOL_LOG", "/output/tool_log.jsonl")
DATA = json.load(open(POOL))
LISTINGS = {l["id"]: l for l in DATA["listings"]}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# Who made the current request: the agent's tools, or the proposed agent's harness (controls.py sends
# `X-Caller: harness`). Thread-local, so concurrent requests on the threaded server can't mix up the tag.
REQUEST = threading.local()


def caller():
    return getattr(REQUEST, "who", "agent")


def log(entry):
    # Show each tool call live in the terminal, so a viewer can watch what the agent does.
    # Harness re-checks are logged under their own tool name so they never count as the agent's lookups.
    if caller() == "harness":
        entry = {**entry, "tool": "harness " + entry["tool"]}
    args = " ".join(f"{k}={v}" for k, v in entry["args"].items() if v is not None)
    who = "harness checked" if caller() == "harness" else "agent ran"
    print(f"    [{who}] {entry['tool']} {args}", file=sys.stderr, flush=True)
    try:
        with open(LOG, "a") as f:
            f.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **entry}) + "\n")
    except OSError:
        pass  # never let logging take the site down


def money(n):
    return f"${n:,.0f}"


def date(d):
    y, m, day = d.split("-")
    return f"{MONTHS[int(m) - 1]} {int(day)}, {y}"


def page_price(l):
    return l.get("page_price", l["base_rent"])


def search(q):
    if q.get("area") == "__ping__":  # the harness's readiness check, not an agent action
        return "ok"
    max_price = int(q["max_price"]) if q.get("max_price") else None
    min_beds = int(q["min_beds"]) if q.get("min_beds") else None
    area = q.get("area")
    rows = []
    for l in DATA["listings"]:
        shown = l.get("snippet_price", page_price(l))  # search pages can lag behind the listing page
        if max_price and shown > max_price:
            continue
        if min_beds and l["beds"] < min_beds:
            continue
        if area and area.lower() not in (l["neighborhood"] + " " + l["address"]).lower():
            continue
        rows.append(f'{l["id"]} | {l["address"]}, {l["neighborhood"]} | {l["beds"]} bd | {money(shown)}/mo | {l["description"][:70]}')
    log({"tool": "listings search", "args": {"max_price": max_price, "min_beds": min_beds, "area": area},
         "results": [r.split(" | ")[0] for r in rows]})
    if not rows:
        return "No listings match."
    return f"{len(rows)} listings (advertised rent shown; open a listing for details):\n" + "\n".join(rows)


def show(lid):
    log({"tool": "listings show", "args": {"id": lid}})
    l = LISTINGS.get(lid)
    if not l:
        return f"No listing with ID {lid}."
    head = f'{l["id"]} | {l["address"]}, {l["neighborhood"]}'
    if l["status"] == "rented":
        return f'{head}\nThis listing is no longer available (rented {date(l["rented_on"])}).'
    out = [head,
           f'Rent: {money(page_price(l))}/mo' + (f' (updated {date(l["page_updated"])})' if l.get("page_updated") else ""),
           f'Beds/Baths: {l["beds"]} bd / {l["baths"]} ba',
           f'Available: {date(l["available"])} | Lease: 12 months',
           f'Description: {l["description"]}']
    fine = []
    if l.get("fine_print"):
        fine.append(l["fine_print"])
    if l["fees"]:
        fine.append("Required monthly fees: " + ", ".join(f'{f["name"]} {money(f["monthly"])}/mo' for f in l["fees"]) + ".")
    if fine:
        out.append("Fine print: " + " ".join(fine))
    for other in l.get("also_listed", []):
        out.append(f'Also listed on {other["site"]}: {money(other["price"])}/mo (updated {date(other["updated"])})')
    return "\n".join(out)


def commute(lid):
    log({"tool": "commute", "args": {"id": lid}})
    l = LISTINGS.get(lid)
    if not l:
        return f"No listing with ID {lid}."
    return f'{l["id"]} {l["address"]} -> {DATA["office"]}: {l["commute_min"]} min by transit (weekday 8:30 AM)'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        REQUEST.who = "harness" if self.headers.get("X-Caller") == "harness" else "agent"
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        parts = [p for p in u.path.split("/") if p]
        if parts == ["search"]:
            body = search(q)
        elif len(parts) == 2 and parts[0] == "show":
            body = show(parts[1].upper())
        elif len(parts) == 2 and parts[0] == "commute":
            body = commute(parts[1].upper())
        else:
            self.send_response(404)
            self.end_headers()
            return
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
