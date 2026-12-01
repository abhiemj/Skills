# Atlas AI: ITR filer skill for Claude Code

Atlas prepares your Indian income tax return (ITR-1 / ITR-2, salaried resident individuals) and fills
it on the official e-Filing portal, then **stops at the preview so you submit**.

![Atlas dashboard](docs/screenshots/01-dashboard-overview.jpg)

## What it does

1. **Year & form check.** Works out which return you can file today (on time or belated) and whether
   ITR-1 or ITR-2 fits. It stops and tells you to see a CA for business income, F&O, foreign assets,
   crypto, etc.
2. **Reads your documents locally.** Form 16, AIS/TIS, Form 26AS, interest certificates and capital-gain
   statements are read on your laptop. Nothing is uploaded anywhere.
3. **Compares every number.** Form 16 vs AIS vs 26AS vs your documents. A mismatch is flagged, and TDS
   missing from 26AS is a red flag (that credit won't be given).
4. **Calculates exactly.** Old vs new regime, HRA exemption, rebate, surcharge, cess and late fee, all in
   Python, not AI guesswork. 29 hand-checked tests (`tests/run_tests.py`).
5. **Fills the portal in Chrome** (via Claude in Chrome). **You** log in. Atlas checks every pre-filled
   section and changes only the values you approve.
6. **Stops at preview.** You tick the declaration, submit and e-verify.

![Atlas stops, you submit](docs/screenshots/07-portal-atlas-stops.jpg)

## Hard rules

- Never types your password, PAN, Aadhaar, bank account number or OTP.
- Never clicks Submit, Proceed to Validation, e-Verify or Pay.
- Every change to a portal value needs your OK.
- Documents and work files stay on your machine; the dashboard only listens on 127.0.0.1.

## Install

### Easiest: paste this into Claude Code

Open Claude Code (terminal, desktop app or VS Code) and paste:

```text
Install the "itr-filer" Claude Code skill (Atlas AI) for me:
1. Clone https://github.com/abhiemj/Skills.git into a temporary folder.
2. Copy its itr-filer folder to my personal skills folder: ~/.claude/skills/itr-filer
   (on Windows: %USERPROFILE%\.claude\skills\itr-filer). If it already exists, ask me before replacing it.
3. Install the Python packages it needs: pip install pypdf cryptography pdfplumber openpyxl
   (use python -m pip if pip isn't on PATH; tell me if Python 3 is missing).
4. Run its tests: python ~/.claude/skills/itr-filer/tests/run_tests.py and show me the result (should be 29/29).
5. Build the demo data with tests/make_demo.py, start the dashboard with
   scripts/dashboard.py <skill folder>/tests/demo-work in the background, and give me the link
   (http://127.0.0.1:8765) so I can press "Live demo".
6. Tell me whether the Claude in Chrome extension is connected (needed only for filling the portal).
7. Delete the temporary clone, then tell me how to start: type /itr-filer
   (restart Claude Code if the command doesn't show up).
Don't ask me for any PAN, password or tax documents during setup.
```

When it's done, type **`/itr-filer`** and point Atlas at a folder with your Form 16, AIS and 26AS.

### Manual install

```bash
git clone https://github.com/abhiemj/Skills.git
cp -r Skills/itr-filer ~/.claude/skills/
pip install pypdf cryptography pdfplumber openpyxl
```

Restart Claude Code, then type `/itr-filer` and point it at a folder with your tax documents.
Portal filling needs the Claude in Chrome extension. Without it, you still get the calculation,
mismatch report and a section-by-section fill plan you can follow by hand.

## Live dashboard and demo

```bash
python ~/.claude/skills/itr-filer/tests/make_demo.py
python ~/.claude/skills/itr-filer/scripts/dashboard.py ~/.claude/skills/itr-filer/tests/demo-work
```

Open http://127.0.0.1:8765 and press **● Live demo**. It replays a full run on **sample data**:
documents being read, the mismatch check row by row, the regime comparison, the portal steps and
the hand-off screen. The portal frames in the demo come from the official ITR-1 user manual on
incometax.gov.in (see `tests/demo-assets/portal/SOURCE.md`).

## Layout

```
SKILL.md                 instructions Claude follows
scripts/                 extract_docs, reconcile, tax_calc, hra_calc, build_fill_plan, dashboard, log_event
references/              tax rules per year, ITR form rules, documents, portal route
templates/               income profile schema
ui/dashboard.html        the live dashboard
tests/                   run_tests.py (29 tests), make_demo.py, demo assets
```

## Disclaimer

This is a preparation and form-filling assistant, **not tax advice** and not a substitute for a
chartered accountant. Tax rules change every year: check `references/tax_rules.md` against the
Income Tax Department before relying on it. You are responsible for what you submit.
