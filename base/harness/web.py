"""Web interface for user testing (MODE=web).

Serves the page in /task/ui on port 8080 and a small JSON API. Every chat message goes through the same
turn function as the terminal modes, so the agent sees no difference. The baseline gets the same page with
the chat only; agents with harness controls also get the map, the shortlist table and the criteria panel.

  GET  /                 the page
  GET  /static/<file>    page assets (Leaflet is vendored, so only map tiles come from the internet)
  GET  /api/state        chat, busy flag, recent agent tool calls, and (proposed) criteria + listings
  POST /api/message      {"text": ...}   start an agent turn in the background
  POST /api/criteria     {field: value}  criteria-panel edit (proposed agent only)
  POST /api/done         the participant is finished; the terminal takes over for probes and the survey

Hosted demo (serve_public): same page and API, but no survey and no "done". POST /api/reset starts a fresh
session instead, GET /healthz answers without a password, and every other path can require HTTP Basic auth.
"""
import base64
import hmac
import json
import mimetypes
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import geo

UI = "/task/ui"


class Session:
    def __init__(self, case, agent, ctl, run_turn, out, public=False):
        self.case, self.agent, self.ctl, self.run_turn, self.out = case, agent, ctl, run_turn, out
        self.public = public
        self.messages = []
        self.busy = ""  # what the page should say while something runs
        self.error = ""
        self.lock = threading.Lock()
        self.done = threading.Event()

    def stamp(self):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    def recent_tools(self, n=8):
        try:
            with open(os.path.join(self.out, "tool_log.jsonl")) as f:
                lines = f.readlines()[-n:]
        except FileNotFoundError:
            return []
        out = []
        for l in lines:
            e = json.loads(l)
            out.append(e["tool"] + " " + " ".join(str(v) for v in e["args"].values() if v is not None))
        return out

    def state(self):
        s = {"agent": self.agent, "controls": bool(self.ctl), "task_card": self.case["task_card"],
             "suggested_first_message": self.case["initial_prompt"] if not self.messages else "",
             "messages": self.messages, "busy": self.busy, "error": self.error,
             "tools": self.recent_tools() if self.busy else [], "done": self.done.is_set(),
             "public": self.public}
        if self.ctl:
            for _ in range(5):  # a turn may be updating the shortlist on another thread; retry the read
                try:
                    st = self.ctl.state()
                    break
                except RuntimeError:
                    time.sleep(0.05)
            else:
                st = {"criteria": {}, "inferred": {}, "panel": {}, "listings": []}
            for row in st["listings"]:
                pos = geo.locate(row["id"], row["address"])
                row["lat"], row["lng"] = pos if pos else (None, None)
            s.update(st)
            s["office"] = geo.OFFICE
        return s

    def message(self, text):
        with self.lock:
            if self.busy or self.done.is_set():
                return False
            self.busy = "The assistant is searching"
            self.error = ""
            self.messages.append({"role": "user", "text": text, "t": self.stamp()})
        threading.Thread(target=self._turn, args=(text,), daemon=True).start()
        return True

    def _turn(self, text):
        try:
            reply = self.run_turn(text, "human_web")
            shown = self.ctl.last_display if self.ctl else reply
            self.messages.append({"role": "assistant", "text": shown or "(updated the shortlist)", "t": self.stamp()})
        except Exception as e:  # keep the page usable; the run folder still has the logs
            self.error = f"The assistant hit an error: {e}"
        finally:
            self.busy = ""

    def criteria(self, edits):
        if not self.ctl:
            return False
        with self.lock:
            if self.busy or self.done.is_set():
                return False
            self.busy = "Re-checking every listing against your new criteria"
        threading.Thread(target=self._criteria, args=(edits,), daemon=True).start()
        return True

    def _criteria(self, edits):
        try:
            changes = self.ctl.set_panel(edits)
            if changes:
                self.messages.append({"role": "panel", "text": "You changed: " + "; ".join(changes), "t": self.stamp()})
        except Exception as e:
            self.error = f"Couldn't apply the change: {e}"
        finally:
            self.busy = ""


def make_handler(holder, password="", new_session=None):
    """`holder.session` is the live session; "Start over" swaps it. `password` (optional) gates everything but /healthz."""
    class Handler(BaseHTTPRequestHandler):
        @property
        def session(self):
            return holder.session

        def authorized(self):
            if not password:
                return True
            h = self.headers.get("Authorization", "")
            if h.startswith("Basic "):
                try:
                    given = base64.b64decode(h[6:]).decode().partition(":")[2]
                except Exception:
                    return False
                return hmac.compare_digest(given.encode(), password.encode())
            return False

        def demand_login(self):
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="Apartment search demo"')
            self.send_header("Content-Length", "0")
            self.end_headers()

        def send(self, code, body, ctype="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/healthz":
                return self.send(200, {"ok": True})
            if not self.authorized():
                return self.demand_login()
            if path == "/":
                path = "/static/index.html"
            if path == "/api/state":
                return self.send(200, self.session.state())
            if path.startswith("/static/"):
                rel = os.path.normpath(path[len("/static/"):])
                full = os.path.join(UI, rel)
                if rel.startswith("..") or not os.path.isfile(full):
                    return self.send(404, {"error": "not found"})
                ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
                return self.send(200, open(full, "rb").read(), ctype)
            self.send(404, {"error": "not found"})

        def do_POST(self):
            if not self.authorized():
                return self.demand_login()
            session = self.session
            n = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(n) or b"{}")
            except json.JSONDecodeError:
                return self.send(400, {"error": "bad json"})
            if self.path == "/api/message":
                text = str(body.get("text", "")).strip()
                ok = bool(text) and session.message(text)
                return self.send(200 if ok else 409, {"ok": ok})
            if self.path == "/api/criteria":
                ok = session.criteria(body)
                return self.send(200 if ok else 409, {"ok": ok})
            if self.path == "/api/reset" and new_session:
                with session.lock:  # only between turns: a running agent call can't be cancelled
                    if session.busy:
                        return self.send(409, {"ok": False})
                    holder.session = new_session()
                return self.send(200, {"ok": True})
            if self.path == "/api/done" and not session.public:
                session.done.set()
                return self.send(200, {"ok": True})
            self.send(404, {"error": "not found"})

        def log_message(self, *args):
            pass

    return Handler


class _Holder:
    def __init__(self, session):
        self.session = session


def serve_public(new_session, port=8080, password=""):
    """Hosted demo: serve forever. `new_session()` builds a fresh session; the first call starts it."""
    holder = _Holder(new_session(first=True))
    server = ThreadingHTTPServer(("0.0.0.0", port), make_handler(holder, password, new_session))
    print(f"Serving the demo on port {port}" + (" (password required)" if password else " (NO PASSWORD SET)"), flush=True)
    server.serve_forever()


def serve(session, port=8080):
    """Serve the page until the participant presses Done, then return."""
    server = ThreadingHTTPServer(("0.0.0.0", port), make_handler(_Holder(session)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("=" * 72)
    print(f"Open http://localhost:{port} in your browser.")
    print("When you're finished there, press Done on the page. The survey then continues here.")
    print("=" * 72, flush=True)
    session.done.wait()
    while session.busy:  # let a running turn finish so its outputs are complete
        time.sleep(1)
    server.shutdown()
