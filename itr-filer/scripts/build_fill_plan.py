"""Turn the income profile + tax computation into a section-by-section portal fill plan.

Usage:  python build_fill_plan.py <income_profile.json> --regime new|old --form ITR-1|ITR-2

Run tax_calc.py first. Writes fill_plan.md and fill_plan.json next to the profile. The plan is
also usable by hand if browser automation isn't available.
"""
import argparse
import json
from pathlib import Path


def r(x):
    return f"₹{float(x or 0):,.0f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("profile")
    ap.add_argument("--regime", choices=["new", "old"], required=True)
    ap.add_argument("--form", choices=["ITR-1", "ITR-2"], required=True)
    a = ap.parse_args()
    p = Path(a.profile)
    prof = json.loads(p.read_text(encoding="utf-8"))
    comp_path = p.parent / "tax_computation.json"
    comp = json.loads(comp_path.read_text(encoding="utf-8")) if comp_path.exists() else None
    if comp and a.regime not in comp["results"]:
        raise SystemExit(f"tax_computation.json has no {a.regime} regime result (belated returns are new-only).")
    res = comp["results"][a.regime] if comp else None

    sections = []
    # 1. Personal information
    sections.append({"section": "Personal Information", "fields": [
        {"field": "Nature of employment", "value": prof.get("taxpayer", {}).get("nature_of_employment", "Others"),
         "note": "Private sector = Others."},
        {"field": "Filing in response to notice?", "value": "OFF"},
        {"field": "Opt out of new tax regime?", "value": "Yes (= OLD regime)" if a.regime == "old" else "No (= NEW regime)",
         "note": "Inverted wording: Yes = old, No = new. Old regime only on a return filed by the due date (s.139(1))."},
        {"field": "Filing section", "value": "139(4) belated" if prof.get("filing_type") == "belated" else "139(1) original",
         "note": "The portal selects it; just check."},
        {"field": "Return filed by representative?", "value": "No"},
        {"field": "Bank account for refund", "value": "user picks a pre-validated account",
         "note": "Never type account numbers."},
        {"field": "Name / address / contact", "value": "check only", "note": "Profile data; the user edits in My Profile."},
    ]})
    # 2. Gross total income
    f = []
    for i, s in enumerate(prof.get("salary", []), 1):
        f += [
            {"field": f"Employer {i}: {s.get('employer','')}: Salary 17(1)", "value": r(s.get("gross_salary_17_1")), "source": s.get("source")},
            {"field": f"Employer {i}: Perquisites 17(2)", "value": r(s.get("perquisites_17_2")), "source": s.get("source")},
            {"field": f"Employer {i}: Profit in lieu 17(3)", "value": r(s.get("profit_in_lieu_17_3")), "source": s.get("source")},
        ]
        if a.regime == "old":
            f += [
                {"field": f"Employer {i}: Exempt HRA 10(13A)", "value": r(s.get("exempt_hra_10_13a")), "source": s.get("source")},
                {"field": f"Employer {i}: Exempt LTA 10(5)", "value": r(s.get("exempt_lta_10_5")), "source": s.get("source")},
                {"field": f"Employer {i}: Professional tax 16(iii)", "value": r(s.get("professional_tax")), "source": s.get("source")},
            ]
    f.append({"field": "Standard deduction 16(ia)", "value": "auto (portal)", "note": "₹75,000 new / ₹50,000 old"})
    hp = prof.get("house_property", {}) or {}
    if hp.get("type", "none") != "none":
        f += [{"field": "B2 House property: address", "value": hp.get("address", ""), "source": hp.get("source")},
              {"field": "B2 Owner / co-owner share", "value": f"{hp.get('owner', 'self')} / {hp.get('co_owner_share_pct', 100)}%"},
              {"field": "B2 Type of house property", "value": hp["type"], "source": hp.get("source")},
              {"field": "B2 Tenant name", "value": hp.get("tenant_name", ""), "note": "Tenant PAN/Aadhaar: the USER types them, only if the tenant deducted TDS."},
              {"field": "B2 Rent received", "value": r(hp.get("rent_received")), "source": hp.get("source")},
              {"field": "B2 Municipal tax paid", "value": r(hp.get("municipal_tax_paid")), "source": hp.get("source")},
              {"field": "B2 Home loan: lender type / loan details", "value": f"{hp.get('lender_type', '')} · {hp.get('loan_sanction_date', '')} · {r(hp.get('loan_amount'))}"},
              {"field": "B2 Interest on home loan 24(b) paid this FY", "value": r(hp.get("home_loan_interest")), "source": hp.get("source")}]
    os_ = prof.get("other_sources", {}) or {}
    for k, label in [("savings_interest", "Interest from savings account"), ("deposit_interest", "Interest from deposits"),
                     ("dividends", "Dividend income"), ("family_pension", "Family pension"), ("other", "Any other income")]:
        if os_.get(k):
            f.append({"field": f"Other sources: {label}", "value": r(os_[k]), "source": os_.get("source")})
    for ex in prof.get("exempt_income", []) or []:
        if ex.get("amount"):
            f.append({"field": f"C3 Exempt income: {ex.get('category')}", "value": r(ex["amount"]), "source": ex.get("source")})
    cg = prof.get("capital_gains", {}) or {}
    if a.form == "ITR-1" and cg.get("ltcg_112a"):
        f.append({"field": "LTCG u/s 112A (ITR-1 allows up to ₹1.25 lakh)", "value": r(cg["ltcg_112a"]), "source": cg.get("source")})
    if a.form == "ITR-2":
        for k, label in [("stcg_111a", "Schedule CG: STCG 111A (equity, STT paid)"), ("ltcg_112a", "Schedule 112A: LTCG equity"),
                         ("stcg_other_slab", "Schedule CG: other STCG (slab rate)"), ("ltcg_other_12_5", "Schedule CG: other LTCG")]:
            if cg.get(k):
                f.append({"field": label, "value": r(cg[k]), "source": cg.get("source"),
                          "note": "ITR-2 needs scrip-wise / ISIN-wise rows for 112A. Enter from the broker statement."})
    sections.append({"section": "Gross Total Income", "fields": f})
    # 3. Deductions
    f = []
    if res:
        for k, v in res["deductions"].items():
            label = k.replace("_", "(") + ")" if "_" in k else k
            f.append({"field": f"Section {label}", "value": r(v)})
    if not f:
        f.append({"field": "No deductions", "value": "—", "note": "New regime allows almost none."})
    sections.append({"section": "Total Deductions", "fields": f})
    # 4. Tax paid
    tds = [{"field": f"TDS on salary: {s.get('employer','')}", "value": r(s.get("tds")), "note": "should be pre-filled from 26AS"}
           for s in prof.get("salary", [])]
    if os_.get("tds"):
        tds.append({"field": "TDS other than salary (bank etc.)", "value": r(os_["tds"]), "note": "should be pre-filled from 26AS"})
    tp = prof.get("taxes_paid", {}) or {}
    for k in ("tcs", "advance_tax", "self_assessment_tax"):
        if tp.get(k):
            tds.append({"field": k.replace("_", " ").title(), "value": r(tp[k])})
    sections.append({"section": "Tax Paid", "fields": tds})
    # 5. Liability check
    if res:
        sections.append({"section": "Total Tax Liability (check only)", "fields": [
            {"field": "Total income", "value": r(res["total_income"])},
            {"field": "Total tax liability", "value": r(res["total_tax_liability"])},
            {"field": "Taxes paid", "value": r(res["taxes_paid"])},
            {"field": "Late fee 234F", "value": r(res["late_fee_234f"])},
            {"field": "Net payable", "value": r(res["net_payable"])},
            {"field": "Net refund", "value": r(res["net_refund"])},
        ]})

    out = {"assessment_year": prof.get("assessment_year"), "form": a.form, "regime": a.regime, "sections": sections}
    (p.parent / "fill_plan.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    md = [f"# Fill plan: {a.form}, AY {prof.get('assessment_year')}, {a.regime} regime", "",
          "For each section, compare the portal's pre-filled value with the value below. Change only what differs, "
          "and only after the user approves. Then click **Confirm** for the section.", ""]
    for s in sections:
        md += [f"## {s['section']}", "", "| Field | Value | Source / note |", "|---|---:|---|"]
        for fl in s["fields"]:
            md.append(f"| {fl['field']} | {fl['value']} | {fl.get('source') or ''} {fl.get('note') or ''} |")
        md.append("")
    md += ["## Stop here", "Claude stops at **Preview Return**. The user ticks the declaration, clicks Proceed to "
           "Validation → Proceed to Verification, pays any tax and e-verifies."]
    (p.parent / "fill_plan.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Fill plan written: {p.parent / 'fill_plan.md'}")


if __name__ == "__main__":
    main()
