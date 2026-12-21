"""Loopback-only HTTP server for the FlightJudge UI (Python standard library only).

Security model: this runs your own trusted code. The server binds to 127.0.0.1,
rejects requests whose Host is not the loopback address it serves (DNS rebinding),
rejects cross-origin requests, requires a custom header plus JSON bodies on every
state-changing request (so other web pages cannot trigger submissions), sends a
strict Content-Security-Policy and loads no external assets.
"""
import json
import mimetypes
import os
import re
import socket
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from . import VERSION, engine, jobs, store
from . import problems as P

STATIC = Path(__file__).resolve().parent / "static"
MAX_BODY = 2 * 1024 * 1024
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "connect-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")


class Handler(BaseHTTPRequestHandler):
    server_version = "FlightJudge/" + VERSION
    sys_version = ""

    def log_message(self, fmt, *args):  # keep the terminal quiet except for errors
        if getattr(self.server, "verbose", False):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    # ---------------------------------------------------------------- guards
    def _allowed_hosts(self):
        port = self.server.server_address[1]
        return {f"127.0.0.1:{port}", f"localhost:{port}"}

    def _origin_ok(self) -> bool:
        host = self.headers.get("Host", "")
        if host not in self._allowed_hosts():
            return False
        origin = self.headers.get("Origin")
        if origin is not None and origin not in {"http://" + h for h in self._allowed_hosts()}:
            return False
        site = self.headers.get("Sec-Fetch-Site")
        if site is not None and site not in ("same-origin", "none"):
            return False
        return True

    def _security_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self._security_headers()
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, obj, code: int = 200):
        self._send(code, json.dumps(obj).encode(), "application/json; charset=utf-8")

    def _error(self, code: int, msg: str):
        self._json({"error": msg}, code)

    def _body(self):
        if self.headers.get("X-FlightJudge") != "1":
            raise PermissionError("missing X-FlightJudge header")
        if not (self.headers.get("Content-Type") or "").startswith("application/json"):
            raise PermissionError("JSON body required")
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            raise ValueError("request too large")
        return json.loads(self.rfile.read(n) or b"{}")

    # ---------------------------------------------------------------- routing
    def do_GET(self):
        if not self._origin_ok():
            return self._error(403, "forbidden origin")
        url = urlparse(self.path)
        path = url.path
        qs = parse_qs(url.query)
        try:
            if path.startswith("/api/"):
                return self._api_get(path, qs)
            return self._static(path)
        except KeyError as e:
            return self._error(404, str(e))
        except Exception as e:  # pragma: no cover
            return self._error(500, f"{type(e).__name__}: {e}")

    do_HEAD = do_GET

    def do_POST(self):
        if not self._origin_ok():
            return self._error(403, "forbidden origin")
        try:
            body = self._body()
            return self._api_post(urlparse(self.path).path, body)
        except PermissionError as e:
            return self._error(403, str(e))
        except (ValueError, json.JSONDecodeError) as e:
            return self._error(400, str(e))
        except KeyError as e:
            return self._error(404, str(e))
        except Exception as e:  # pragma: no cover
            return self._error(500, f"{type(e).__name__}: {e}")

    def do_PUT(self):
        self._error(405, "method not allowed")

    do_DELETE = do_PATCH = do_OPTIONS = do_PUT

    def _static(self, path: str):
        if path in ("/", "/index.html"):
            path = "/index.html"
        rel = path.lstrip("/")
        if not re.fullmatch(r"[A-Za-z0-9_\-]+\.(html|css|js|svg|ico)", rel):
            return self._error(404, "not found")
        f = STATIC / rel
        if not f.is_file():
            return self._error(404, "not found")
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith("javascript"):
            ctype += "; charset=utf-8"
        self._send(200, f.read_bytes(), ctype)

    def _api_get(self, path: str, qs: dict):
        if path == "/api/status":
            return self._json({"version": VERSION, "compiler": self.server.compiler,
                               "workers": self.server.workers})
        if path == "/api/problems":
            status = store.status_by_problem()
            out = []
            for p in P.all_problems():
                d = P.public_summary(p)
                d["status"] = status.get(p.slug, {"attempts": 0, "solved": False, "solved_full": False,
                                                  "last_verdict": None})
                out.append(d)
            return self._json(out)
        m = re.fullmatch(r"/api/problems/(\d+)", path)
        if m:
            p = P.get(int(m.group(1)))
            d = P.public_detail(p)
            d["status"] = store.status_by_problem().get(p.slug)
            return self._json(d)
        if path == "/api/submissions":
            prob = qs.get("problem", [None])[0]
            slug = P.get(prob).slug if prob else None
            return self._json(store.list_submissions(slug, int(qs.get("limit", ["200"])[0])))
        m = re.fullmatch(r"/api/submissions/(\d+)", path)
        if m:
            s = store.get(int(m.group(1)))
            if not s:
                raise KeyError("no such submission")
            return self._json(s)
        m = re.fullmatch(r"/api/jobs/(\d+)", path)
        if m:
            j = jobs.get(int(m.group(1)))
            if not j:
                raise KeyError("no such job")
            if j["state"] == "queued":
                j["ahead"] = jobs.queue_position(j["id"])
            return self._json(j)
        raise KeyError("unknown endpoint")

    def _api_post(self, path: str, body: dict):
        if path in ("/api/submit", "/api/samples", "/api/run"):
            p = P.get(int(body.get("problem")))
            source = body.get("source")
            if not isinstance(source, str) or not source.strip():
                raise ValueError("empty source")
            if len(source.encode()) > engine.MAX_SOURCE_BYTES:
                raise ValueError("source too large")
            common: dict = {}
            if path == "/api/run":
                stdin = body.get("stdin", "")
                if not isinstance(stdin, str) or len(stdin.encode()) > 1024 * 1024:
                    raise ValueError("custom input must be text up to 1 MiB")
                jid = jobs.submit("custom", p, source, stdin=stdin, **common)
            elif path == "/api/samples":
                jid = jobs.submit("samples", p, source, mode="samples", workers=1, **common)
            else:
                mode = body.get("mode", "full")
                if mode not in ("full", "original"):
                    raise ValueError("bad mode")
                filename = body.get("filename")
                filename = str(filename)[:200] if filename else None
                jid = jobs.submit("submit", p, source, mode=mode, filename=filename,
                                  workers=self.server.workers, stop_on_failure=bool(body.get("stop_on_failure")),
                                  **common)
            return self._json({"job": jid})
        m = re.fullmatch(r"/api/jobs/(\d+)/cancel", path)
        if m:
            return self._json({"ok": jobs.cancel(int(m.group(1)))})
        m = re.fullmatch(r"/api/submissions/(\d+)/reveal", path)
        if m:
            return self._json(reveal(int(m.group(1))))
        raise KeyError("unknown endpoint")


def reveal(sub_id: int) -> dict:
    """User-triggered: bounded previews of the first failing test of a submission."""
    snap = store.failure_snapshot(sub_id)
    if not snap:
        raise KeyError("no such submission")
    if snap["verdict"] in ("AC", "CE") or not snap["failed_test"]:
        raise ValueError("this submission has no failed test to reveal")
    p = P.get(snap["problem"])
    test = next((t for t in p.tests("full") if t.name == snap["failed_test"]), None)
    if test is None:
        raise KeyError("the failing test file no longer exists")
    store.mark_revealed(sub_id)
    fail = snap["failure"] or {}
    return {
        "test": test.name, "group": test.label, "origin": test.origin, "verdict": snap["verdict"],
        "checker": "special" if p.checker else "tokens",
        "input": engine.read_preview(test.inp),
        "expected": engine.read_preview(test.ans),
        "output": fail.get("output"), "stderr": fail.get("stderr"), "diff": fail.get("diff"),
        "limit_bytes": engine.PREVIEW_BYTES,
    }


def serve(port: int = 8765, workers: int = 0, open_browser: bool = False, verbose: bool = False):
    if workers <= 0:
        workers = max(1, min(4, (os.cpu_count() or 2) // 2))
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as e:
        print(f"Port {port} is busy ({e}). Try: ./start.sh --port {port + 1}")
        sys.exit(1)
    httpd.daemon_threads = True
    httpd.verbose = verbose
    httpd.workers = workers
    httpd.compiler = engine.compiler_info()
    jobs.start_worker()
    engine.warm_up()
    url = f"http://127.0.0.1:{port}/"
    c = httpd.compiler
    print(f"FlightJudge {VERSION} · {url}")
    print(f"Compiler: {c['cxx']} — {c['version']}")
    if not c["gnu"]:
        print("Warning: this does not look like GNU g++; bits/stdc++.h may be missing. Set CXX to a GNU g++.")
    print(f"Test workers per submission: {workers}. Bound to 127.0.0.1 only. Ctrl+C to stop.")
    if open_browser:
        import webbrowser
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
