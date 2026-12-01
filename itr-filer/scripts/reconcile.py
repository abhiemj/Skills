"""Compare the same figures as reported by Form 16, AIS, 26AS and the user's own documents.

Usage:  python reconcile.py <income_profile.json>

Reads profile["reconciliation"] = {item: {source: amount, ...}} and writes reconciliation.md
next to the profile. Prints the flag count. Exit code 2 when there is a red flag (TDS claimed
that 26AS does not show), so Claude cannot miss it.
"""
import json
import sys
from pathlib import Path

TOLERANCE = 100

ADVICE = {
    "salary_gross": "If AIS shows more salary than Form 16, check for a second employer or arrears. "
                    "Report the true total; if AIS is wrong, give feedback on it in the AIS portal.",
    "tds_salary": "Only TDS shown in 26AS gets credited. If Form 16 shows more, ask the employer "
                  "to correct their TDS return (24Q) before filing.",
    "savings_interest": "Report the AIS figure unless you have a bank certificate showing otherwise. "
                        "Under-reporting interest is the most common reason for notices.",
    "deposit_interest": "FD/RD interest is taxable every year as it accrues, even if not paid out. "
                        "Use the higher of AIS and the bank certificate, or give AIS feedback.",
    "dividends": "Report the AIS dividend total (it is reported by companies and registrars).",
    "tds_other": "Claim only what 26AS shows. If the bank deducted more, ask it to fix its 26Q return.",
    "capital_gains": "Match the broker / CAMS-KFintech capital-gains statement to AIS SFT entries. "
                     "AIS shows sale value, not gain. Compare sale values, not gains.",
}


def main():
    p = Path(sys.argv[1])
    prof = json.loads(p.read_text(encoding="utf-8"))
    rec = {k: v for k, v in (prof.get("reconciliation") or {}).items() if not k.startswith("_")}
    rows, flags, red = [], 0, False
    for item, by_src in rec.items():
        vals = {s: float(v) for s, v in by_src.items() if v is not None}
        if len(vals) < 2:
            rows.append((item, vals, "only one source; nothing to compare", ""))
            continue
        hi, lo = max(vals.values()), min(vals.values())
        if hi - lo <= TOLERANCE:
            rows.append((item, vals, "OK", ""))
            continue
        flags += 1
        status = f"MISMATCH ₹{hi - lo:,.0f}"
        if item.startswith("tds") and "26as" in vals:
            claimed = max(v for s, v in vals.items() if s != "26as")
            if claimed - vals["26as"] > TOLERANCE:
                status = f"RED FLAG: ₹{claimed - vals['26as']:,.0f} of TDS is not in 26AS"
                red = True
        rows.append((item, vals, status, ADVICE.get(item, "Use the department's figure (AIS/26AS) "
                                                          "unless you have proof it is wrong.")))

    srcs = sorted({s for _, v, _, _ in rows for s in v})
    md = ["# Reconciliation: Form 16 vs AIS vs 26AS vs your documents", "",
          f"Tolerance ₹{TOLERANCE}. {flags} item(s) differ." + (" **Red flag present.**" if red else ""), "",
          "| Item | " + " | ".join(srcs) + " | Status |", "|---|" + "---:|" * len(srcs) + "---|"]
    for item, vals, status, _ in rows:
        md.append(f"| {item} | " + " | ".join(f"₹{vals[s]:,.0f}" if s in vals else "—" for s in srcs)
                  + f" | {status} |")
    md += ["", "## What to do"]
    for item, _, status, adv in rows:
        if adv:
            md.append(f"- **{item}** ({status}): {adv}")
    if not flags:
        md.append("- Nothing to fix. All sources agree.")
    (p.parent / "reconciliation.md").write_text("\n".join(md), encoding="utf-8")
    (p.parent / "reconciliation.json").write_text(json.dumps({
        "tolerance": TOLERANCE, "mismatches": flags, "red_flag": red,
        "rows": [{"item": i, "values": v, "status": s, "advice": adv} for i, v, s, adv in rows]},
        indent=2, ensure_ascii=False), encoding="utf-8")
    # tell the live dashboard, which animates the comparison row by row
    import datetime as dt
    srcs = sorted({s for _, v, _, _ in rows for s in v})
    ev = {"ts": dt.datetime.now().isoformat(timespec="seconds"), "type": "compare",
          "title": "Comparing every number, line by line",
          "detail": f"{len(rows)} items · {' vs '.join({'form16': 'Form 16', 'ais': 'AIS', '26as': '26AS', 'user_docs': 'your docs'}.get(s, s) for s in srcs)} ·{flags} mismatch{'es' if flags != 1 else ''}"
                    + (" · RED FLAG" if red else "")}
    with open(p.parent / "progress.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    print(f"{flags} mismatch(es){'; RED FLAG' if red else ''}. Report: {p.parent / 'reconciliation.md'}")
    sys.exit(2 if red else 0)


if __name__ == "__main__":
    main()
