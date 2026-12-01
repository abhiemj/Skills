"""Old vs new regime tax computation for salaried resident individuals (ITR-1 / ITR-2 scope).

Usage:  python tax_calc.py <income_profile.json> [--out-dir DIR]

Writes tax_computation.json and tax_computation.md next to the profile (or into --out-dir).
Every rupee figure Claude quotes to the user must come from this output, never from
mental arithmetic.

Simplifications (stated in the report too): no s.89 relief, no s.234B/234C interest, no
clubbing, no losses carried forward, no agricultural-income rate aggregation. s.234A interest
and the s.234F late fee are estimated for belated returns.
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hra_calc import hra_exemption, is_metro  # noqa: E402

# ---------------------------------------------------------------------------
# Rules per assessment year. "verified" says how each year's numbers were checked;
# SKILL.md Phase 0 says to re-verify against official CBDT sources if not "official".
# Slabs: list of (upper_limit, rate); None = no upper limit.
# ---------------------------------------------------------------------------
NEW_SLABS_2025 = [(400000, 0.0), (800000, 0.05), (1200000, 0.10), (1600000, 0.15),
                  (2000000, 0.20), (2400000, 0.25), (None, 0.30)]
OLD_SLABS = {
    "below60": [(250000, 0.0), (500000, 0.05), (1000000, 0.20), (None, 0.30)],
    "60to80": [(300000, 0.0), (500000, 0.05), (1000000, 0.20), (None, 0.30)],
    "above80": [(500000, 0.0), (1000000, 0.20), (None, 0.30)],
}
COMMON_2025 = {
    "old": {"slabs": OLD_SLABS, "std_deduction": 50000, "rebate_limit": 500000, "rebate_max": 12500,
            "surcharge": [(5000000, 0.10), (10000000, 0.15), (20000000, 0.25), (50000000, 0.37)],
            "family_pension_cap": 15000, "self_occupied_interest_cap": 200000,
            "employer_nps_pct": 0.10, "rebate_on_special_rate": True},
    "new": {"slabs": NEW_SLABS_2025, "std_deduction": 75000, "rebate_limit": 1200000, "rebate_max": 60000,
            "surcharge": [(5000000, 0.10), (10000000, 0.15), (20000000, 0.25)],
            "family_pension_cap": 25000, "self_occupied_interest_cap": 0,
            "employer_nps_pct": 0.14, "rebate_on_special_rate": False},
    "cess": 0.04,
    "stcg_111a_rate": 0.20,
    "ltcg_112a_rate": 0.125,
    "ltcg_112a_exempt": 125000,
    "ltcg_other_rate": 0.125,
    "special_surcharge_cap": 0.15,
}
RULES = {
    # FY 2025-26. Finance Act 2025. Secondary sources agree; re-verify on incometax.gov.in.
    "2026-27": {**COMMON_2025, "verified": "secondary-sources-2026-12"},
    # Tax year 2026-27 under the Income-tax Act 2025. Sources say Finance Act 2026 kept rates unchanged.
    "2027-28": {**COMMON_2025, "verified": "secondary-sources-2026-12"},
}

DED_CAPS_OLD = {"80C": 150000, "80CCD_1B": 50000, "80D": 100000}


def slab_tax(income, slabs):
    tax, lower = 0.0, 0
    for upper, rate in slabs:
        if income <= lower:
            break
        top = income if upper is None else min(income, upper)
        tax += (top - lower) * rate
        if upper is None:
            break
        lower = upper
    return tax


def basic_exemption(slabs):
    return slabs[0][0] if slabs[0][1] == 0 else 0


def num(d, k):
    v = d.get(k, 0) if isinstance(d, dict) else 0
    return float(v or 0)


def compute(profile, regime, R):
    rr = R[regime]
    age = profile.get("taxpayer", {}).get("age_category", "below60")
    slabs = rr["slabs"][age] if isinstance(rr["slabs"], dict) else rr["slabs"]
    lines = []  # (label, amount) for the report

    # ---- Salary ------------------------------------------------------------
    sal_gross = sal_exempt = prof_tax = emp_nps = 0.0
    hra_details = []
    for s in profile.get("salary", []):
        sal_gross += num(s, "gross_salary_17_1") + num(s, "perquisites_17_2") + num(s, "profit_in_lieu_17_3")
        if regime == "old":
            hra = num(s, "exempt_hra_10_13a")
            h = s.get("hra_calc")
            if h and not hra:  # employer didn't apply HRA → compute it from rent receipts
                d = hra_exemption(h.get("hra_received"), h.get("basic_da"), h.get("rent_paid"),
                                  is_metro(h.get("metro", False)), h.get("months", 12))
                d["employer"] = s.get("employer", "")
                hra_details.append(d)
                hra = d["exemption"]
            sal_exempt += hra + num(s, "exempt_lta_10_5") + num(s, "exempt_other_10")
            prof_tax += num(s, "professional_tax")
        emp_nps += num(s, "employer_nps_80ccd2")
    has_salary = sal_gross > 0
    std = min(rr["std_deduction"], max(sal_gross - sal_exempt, 0)) if has_salary else 0
    salary_income = max(sal_gross - sal_exempt - std - min(prof_tax, 2500), 0)
    lines += [("Gross salary (17(1)+17(2)+17(3))", sal_gross), ("Less: s.10 exemptions", -sal_exempt),
              ("Less: standard deduction", -std), ("Less: professional tax", -min(prof_tax, 2500)),
              ("Income from salary", salary_income)]

    # ---- House property ----------------------------------------------------
    hp = profile.get("house_property", {}) or {}
    hp_type = hp.get("type", "none")
    hp_income = 0.0
    if hp_type == "let_out":
        nav = max(num(hp, "rent_received") - num(hp, "municipal_tax_paid"), 0)
        hp_income = nav * 0.70 - num(hp, "home_loan_interest")
        if regime == "new":
            hp_income = max(hp_income, 0)  # loss not set off under new regime
        else:
            hp_income = max(hp_income, -200000)
    elif hp_type == "self_occupied" and regime == "old":
        hp_income = -min(num(hp, "home_loan_interest"), rr["self_occupied_interest_cap"])
    lines.append(("Income from house property", hp_income))

    # ---- Other sources -----------------------------------------------------
    os_ = profile.get("other_sources", {}) or {}
    fam = num(os_, "family_pension")
    fam_net = fam - min(fam / 3, rr["family_pension_cap"])
    other_income = (num(os_, "savings_interest") + num(os_, "deposit_interest") + num(os_, "dividends")
                    + num(os_, "other") + fam_net)
    lines.append(("Income from other sources", other_income))

    # ---- Capital gains -----------------------------------------------------
    cg = profile.get("capital_gains", {}) or {}
    stcg_111a = num(cg, "stcg_111a")
    ltcg_112a_gross = num(cg, "ltcg_112a")
    ltcg_112a = max(ltcg_112a_gross - R["ltcg_112a_exempt"], 0)
    ltcg_other = num(cg, "ltcg_other_12_5")
    stcg_slab = num(cg, "stcg_other_slab")

    gti_normal = salary_income + hp_income + other_income + stcg_slab
    gti = gti_normal + stcg_111a + ltcg_112a_gross + ltcg_other
    lines.append(("Gross total income", gti))

    # ---- Chapter VI-A deductions -------------------------------------------
    ded = {}
    if regime == "old":
        d = profile.get("deductions_old_regime", {}) or {}
        for k, v in d.items():
            if k in ("source",) or not isinstance(v, (int, float)):
                continue
            ded[k] = min(float(v), DED_CAPS_OLD.get(k, float(v)))
        senior = age in ("60to80", "above80")
        if senior:
            ded["80TTB"] = min(num(os_, "savings_interest") + num(os_, "deposit_interest"), 50000)
        else:
            ded["80TTA"] = min(num(os_, "savings_interest"), 10000)
    basic_sal = sum(num(s, "gross_salary_17_1") for s in profile.get("salary", []))
    ded["80CCD_2"] = min(emp_nps, basic_sal * rr["employer_nps_pct"]) if emp_nps else 0
    total_ded = min(sum(ded.values()), max(gti_normal, 0))  # deductions don't reduce special-rate CG
    for k, v in ded.items():
        if v:
            lines.append((f"Deduction {k}", -v))

    normal_ti = max(gti_normal - total_ded, 0)
    total_income = normal_ti + stcg_111a + ltcg_112a_gross + ltcg_other
    total_income = math.floor(total_income / 10 + 0.5) * 10  # s.288A: nearest ₹10, .5 rounds up
    lines.append(("Total income (rounded)", total_income))

    # ---- Tax on normal income + special-rate income ------------------------
    shortfall = max(basic_exemption(slabs) - normal_ti, 0)  # residents: adjust against special incomes
    adj_111a = max(stcg_111a - shortfall, 0); shortfall = max(shortfall - stcg_111a, 0)
    adj_112a = max(ltcg_112a - shortfall, 0); shortfall = max(shortfall - ltcg_112a, 0)
    adj_oth = max(ltcg_other - shortfall, 0)
    tax_normal = slab_tax(normal_ti, slabs)
    tax_special = adj_111a * R["stcg_111a_rate"] + adj_112a * R["ltcg_112a_rate"] + adj_oth * R["ltcg_other_rate"]

    # ---- Rebate s.87A (with new-regime marginal relief) -------------------
    rebate = 0.0
    rebate_base = tax_normal + (adj_111a * R["stcg_111a_rate"] if rr["rebate_on_special_rate"] else 0)
    if profile.get("taxpayer", {}).get("resident", True) and total_income <= rr["rebate_limit"]:
        rebate = min(rebate_base, rr["rebate_max"])
    elif regime == "new" and normal_ti > rr["rebate_limit"]:
        excess = normal_ti - rr["rebate_limit"]
        if tax_normal > excess:  # marginal relief: tax on normal income capped at the excess
            rebate = tax_normal - excess
    tax_after_rebate = max(tax_normal + tax_special - rebate, 0)

    # ---- Surcharge with marginal relief ------------------------------------
    surcharge = 0.0
    for limit, rate in reversed(rr["surcharge"]):
        if total_income > limit:
            normal_part = max(tax_after_rebate - tax_special, 0)
            sp_rate = min(rate, R["special_surcharge_cap"])
            surcharge = normal_part * rate + tax_special * sp_rate
            # marginal relief: tax+surcharge can't exceed tax at the threshold + income above it
            idx = [l for l, _ in rr["surcharge"]].index(limit)
            prev_rate = rr["surcharge"][idx - 1][1] if idx > 0 else 0
            tax_at_limit = slab_tax(limit, slabs) * (1 + prev_rate)
            cap = tax_at_limit + (total_income - limit)
            if tax_after_rebate + surcharge > cap:
                surcharge = max(cap - tax_after_rebate, 0)
            break
    cess = (tax_after_rebate + surcharge) * R["cess"]
    total_tax = tax_after_rebate + surcharge + cess

    # ---- Taxes paid --------------------------------------------------------
    tp = profile.get("taxes_paid", {}) or {}
    tds = sum(num(s, "tds") for s in profile.get("salary", [])) + num(os_, "tds")
    paid = tds + num(tp, "tcs") + num(tp, "advance_tax") + num(tp, "self_assessment_tax")

    late_fee = interest_234a = 0.0
    if profile.get("filing_type") == "belated":
        late_fee = 1000 if total_income <= 500000 else 5000
        if total_income <= basic_exemption(slabs):
            late_fee = 0
    net_before_fees = round(total_tax) - paid
    if profile.get("filing_type") == "belated" and net_before_fees > 0:
        months = profile.get("months_late", 5)  # Aug..Dec = 5 months by default
        interest_234a = math.floor(net_before_fees / 100) * 100 * 0.01 * months
    net = net_before_fees + late_fee + interest_234a

    return {
        "regime": regime,
        "gross_total_income": round(gti),
        "deductions": {k: round(v) for k, v in ded.items() if v},
        "total_deductions": round(total_ded),
        "total_income": round(total_income),
        "tax_on_normal_income": round(tax_normal),
        "tax_on_special_rate_income": round(tax_special),
        "rebate_87a": round(rebate),
        "surcharge": round(surcharge),
        "cess": round(cess),
        "total_tax_liability": round(total_tax),
        "taxes_paid": round(paid),
        "late_fee_234f": round(late_fee),
        "interest_234a_estimate": round(interest_234a),
        "net_payable": round(net) if net > 0 else 0,
        "net_refund": round(-net) if net < 0 else 0,
        "lines": [(k, round(v)) for k, v in lines],
        "hra_calculation": hra_details,
    }


def money(x):
    s = f"{abs(int(x)):,}"
    return ("-₹" if x < 0 else "₹") + s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("profile")
    ap.add_argument("--out-dir")
    a = ap.parse_args()
    p = Path(a.profile)
    profile = json.loads(p.read_text(encoding="utf-8"))
    ay = profile.get("assessment_year")
    if ay not in RULES:
        sys.exit(f"No tax rules for AY {ay}. Add them to RULES (see SKILL.md Phase 0).")
    R = RULES[ay]
    belated = profile.get("filing_type") == "belated"
    regimes = ["new"] if belated else ["old", "new"]
    res = {r: compute(profile, r, R) for r in regimes}
    best = min(res, key=lambda r: res[r]["net_payable"] - res[r]["net_refund"])
    out = {"assessment_year": ay, "rules_verified": R["verified"], "filing_type": profile.get("filing_type"),
           "recommended_regime": best, "results": res}
    if len(res) == 2:
        out["saving_vs_other_regime"] = abs((res["old"]["net_payable"] - res["old"]["net_refund"])
                                            - (res["new"]["net_payable"] - res["new"]["net_refund"]))
    od = Path(a.out_dir) if a.out_dir else p.parent
    od.mkdir(parents=True, exist_ok=True)
    (od / "tax_computation.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [f"# Tax computation — AY {ay}", "",
          f"Filing type: **{profile.get('filing_type')}** · Rules check: `{R['verified']}`", ""]
    if belated:
        md += ["> Belated return: the old regime is not available, so only the new regime is computed.", ""]
    keys = [("gross_total_income", "Gross total income"), ("total_deductions", "Deductions (Chapter VI-A)"),
            ("total_income", "Total income"), ("tax_on_normal_income", "Tax on slab income"),
            ("tax_on_special_rate_income", "Tax on capital gains (special rates)"), ("rebate_87a", "Rebate s.87A"),
            ("surcharge", "Surcharge"), ("cess", "Health & education cess 4%"),
            ("total_tax_liability", "Total tax liability"), ("taxes_paid", "TDS/TCS/advance tax paid"),
            ("late_fee_234f", "Late fee s.234F"), ("interest_234a_estimate", "Interest s.234A (estimate)"),
            ("net_payable", "**Net payable**"), ("net_refund", "**Net refund**")]
    md.append("| Item | " + " | ".join(f"{r.title()} regime" for r in res) + " |")
    md.append("|---|" + "---:|" * len(res))
    for k, label in keys:
        md.append(f"| {label} | " + " | ".join(money(res[r][k]) for r in res) + " |")
    md += ["", f"**Recommended: {best} regime**"
           + (f": saves {money(out['saving_vs_other_regime'])}" if "saving_vs_other_regime" in out else ""), ""]
    for d in res.get("old", {}).get("hra_calculation", []):
        md += [f"## HRA exemption u/s 10(13A): {d['employer']} (old regime)", "",
               "| Limit | Amount |", "|---|---:|",
               f"| (a) Actual HRA received | {money(d['a_actual_hra'])} |",
               f"| (b) Rent paid − 10% of basic+DA | {money(d['b_rent_minus_10pct'])} |",
               f"| (c) {'50' if d['metro'] else '40'}% of basic+DA ({'metro' if d['metro'] else 'non-metro'}) | {money(d['c_pct_of_salary'])} |",
               f"| **Exempt (least of a, b, c)** | **{money(d['exemption'])}**, limited by {d['limited_by']} |",
               f"| Taxable HRA | {money(d['taxable_hra'])} |", ""] + [f"> {n}" for n in d["notes"]] + [""]
    for r in res:
        md += [f"## Working: {r} regime", "", "| Line | Amount |", "|---|---:|"]
        md += [f"| {k} | {money(v)} |" for k, v in res[r]["lines"]]
        md.append("")
    md += ["## Not included", "s.89 relief, s.234B/234C interest, clubbing, carried-forward losses. "
           "s.234A is an estimate. The portal's own computation at 'Total Tax Liability' is final; "
           "a difference of more than ₹10 means a figure was entered differently."]
    (od / "tax_computation.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("assessment_year", "recommended_regime")} |
                     {r: {k: res[r][k] for k in ("total_income", "total_tax_liability", "taxes_paid",
                                                 "net_payable", "net_refund")} for r in res}, indent=2))


if __name__ == "__main__":
    main()
