"""The website: everything the owner looks at, in one place.

    python3 web/server.py          →  http://localhost:8780

/             the pages (web/page/)
/api/status   everything the pages show (web/status.py), built afresh on every request
/data/...     films and pictures from data/ (a film is sent in pieces when the browser asks for a piece)

This computer can reach it, and the owner's own devices on Tailscale (web/site.toml `tailscale`): the same port on
this computer's Tailscale address. Nobody else: it does not listen on the home network."""
import importlib, json, mimetypes, re, shutil, socketserver, subprocess, sys, threading, tomllib
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "web"))
import status                                    # noqa: E402

PAGE, DATA = ROOT / "web" / "page", ROOT / "data"


class Handler(BaseHTTPRequestHandler):
    server_version = "robot-web"

    def log_message(self, *a):                   # quiet: the terminal is not where anything is read
        pass

    def send(self, code, body, kind):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def file(self, base, rel):
        path = (base / rel).resolve()
        if base.resolve() not in path.parents or not path.is_file():
            return self.send(404, b"not found", "text/plain")
        size = path.stat().st_size
        kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        lo, hi = 0, size - 1
        if m and (m[1] or m[2]):                 # a piece of a film
            lo = int(m[1]) if m[1] else max(0, size - int(m[2]))
            hi = min(int(m[2]), size - 1) if m[1] and m[2] else size - 1
            if lo > hi:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                return self.end_headers()
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {lo}-{hi}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(hi - lo + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store" if base == PAGE else "max-age=3600")
        self.end_headers()
        if self.command != "HEAD":
            with path.open("rb") as f:
                f.seek(lo)
                self.wfile.write(f.read(hi - lo + 1))

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        try:
            if path == "/api/status":
                for name in ("sim.world.groups", "robot.grip.levels", "status"):     # read the code afresh too, so a
                    importlib.reload(sys.modules[name])                              # change shows without a restart
                return self.send(200, json.dumps(status.build()).encode(), "application/json")
            if path.startswith("/data/"):
                return self.file(DATA, path[len("/data/"):])
            return self.file(PAGE, "index.html" if path == "/" else path.lstrip("/"))
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:                   # a broken data file: say so on the page instead of hanging
            self.send(500, json.dumps({"error": f"{type(e).__name__}: {e}"}).encode(), "application/json")

    do_HEAD = do_GET


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def tailscale():
    """This computer's address on the owner's Tailscale, or None (not installed, or switched off). Only asked for."""
    tool = shutil.which("tailscale") or next((p for p in ("/usr/local/bin/tailscale", "/opt/homebrew/bin/tailscale",
                                                         "/Applications/Tailscale.app/Contents/MacOS/Tailscale") if Path(p).exists()), None)
    try:
        return subprocess.run([tool, "ip", "-4"], capture_output=True, text=True, timeout=5).stdout.split()[0] if tool else None
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return None


def main():
    s = tomllib.loads((ROOT / "web" / "site.toml").read_text())["server"]
    also = tailscale() if s.get("tailscale") else None
    if also:
        try:
            threading.Thread(target=Server((also, s["port"]), Handler).serve_forever, daemon=True).start()
            print(f"http://{also}:{s['port']} (the owner's devices on Tailscale)", flush=True)
        except OSError as e:                     # (the address is not up: the site still runs on this computer)
            print(f"not on Tailscale: {e}", flush=True)
    with Server((s["host"], s["port"]), Handler) as httpd:
        print(f"http://localhost:{s['port']}", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
