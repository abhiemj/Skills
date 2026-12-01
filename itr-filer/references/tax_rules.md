# Tax rules by year

`scripts/tax_calc.py` → `RULES` holds the numbers the calculator uses. This file explains them.
Before using a year, check its status. If it is not `official`, confirm it against incometax.gov.in
or the CBDT/Finance Act text and update both this file and `RULES`.

| AY (old naming) | FY / tax year | Status | Checked |
|---|---|---|---|
| 2026-27 | FY 2025-26 | secondary sources agree (Finance Act 2025) | 2026-12-01 |
| 2027-28 | Tax year 2026-27 (Income-tax Act 2025) | secondary sources say rates unchanged by Finance Act 2026 | 2026-12-01 |

The Income-tax Act 2025 replaces the 1961 Act from 1 April 2026 and renumbers sections (for example,
the rebate is no longer called "87A"). The portal and forms for tax year 2026-27 may use the new
numbers. Map them when that season's forms are released, which is expected around April–May 2027.

## New regime (default), same for both years above

| Total income | Rate |
|---|---|
| up to ₹4,00,000 | nil |
| ₹4,00,001 – 8,00,000 | 5% |
| ₹8,00,001 – 12,00,000 | 10% |
| ₹12,00,001 – 16,00,000 | 15% |
| ₹16,00,001 – 20,00,000 | 20% |
| ₹20,00,001 – 24,00,000 | 25% |
| above ₹24,00,000 | 30% |

- Standard deduction (salary/pension): ₹75,000
- Rebate: up to ₹60,000 if total income ≤ ₹12,00,000 (resident individuals), with marginal relief
  just above ₹12 lakh. Not available against tax on special-rate capital gains (111A / 112A).
- Allowed: standard deduction, employer NPS 80CCD(2) up to 14% of salary, family pension
  deduction (₹25,000 cap), Agniveer 80CCH, let-out property interest (loss not set off).
- Not allowed: HRA/LTA exemption, professional tax, 80C, 80D, 80TTA/TTB, self-occupied home-loan interest.
- Surcharge: 10% above ₹50 lakh, 15% above ₹1 crore, 25% above ₹2 crore (capped at 25%).

## Old regime (opt-out, only on a return filed by the due date)

| Total income | below 60 | 60–80 | 80+ |
|---|---|---|---|
| nil up to | ₹2,50,000 | ₹3,00,000 | ₹5,00,000 |
| 5% | 2.5–5 L | 3–5 L | — |
| 20% | 5–10 L | 5–10 L | 5–10 L |
| 30% | above 10 L | above 10 L | above 10 L |

- Standard deduction ₹50,000; professional tax up to ₹2,500
- Rebate 87A: up to ₹12,500 if total income ≤ ₹5,00,000
- Surcharge adds 37% above ₹5 crore
- Deductions: 80C + 80CCC + 80CCD(1) ≤ ₹1.5 L; 80CCD(1B) ≤ ₹50,000; 80D (₹25k self, ₹50k if senior,
  plus parents); 80TTA ≤ ₹10,000 savings interest (below 60); 80TTB ≤ ₹50,000 deposit interest (60+);
  80E education-loan interest (no cap); 80G donations (per donee rules); 24(b) self-occupied interest ≤ ₹2 L.
- HRA exemption 10(13A) = least of: actual HRA received; rent paid − 10% of basic+DA; 50% (metro: Delhi,
  Mumbai, Kolkata, Chennai) or 40% of basic+DA. Landlord PAN needed if rent > ₹1 lakh/yr.

## Common to both

- Health & education cess: 4% on tax + surcharge
- STCG on listed equity / equity MF (111A): 20%
- LTCG on listed equity / equity MF (112A): 12.5% above ₹1.25 lakh exemption
- Other LTCG (property, gold, debt MF bought before 1 Apr 2023 etc.): 12.5% without indexation (property
  bought before 23 Jul 2024 has a 20%-with-indexation option, so recommend a CA)
- Surcharge on 111A/112A tax and dividends capped at 15%
- A resident's unused basic exemption can be set against 111A/112A gains
- Total income rounded to the nearest ₹10 (s.288A); tax rounded to the nearest ₹10 (s.288B)

## Belated return (after the due date, by 31 Dec)

- New regime only (non-business individuals)
- Late fee s.234F: ₹5,000, or ₹1,000 if total income ≤ ₹5 lakh, nil if income is below the basic exemption
- Interest s.234A: 1% per month (or part month) on unpaid tax from the due date
- Some losses can't be carried forward
