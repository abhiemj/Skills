"""HRA exemption u/s 10(13A), old regime only.

Exemption = least of:
  (a) actual HRA received
  (b) rent paid − 10% of salary (basic + DA forming part of retirement benefits)
  (c) 50% of salary if the rented house is in a metro (Delhi, Mumbai, Kolkata, Chennai), else 40%
computed for the months the person actually lived in rented accommodation and got HRA.

Usage as a CLI:
  python hra_calc.py --hra 240000 --basic-da 600000 --rent 300000 --metro yes [--months 12]
Imported by tax_calc.py when a salary block has an "hra_calc" object.
"""
import argparse
import json

METROS = {"delhi", "new delhi", "mumbai", "kolkata", "chennai"}


def hra_exemption(hra_received, basic_da, rent_paid, metro, months=12):
    """All amounts are for the period covered by `months` (normally the full year's totals)."""
    hra_received, basic_da, rent_paid = float(hra_received or 0), float(basic_da or 0), float(rent_paid or 0)
    a = hra_received
    b = max(rent_paid - 0.10 * basic_da, 0)
    c = (0.50 if metro else 0.40) * basic_da
    exempt = max(min(a, b, c), 0)
    which = {a: "actual HRA received", b: "rent paid − 10% of basic+DA", c: f"{'50' if metro else '40'}% of basic+DA"}
    notes = []
    if rent_paid > 100000:
        notes.append("Rent above ₹1 lakh a year: the landlord's PAN is needed (give it to the employer / keep for records).")
    if rent_paid == 0:
        notes.append("No rent paid, so no HRA exemption. All HRA received is taxable.")
    return {
        "months": months,
        "a_actual_hra": round(a), "b_rent_minus_10pct": round(b), "c_pct_of_salary": round(c),
        "metro": bool(metro),
        "exemption": round(exempt),
        "limited_by": which.get(exempt, "—") if exempt else ("no rent" if rent_paid == 0 else "—"),
        "taxable_hra": round(max(hra_received - exempt, 0)),
        "notes": notes,
    }


def is_metro(city_or_flag):
    if isinstance(city_or_flag, bool):
        return city_or_flag
    s = str(city_or_flag).strip().lower()
    return s in ("yes", "y", "true", "1") or s in METROS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hra", type=float, required=True, help="HRA received in the year")
    ap.add_argument("--basic-da", type=float, required=True, help="basic + DA (retirement-linked) for the year")
    ap.add_argument("--rent", type=float, required=True, help="rent paid in the year")
    ap.add_argument("--metro", required=True, help="yes/no or the city name")
    ap.add_argument("--months", type=int, default=12)
    a = ap.parse_args()
    print(json.dumps(hra_exemption(a.hra, a.basic_da, a.rent, is_metro(a.metro), a.months), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
