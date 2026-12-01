"""Fill a demo work folder so the dashboard can be previewed without anyone's real tax data.

  python tests/make_demo.py [--live]     # --live replays events slowly, as if the agent were working
  python scripts/dashboard.py tests/demo-work

All numbers come from the real scripts run on a SAMPLE profile. The dashboard shows a DEMO banner.
Portal corrections in the demo are illustrative events: no portal was touched.
"""
import copy
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
WD = HERE / "demo-work"
live = "--live" in sys.argv

shutil.rmtree(WD, ignore_errors=True)
WD.mkdir(parents=True)
(WD / "DEMO").write_text("sample data", encoding="utf-8")

p = copy.deepcopy(json.loads((SKILL / "templates" / "income_profile.template.json").read_text(encoding="utf-8")))
p["filing_type"] = "original"
p["salary"][0].update(employer="Sample Tech Pvt Ltd", gross_salary_17_1=1500000, tds=110000,
                      hra_calc={"hra_received": 240000, "basic_da": 600000, "rent_paid": 300000, "metro": "Mumbai"})
p["reconciliation"]["salary_gross"] = {"form16": 1500000, "ais": 1500000, "26as": 1500000}
p["reconciliation"]["tds_salary"] = {"form16": 110000, "ais": 110000, "26as": 110000}
(WD / "income_profile.json").write_text(json.dumps(p, indent=1), encoding="utf-8")


def run(*a):
    subprocess.run([sys.executable, *map(str, a)], check=False, capture_output=True)


def log(**kw):
    args = [SKILL / "scripts" / "log_event.py", WD]
    for k, v in kw.items():
        args += [f"--{k}", str(v)]
    run(*args)
    if live:
        time.sleep(1.6)


log(type="phase", phase=0, status="active", title="Checking which return you can file")
log(type="step", title="Original return, ITR-1", detail="Resident · salary + bank interest · no capital gains")
log(type="phase", phase=0, status="done", title="Year & form decided")
log(type="phase", phase=1, status="active", title="Reading your documents")
log(type="read", title="Form 16 read: Sample Tech Pvt Ltd", detail="Gross salary ₹15,00,000 · TDS ₹1,10,000 · HRA received ₹2,40,000")
log(type="read", title="AIS read", detail="Savings interest ₹8,000 · FD interest ₹21,500 · Dividends ₹3,000")
log(type="read", title="Form 26AS read", detail="TDS on salary ₹1,10,000 · TDS by bank ₹2,150")
log(type="phase", phase=1, status="done", title="3 documents read")
log(type="phase", phase=2, status="active", title="Building your income profile")
log(type="ask", title="Did your employer apply HRA in Form 16?", detail="You said no: rent receipts weren't submitted, so HRA will be calculated from rent paid (₹25,000/month, Mumbai)")
log(type="phase", phase=2, status="done", title="Profile confirmed by you")
log(type="phase", phase=3, status="active", title="Checking mismatches and calculating tax")
run(SKILL / "scripts" / "reconcile.py", WD / "income_profile.json")
log(type="warn", title="FD interest: AIS shows ₹1,500 more than your certificate", detail="Interest accrues every year even if not paid out. Reporting the AIS figure avoids a notice.")
run(SKILL / "scripts" / "tax_calc.py", WD / "income_profile.json")
tax = json.loads((WD / "tax_computation.json").read_text(encoding="utf-8"))
o, n = tax["results"]["old"], tax["results"]["new"]
hra = o["hra_calculation"][0]
log(type="calc", title=f"HRA exemption ₹{hra['exemption']:,}", detail=f"Least of: actual ₹{hra['a_actual_hra']:,} · rent − 10% ₹{hra['b_rent_minus_10pct']:,} · 50% of basic ₹{hra['c_pct_of_salary']:,}")
log(type="calc", title=f"Old regime tax ₹{o['total_tax_liability']:,} · New regime ₹{n['total_tax_liability']:,}",
    detail=f"Recommended: {tax['recommended_regime']} regime, saves ₹{tax.get('saving_vs_other_regime', 0):,}")
log(type="phase", phase=3, status="done", title="Calculation done")
log(type="phase", phase=4, status="active", title="Preparing the portal checklist")
run(SKILL / "scripts" / "build_fill_plan.py", WD / "income_profile.json", "--regime", tax["recommended_regime"], "--form", "ITR-1")
log(type="phase", phase=4, status="done", title="Checklist ready: 5 sections")
P = HERE / "demo-assets" / "portal"   # official ITR-1 user manual frames (see SOURCE.md)
img = lambda name: str(P / name)
log(type="phase", phase=5, status="active", title="Opening incometax.gov.in in Chrome")
log(type="ask", title="Please log in in the Chrome tab", detail="Atlas never types your password, PAN or OTP")
log(type="step", title="You're in. Going to e-File › Income Tax Returns › File Income Tax Return", image=img("01-efile-menu.png"))
log(type="step", title="Assessment year 2026-27 · Online mode", image=img("02-ay-online.png"))
log(type="step", title="Status: Individual", image=img("03-status.png"))
log(type="step", title="Form: ITR-1 → Let's Get Started", detail="Matches your income: salary + interest, under ₹50 lakh", image=img("05-lets-get-started.png"))
log(type="step", title="Reason: taxable income above the basic exemption limit", image=img("06-reason.png"))
log(type="section", section="Personal Information", status="checking", title="Checking personal information", image=img("08-personal-info.png"))
log(type="step", title="Nature of employment → Others · regime → No (= new)", detail="'Yes' would mean OLD regime, so Atlas reads it back", section="Personal Information", image=img("09-filing-type.png"))
log(type="step", title="Refund account: your pre-validated bank selected", detail="Account number is never typed by Atlas", section="Personal Information", image=img("10-bank.png"))
log(type="section", section="Personal Information", status="confirmed", title="Personal information confirmed")
log(type="section", section="Gross Total Income", status="checking", title="Comparing salary with Form 16", image=img("11-salary.png"))
log(type="fix", field="B1 Exempt allowance row (placeholder)", old="Sec 10(14) ₹0", new="deleted", source="not in Form 16", status="verified", title="Removed empty exemption row")
log(type="step", title="Checking other sources against AIS", section="Gross Total Income", image=img("12-other-sources.png"))
log(type="fix", field="B3 Interest from deposits", old="20,000", new="21,500", source="AIS SFT-005 (higher than bank certificate)", status="proposed", title="FD interest differs: change ₹20,000 → ₹21,500?")
log(type="fix", field="B3 Interest from deposits", status="approved", title="You approved the change")
log(type="fix", field="B3 Interest from deposits", status="verified", title="Read back from portal: ₹21,500 saved")
log(type="section", section="Gross Total Income", status="confirmed", title="Gross total income confirmed")
log(type="section", section="Total Deductions", status="checking", title="Checking deductions", image=img("13-deductions.png"))
log(type="section", section="Total Deductions", status="confirmed", title="New regime: nothing to add")
log(type="section", section="Tax Paid", status="checking", title="Matching TDS rows with 26AS", image=img("14-tax-paid.png"))
log(type="step", title="TDS1 salary ₹1,10,000 + TDS2 bank ₹2,150 match 26AS", section="Tax Paid")
log(type="section", section="Tax Paid", status="confirmed", title="Tax paid confirmed")
log(type="section", section="Total Tax Liability", status="checking", title="Comparing portal tax with our calculation", image=img("15-tax-liability.png"))
log(type="calc", title=f"Portal ₹{n['total_tax_liability']:,} = our ₹{n['total_tax_liability']:,} ✓", detail="Difference ₹0, within the ₹10 tolerance", section="Total Tax Liability")
log(type="section", section="Total Tax Liability", status="confirmed", title="Tax liability matches")
log(type="phase", phase=5, status="done", title="All 5 sections checked and confirmed")
log(type="phase", phase=6, status="active", title="Preview opened: nothing submitted")
log(type="step", title="Preview Return: refund shown, ready for you", image=img("16-preview.png"))
log(type="step", title="Atlas stops here", detail="Declaration, Proceed to Validation, submit and e-verify are yours", image=img("17-preview-submit.png"))
log(type="done", title=f"Ready for your review: refund ₹{n['net_refund']:,}",
    detail="You tick the declaration, submit and e-verify with Aadhaar OTP")

print(f"Demo work folder ready: {WD}")
