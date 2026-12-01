"""Append one event to the live dashboard's activity log.

Claude calls this at every meaningful moment so the user can watch the work in the dashboard.

  python log_event.py <itr-work dir> --type TYPE --title "..." [options]

TYPE: phase | step | read | ask | calc | fix | section | warn | screenshot | done | error
  phase       --phase N --status active|done        (N = 0..6, see PHASES in dashboard.html)
  fix         --field F --old X --new Y --source S --status proposed|approved|applied|verified|rejected
  section     --section "Gross Total Income" --status open|checking|confirmed
  screenshot  --image <png/jpg path>                (copied into itr-work/screens/)

Privacy: never pass PAN, Aadhaar, account numbers, passwords or OTPs in any argument.
Crop or skip screenshots that show them.
"""
import argparse
import datetime as dt
import json
import re
import shutil
from pathlib import Path

ID_PATTERNS = [re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),        # PAN
               re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b"),     # Aadhaar
               re.compile(r"\b\d{9,18}\b")]                   # account-number-like


def scrub(s):
    if s is None:
        return None
    s = str(s)
    for p in ID_PATTERNS:
        s = p.sub("[hidden]", s)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--type", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--detail")
    ap.add_argument("--phase", type=int)
    ap.add_argument("--status")
    ap.add_argument("--field")
    ap.add_argument("--old")
    ap.add_argument("--new")
    ap.add_argument("--source")
    ap.add_argument("--section")
    ap.add_argument("--image")
    a = ap.parse_args()
    wd = Path(a.workdir)
    wd.mkdir(parents=True, exist_ok=True)
    ev = {"ts": dt.datetime.now().isoformat(timespec="seconds"), "type": a.type,
          "title": scrub(a.title), "detail": scrub(a.detail), "phase": a.phase, "status": a.status,
          "field": scrub(a.field), "old": scrub(a.old), "new": scrub(a.new), "source": scrub(a.source),
          "section": a.section}
    if a.image:
        src = Path(a.image)
        if src.exists():
            (wd / "screens").mkdir(exist_ok=True)
            name = dt.datetime.now().strftime("%H%M%S_") + re.sub(r"[^\w.-]", "_", src.name)
            shutil.copy(src, wd / "screens" / name)
            ev["image"] = name
    ev = {k: v for k, v in ev.items() if v is not None}
    with open(wd / "progress.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    print("logged:", ev["type"], "-", ev["title"])


if __name__ == "__main__":
    main()
