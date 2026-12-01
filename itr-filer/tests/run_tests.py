"""Regression tests for the ITR filer scripts. Every expected value was worked out by hand.

Usage:  python tests/run_tests.py
Writes tests/results.json and tests/report.html (view it through the dashboard at /report).
Exit code 1 if any test fails.
"""
import copy
import datetime as dt
import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
from hra_calc import hra_exemption  # noqa: E402

TEMPLATE = json.loads((SKILL / "templates" / "income_profile.template.json").read_text(encoding="utf-8"))
results = []


def check(group, name, expected, actual, why=""):
    results.append({"group": group, "name": name, "expected": expected, "actual": actual,
                    "pass": expected == actual, "why": why})


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


def calc(profile):
    d = Path(tempfile.mkdtemp(prefix="itrtest_"))
    (d / "income_profile.json").write_text(json.dumps(profile), encoding="utf-8")
    r = run("tax_calc.py", d / "income_profile.json")
    if r.returncode:
        raise RuntimeError(r.stderr)
    return d, json.loads((d / "tax_computation.json").read_text(encoding="utf-8"))


def base(**kw):
    p = copy.deepcopy(TEMPLATE)
    p.update(kw)
    return p


# ---------------------------------------------------------------- tax math
p = base(filing_type="belated")
_, out = calc(p)
n = out["results"]["new"]
check("Tax math", "Belated, ₹12L salary: new regime only", ["new"], list(out["results"]))
check("Tax math", "Belated: total income", 1156000, n["total_income"], "12,00,000 − 75,000 + 31,000 other")
check("Tax math", "Belated: 87A rebate wipes tax", 0, n["total_tax_liability"])
check("Tax math", "Belated: refund after ₹5,000 late fee", 42000, n["net_refund"], "47,000 TDS − 5,000 fee")

p = base(filing_type="original")
p["salary"][0].update(gross_salary_17_1=1500000, exempt_hra_10_13a=120000, tds=150000)
_, out = calc(p)
check("Tax math", "₹15L: new regime tax", 102336, out["results"]["new"]["total_tax_liability"],
      "20,000 + 40,000 + 15%×2,56,000 = 98,400 + 4% cess")
check("Tax math", "₹15L: old regime tax", 171787, out["results"]["old"]["total_tax_liability"],
      "12,500 + 1,00,000 + 30%×1,75,600 = 1,65,180 + 4% cess")
check("Tax math", "₹15L: recommends new regime", "new", out["recommended_regime"])

p = base(filing_type="original")
p["salary"][0].update(gross_salary_17_1=1285000, tds=0, professional_tax=0)
p["other_sources"] = {"tds": 0}
p["deductions_old_regime"] = {}
_, out = calc(p)
check("Tax math", "Marginal relief at ₹12.10L income", 10400, out["results"]["new"]["total_tax_liability"],
      "tax capped at income above ₹12L (10,000) + cess")

p = base(filing_type="original")
p["salary"] = [{"employer": "video example", "gross_salary_17_1": 1201800, "tds": 100}]
p["other_sources"] = {"savings_interest": 745, "dividends": 299}
p["deductions_old_regime"] = {}
_, out = calc(p)
v = out["results"]["new"]
check("Tax math", "Walkthrough video case: slab tax", 52784, v["tax_on_normal_income"], "video shows ≈52,786 on ≈11.27L")
check("Tax math", "Walkthrough video case: refund", 100, v["net_refund"], "₹100 extra TDS comes back")

p = base(filing_type="original")
p["salary"] = [{"employer": "x", "gross_salary_17_1": 1075005, "tds": 0}]
p["other_sources"] = {}
_, out = calc(p)
check("Tax math", "s.288A rounding: ₹10,00,005 → ₹10,00,010", 1000010, out["results"]["new"]["total_income"])

# ---------------------------------------------------------------- HRA
h = hra_exemption(240000, 600000, 300000, True)
check("HRA calculator", "Metro: least of 2.4L / 2.4L / 3L", 240000, h["exemption"])
h = hra_exemption(240000, 600000, 200000, False)
check("HRA calculator", "Non-metro: rent − 10% limits it", 140000, h["exemption"], "2,00,000 − 60,000")
check("HRA calculator", "Non-metro: taxable HRA", 100000, h["taxable_hra"])
h = hra_exemption(240000, 600000, 0, True)
check("HRA calculator", "No rent paid → no exemption", 0, h["exemption"])
h = hra_exemption(300000, 400000, 360000, False)
check("HRA calculator", "40% of salary limits it", 160000, h["exemption"], "40% × 4,00,000")
check("HRA calculator", "Landlord-PAN warning above ₹1L rent", True, any("PAN" in x for x in h["notes"]))

p = base(filing_type="original")
p["salary"][0]["hra_calc"] = {"hra_received": 240000, "basic_da": 600000, "rent_paid": 300000, "metro": "Mumbai"}
_, out = calc(p)
o = out["results"]["old"]
check("HRA calculator", "HRA flows into old-regime income", 755600, o["total_income"],
      "12,00,000 − 2,40,000 HRA − 50,000 − 2,400 PT + 31,000 − 1,83,000 deductions")
check("HRA calculator", "Old-regime tax with HRA", 66165, o["total_tax_liability"])
check("HRA calculator", "HRA ignored under new regime", 1156000, out["results"]["new"]["total_income"])

# ---------------------------------------------------------------- reconciliation
d = Path(tempfile.mkdtemp(prefix="itrtest_"))
p = base()
(d / "income_profile.json").write_text(json.dumps(p), encoding="utf-8")
r = run("reconcile.py", d / "income_profile.json")
rec = json.loads((d / "reconciliation.json").read_text(encoding="utf-8"))
check("Mismatch check", "Finds FD-interest and bank-TDS gaps", 2, rec["mismatches"])
check("Mismatch check", "No red flag when 26AS ≥ claimed TDS", 0, r.returncode)
p["reconciliation"]["tds_salary"] = {"form16": 45000, "ais": 40000, "26as": 40000}
(d / "income_profile.json").write_text(json.dumps(p), encoding="utf-8")
r = run("reconcile.py", d / "income_profile.json")
rec = json.loads((d / "reconciliation.json").read_text(encoding="utf-8"))
check("Mismatch check", "RED FLAG: ₹5,000 TDS missing from 26AS", True, rec["red_flag"])
check("Mismatch check", "Red flag stops the run (exit 2)", 2, r.returncode)

# ---------------------------------------------------------------- checklist / fill plan
d, _ = calc(base(filing_type="original"))
r = run("build_fill_plan.py", d / "income_profile.json", "--regime", "new", "--form", "ITR-1")
plan = (d / "fill_plan.md").read_text(encoding="utf-8")
check("Checklist", "Regime radio spelled out: No = NEW", True, "No (= NEW regime)" in plan)
check("Checklist", "Nature of employment included", True, "Nature of employment" in plan)
check("Checklist", "Stops at preview (no submit step)", True, "Claude stops at **Preview Return**" in plan)
check("Checklist", "No identity numbers in plan", False, any(k in plan.lower() for k in ("aadhaar number", "account number:")))
d, _ = calc(base(filing_type="belated"))
r = run("build_fill_plan.py", d / "income_profile.json", "--regime", "old", "--form", "ITR-1")
check("Checklist", "Refuses old regime on a belated return", 1, r.returncode)

# ---------------------------------------------------------------- report
passed = sum(x["pass"] for x in results)
summary = {"run_at": dt.datetime.now().isoformat(timespec="seconds"), "passed": passed, "total": len(results),
           "results": results}
(HERE / "results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")


def inr(n):
    s = str(abs(n))
    head, tail = s[:-3], s[-3:]
    while len(head) > 2:
        tail = head[-2:] + "," + tail
        head = head[:-2]
    return ("−" if n < 0 else "") + "₹" + (head + "," + tail if head else tail)


def fmt(x):
    return inr(x) if isinstance(x, int) and not isinstance(x, bool) and abs(x) >= 100 else html.escape(str(x))


rows, last = [], None
for x in results:
    if x["group"] != last:
        rows.append(f'<tr class="grp"><td colspan="5">{html.escape(x["group"])}</td></tr>')
        last = x["group"]
    rows.append(f'<tr><td><span class="pill {"ok" if x["pass"] else "bad"}">{"PASS" if x["pass"] else "FAIL"}</span></td>'
                f'<td>{html.escape(x["name"])}</td><td class="num">{fmt(x["expected"])}</td>'
                f'<td class="num">{fmt(x["actual"])}</td><td class="why">{html.escape(x["why"])}</td></tr>')
page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ITR Filer tests</title><style>
:root{{--bg:#0b1020;--card:#121a2e;--line:#1f2a44;--text:#e6ebf5;--mute:#8b97b3;--ok:#22c55e;--bad:#ef4444;--acc:#7c9cff}}
body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.45 system-ui,Segoe UI,Roboto,sans-serif;padding:28px}}
h1{{margin:0 0 4px;font-size:22px}} .sub{{color:var(--mute);margin-bottom:18px}}
.big{{display:inline-flex;gap:10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 18px;margin-bottom:18px}}
.big b{{font-size:28px;color:{'var(--ok)' if passed == len(results) else 'var(--bad)'}}}
table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}}
td{{padding:9px 12px;border-top:1px solid var(--line);vertical-align:top}} .num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
.grp td{{background:#0f1730;color:var(--acc);font-weight:600;letter-spacing:.04em;text-transform:uppercase;font-size:12px}}
.why{{color:var(--mute);font-size:12.5px}} .pill{{font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px}}
.ok{{background:rgba(34,197,94,.15);color:var(--ok)}} .bad{{background:rgba(239,68,68,.15);color:var(--bad)}}
</style></head><body><h1>ITR Filer: automated test report</h1>
<div class="sub">Run {summary['run_at']} · expected values worked out by hand · scripts: tax_calc.py, hra_calc.py, reconcile.py, build_fill_plan.py</div>
<div class="big"><b>{passed}/{len(results)}</b><span>tests passed</span></div>
<table><tr><td></td><td><b>Test</b></td><td class="num"><b>Expected</b></td><td class="num"><b>Actual</b></td><td><b>Why</b></td></tr>{''.join(rows)}</table>
</body></html>"""
(HERE / "report.html").write_text(page, encoding="utf-8")
print(f"{passed}/{len(results)} passed")
for x in results:
    if not x["pass"]:
        print(f"FAIL [{x['group']}] {x['name']}: expected {x['expected']!r}, got {x['actual']!r}")
sys.exit(0 if passed == len(results) else 1)
