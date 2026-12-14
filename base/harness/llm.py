"""Where the model calls go: the local Ollama the original study used (the default), or a hosted
OpenAI-compatible API (Mixlayer) only when LLM_BACKEND=mixlayer is set (`./run.sh ... remote`, or the deployment).

Two kinds of caller:
  - the harness itself (criteria extraction, listing checks, the simulated user) calls `complete()`;
  - pi, the agent, runs as an unprivileged user with a bash tool. It must not be able to read the API key, so it
    never gets it. `start_proxy()` runs a tiny forwarder as root on 127.0.0.1 that adds the key, and pi talks to that.
"""
import copy
import http.client
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

API_KEY = os.environ.get("MIXLAYER_API_KEY", "")
CLOUD = os.environ.get("LLM_BACKEND", "ollama").lower() == "mixlayer"
if CLOUD and not API_KEY:
    raise SystemExit("LLM_BACKEND=mixlayer needs MIXLAYER_API_KEY in the environment.")
BASE_URL = os.environ.get("LLM_BASE_URL", "https://mixlayer.ai/v1").rstrip("/")
OLLAMA = os.environ.get("OLLAMA_URL", "http://host.docker.internal:11434")
CLOUD_MODEL = os.environ.get("MIXLAYER_MODEL", "qwen/qwen3.5-4b-free")
PROXY_PORT = 8766


def _strict(schema):
    """Hosted structured output wants additionalProperties:false on every object."""
    s = copy.deepcopy(schema)

    def walk(n):
        if isinstance(n, dict):
            if n.get("type") == "object" or "properties" in n:
                n.setdefault("additionalProperties", False)
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)
    walk(s)
    return s


def _post(url, body, headers, timeout, retries=4):
    """POST JSON; retry rate limits and server errors with backoff (the free model can be busy)."""
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == retries:
                raise
            wait = e.headers.get("Retry-After")
            time.sleep(min(float(wait), 30) if wait and wait.replace(".", "").isdigit() else 2 ** attempt)
        except (urllib.error.URLError, TimeoutError):
            if attempt == retries:
                raise
            time.sleep(2 ** attempt)


def complete(model, messages, schema=None, temperature=0, num_ctx=8192, timeout=300):
    """One chat completion, thinking off. Returns the message text; with `schema`, a JSON string matching it."""
    if CLOUD:
        body = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": 4096,
                "reasoning_effort": "none"}
        if schema:
            body["response_format"] = {"type": "json_schema",
                                       "json_schema": {"name": "out", "strict": True, "schema": _strict(schema)}}
        data = _post(f"{BASE_URL}/chat/completions", body,
                     {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}, timeout)
        return (data["choices"][0]["message"].get("content") or "").strip()
    body = {"model": model, "stream": False, "think": False, "messages": messages,
            "options": {"temperature": temperature, "num_ctx": num_ctx}}
    if schema:
        body["format"] = schema
    data = _post(f"{OLLAMA}/api/chat", body, {"Content-Type": "application/json"}, timeout, retries=0)
    return data["message"]["content"].strip()


# --- key-holding proxy for pi ------------------------------------------------

class _Proxy(BaseHTTPRequestHandler):
    """Forwards /v1/... to the hosted API with the key added, streaming the response back as it arrives."""

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n)
        up = urllib.parse.urlsplit(BASE_URL)
        path = up.path.rstrip("/") + self.path[len("/v1"):] if self.path.startswith("/v1") else None
        if path is None:
            self.send_error(404)
            return
        conn = http.client.HTTPSConnection(up.netloc, timeout=600) if up.scheme == "https" \
            else http.client.HTTPConnection(up.netloc, timeout=600)
        try:
            conn.request("POST", path, body, {"Content-Type": self.headers.get("Content-Type", "application/json"),
                                              "Accept": self.headers.get("Accept", "*/*"),
                                              "Authorization": f"Bearer {API_KEY}"})
            r = conn.getresponse()
            self.send_response(r.status)
            for h in ("Content-Type", "Retry-After"):
                if r.getheader(h):
                    self.send_header(h, r.getheader(h))
            self.send_header("Connection", "close")  # the body is streamed, so it ends when we close
            self.end_headers()
            while True:
                chunk = r.read1(8192)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except Exception as e:
            try:
                self.send_error(502, f"upstream error: {type(e).__name__}")
            except Exception:
                pass
        finally:
            conn.close()

    def log_message(self, *args):
        pass


def start_proxy():
    server = ThreadingHTTPServer(("127.0.0.1", PROXY_PORT), _Proxy)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def write_pi_config(home="/home/agent", owner="agent"):
    """Point pi at the proxy. Written at start-up so the model can be changed with an env var."""
    import pwd
    d = os.path.join(home, ".pi", "agent")
    os.makedirs(d, exist_ok=True)
    models = {"providers": {"mixlayer": {
        "baseUrl": f"http://127.0.0.1:{PROXY_PORT}/v1", "api": "openai-completions", "apiKey": "not-a-secret",
        "compat": {"supportsDeveloperRole": False, "supportsReasoningEffort": True},
        "models": [{"id": CLOUD_MODEL, "name": CLOUD_MODEL, "reasoning": True, "input": ["text"],
                    "contextWindow": 65536, "maxTokens": 8192}]}}}
    settings = {"defaultProvider": "mixlayer", "defaultModel": CLOUD_MODEL, "defaultThinkingLevel": "low",
                "quietStartup": True}
    for name, obj in (("models.json", models), ("settings.json", settings)):
        with open(os.path.join(d, name), "w") as f:
            json.dump(obj, f, indent=2)
    pw = pwd.getpwnam(owner)
    for root, _, files in os.walk(os.path.join(home, ".pi")):
        os.chown(root, pw.pw_uid, pw.pw_gid)
        for fn in files:
            os.chown(os.path.join(root, fn), pw.pw_uid, pw.pw_gid)
