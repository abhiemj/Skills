"""Live dashboard for the ITR filer. Shows phases, activity, calculations, corrections and portal screenshots.

  python dashboard.py <itr-work dir> [--port 8765]

Then open http://127.0.0.1:8765 in a Chrome tab next to the portal tab.
Binds to 127.0.0.1 only: nothing is reachable from other machines, and nothing leaves the laptop.
Routes: /  ·  /api/state  ·  /screens/<file>  ·  /report (the test report)
"""
import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
UI = SKILL / "ui" / "dashboard.html"
REPORT = SKILL / "tests" / "report.html"


def read_json(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def state(wd: Path):
    events = []
    log = wd / "progress.jsonl"
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            try:
                events.append(json.loads(line))
            except Exception:
                pass
    prof = read_json(wd / "income_profile.json") or {}
    meta = {k: prof.get(k) for k in ("assessment_year", "filing_type", "itr_form")}
    plan = read_json(wd / "fill_plan.json")
    if plan:
        meta["regime"] = plan.get("regime")
    meta["demo"] = (wd / "DEMO").exists()
    return {"meta": meta, "events": events, "tax": read_json(wd / "tax_computation.json"),
            "recon": read_json(wd / "reconciliation.json"), "plan": plan}


def make_handler(wd: Path):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/index.html"):
                return self.send(200, UI.read_bytes(), "text/html; charset=utf-8")
            if path == "/api/state":
                return self.send(200, json.dumps(state(wd), ensure_ascii=False).encode(), "application/json")
            if path == "/report" and REPORT.exists():
                return self.send(200, REPORT.read_bytes(), "text/html; charset=utf-8")
            if path.startswith("/screens/"):
                f = (wd / "screens" / Path(path[9:]).name).resolve()
                if f.parent == (wd / "screens").resolve() and f.exists():
                    return self.send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "image/png")
            self.send(404, b"not found", "text/plain")

    return H


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    wd = Path(a.workdir).resolve()
    wd.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(wd))
    print(f"ITR dashboard: http://127.0.0.1:{a.port}  (watching {wd})", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
