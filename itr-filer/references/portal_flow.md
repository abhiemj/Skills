# e-Filing portal route (online mode)

Sources:
- the official "File ITR-1 (Sahaj) Online User Manual" on incometax.gov.in (read 2026-12-01)
- a live ITR-1 filing walkthrough for **AY 2026-27** on the current portal (YouTube, DAY TRADER Telugu,
  "File ITR-1 in 10 Min", 21 Jun 2026, chapters 9:31–34:35; watched via transcript 2026-12-01)

The portal's UI changes. Find controls by their **visible label**, not by position, and add to
*Known quirks* whenever something differs. Steps marked **USER** are never done by Claude.

## Route

1. **USER**: login at `https://eportal.incometax.gov.in/iec/foservices/#/login` (PAN → Continue →
   tick the secure-access-message box → password → Continue). First-time users must *Register* first,
   which is also a USER step.
2. Dashboard. Two equivalent ways in:
   - the dashboard card for the current year shows **File Now** (or **Resume Filing** if a draft
     exists; a draft survives a closed laptop or dropped internet), or
   - menu **e-File → Income Tax Returns → File Income Tax Return**
   The dashboard also shows contact and bank details. If the bank isn't validated, the USER
   fixes it in *My Bank Account*.
3. Select the **Assessment Year** (latest / current AY) and **Mode of filing: Online** → **Continue**.
   Skip *Offline*, which is the Excel/JSON utility.
4. A saved draft gives **Resume Filing** (keep it) or **Start New Filing** (discards it). Ask the user.
5. Status: **Individual** → **Continue / Proceed**
6. Select the form (**ITR-1** / ITR-2). If the user is unsure, the portal's own *"Help me decide
   which ITR form to file"* → Proceed asks residency and income questions and suggests the form.
   Compare its answer with `itr_forms.md`.
7. **Proceed with ITR-1** → a popup lists what is not allowed under the default new regime → **OK**.
8. Documents list → **Let's Get Started**
9. **Reason for filing**: almost everyone picks the first option, *"Taxable income is more than basic
   exemption limit"*. People below the limit who file anyway (for loans, visas, a TDS refund) pick
   the seventh-proviso reasons (foreign travel spend, electricity > ₹1 lakh, deposits) or **Others**.
   → **Continue**
10. The five-section overview page appears → open each section, validate, edit, **Confirm**.

## Section 1: Personal Information
- Name, DOB, Aadhaar and PAN are **read-only** here. Wrong data means the USER edits *My Profile*.
- Contact (mobile, secondary mobile, email, address) is editable. Only change it if the user asks.
- **Nature of employment** dropdown: Central Govt / State Govt / Public Sector Undertaking /
  Pensioners (CG / SG / PSU / Others) / **Others**. Private-sector employees pick **Others**.
  Confirm with the user and set it. Claude may pick this option.
- **Filing section**: selected by the portal (139(1) on time; **139(4) belated** after the due date;
  139(5) revised; 139(8A) updated). Check that it matches Phase 0. Don't change it.
- **"Are you filing in response to a notice?"** toggle: keep **OFF** unless the user is answering a
  notice. That case is out of scope, so stop.
- **Tax regime question (confusing wording)**: "Do you want to opt out of the new tax regime?"
  → **Yes = OLD regime, No = NEW regime.** Read the radio label back after setting it. Belated returns
  must be **No**. The employer's TDS regime doesn't bind the user; they can choose either in the return.
- **"Return filed by representative?"** → **No** when the user files for themselves.
- **Bank details**: check the refund account is *validated*, then select it. Adding or validating banks
  is a USER step (no typing account numbers).
- **Confirm**.

## Section 2: Gross Total Income (the most important section, so go slowly)
- **B1 Income from salary**: open it, click **Edit** on the employer row.
  - Gross salary: check against Form 16 Part B (17(1)+17(2)+17(3)). Pensioners show pension here too.
  - **Exempt allowances (s.10)** list: *Add another* for each one the Form 16 really shows (HRA, LTA in
    old regime; gratuity, leave encashment, commuted pension etc. at retirement). **Delete any row not
    in Form 16.** Never add a guessed exemption.
  - Deductions u/s 16 fill in automatically: standard deduction (₹75,000 new / ₹50,000 old), professional
    tax, entertainment allowance. Check them.
  - **Save** → the taxable salary figure updates. Read it back.
- **B2 House property**: only if the profile has one. *Add another* → address (the portal now asks for
  full address details) → owner type (self / minor / spouse / other; co-owned share %) → **type: Self-
  occupied / Let out / Deemed let out** (a third+ house you live in is *deemed let out*: notional rent −
  municipal tax − 30%).
  - Let out: **tenant details** (name; tenant PAN/Aadhaar only if the tenant deducted TDS, and **those
    ID numbers are typed by the USER**), rent, municipal tax.
  - Home-loan interest: *Add another* → lender type (bank / other NBFC), loan details, **interest paid in
    this FY from the bank's interest certificate**. The portal now asks for full loan details.
- **B3 Income from other sources**: dividends and savings interest are **pre-filled from AIS**. Rows can
  be ticked and deleted, but **never delete an AIS-reported row** without the user's explicit approval
  and proof. *Add another* → nature (savings interest, deposit interest, post-office interest, family
  pension, any other + description) → amount.
- **C3 Exempt income** (reported, not taxed; rare): *Add another* → category: agricultural income,
  PPF interest / maturity, Sukanya Samriddhi, NPS / LIC / PF lump sums, armed-forces lump sums, etc.
  Each category maps to its own section. Enter only what the user has proof of.
- **LTCG u/s 112A (ITR-1)**: sale consideration and cost of acquisition. ITR-1 only works while the
  gain is ≤ ₹1.25 lakh. Above that, switch to ITR-2.
- **Confirm** → the section total shows. **Match it with Form 16, AIS and 26AS.** If it doesn't
  match, find the line before moving on (the reconciliation report helps).

## Section 3: Total Deductions
- New regime: nothing except **80CCD(2) employer NPS** (and 80CCH Agniveer). **Confirm**.
- Old regime: the Chapter VI-A list. Some sections ask for extra details (policy number, insured
  type, donee details). Ask the user for them.

## Section 4: Tax Paid
- **TDS1** = TDS on salary (from employer, via 26AS). **TDS2 / TDS3** = TDS other than salary
  (bank interest, rent 26QC, etc.).
- **TCS**: e.g. 1% TCS on a car above ₹10 lakh, foreign remittance. It comes back as a refund if no tax is
  due. Source: **Form 27D** from the seller.
- **Advance tax / self-assessment tax**: *Add another* only if a challan is missing from the pre-fill.
- **Confirm**.

## Section 5: Total Tax Liability
- Shows income, tax, **rebate u/s 87A**, net tax, taxes paid, and **refund or payable**. Compare with
  `tax_computation.json` (tolerance ₹10). Example from the walkthrough: income ₹11.27 lakh →
  tax ₹52,786 → fully rebated → nil tax; ₹100 extra TDS → ₹100 refund.
- **Confirm** → then:
  - **Payable**: **Pay Now / Pay Later**. **USER pays. Claude stops.**
  - **Refund / nil**: **Preview Return / Preview and Submit Your Return**. Claude may open the
    preview page and **stops there**.

## Preview and submit (USER only)
On *Preview and Submit Your Return* the user:
1. checks every detail, ticks the **declaration** and types the **Place** (their city). This is the
   taxpayer's own signed statement.
2. **Proceed to Validation**: errors show up as a clickable list. Clicking an error jumps to the
   field. **Claude may help here**: read the error, propose the fix, and make it after approval,
   then **Save**. Repeat until no errors remain → **Preview** → **Proceed to Validation** again.
3. **Proceed to Verification**: once verified the return **can't be edited any more**. Until
   then it can be changed any number of times.
4. **e-Verify Now** → *"I would like to verify using OTP on mobile number registered with Aadhaar"* →
   Continue → agree to validate Aadhaar details → **Generate Aadhaar OTP** → enter OTP → Validate.
   (Alternatives: e-Verify Later within 30 days, or ITR-V by post.) All USER.

## Reading tips
- `get_page_text` on each section gives labels and values. Values inside input boxes can be
  missing from it. Use `read_page` (shows input values) or `find` "Gross salary".
- Many rows open as an accordion or an *Edit* popup. Open, edit, **Save / Ok** in the popup, then
  read the parent section again to confirm.
- Type amounts without commas or the ₹ sign.
- Confirming a section saves the draft. Unconfirmed edits can be lost on timeout.

## Known quirks
<!-- Add a dated line each time something surprises you: what you saw → what worked. -->
- (2026-12-01) The session times out after inactivity. The user logs in again, then uses *Resume Filing*.
- (2026-12-01) The regime radio's wording is inverted: **Yes = old, No = new**. Always read it back.
- (2026-12-01) The salary popup may come with placeholder exempt-allowance rows. Delete any that aren't in Form 16.
- (2026-12-01) The portal now asks for more detail than before on house property (full address,
  ownership) and home loans (lender, loan details). Collect these in Phase 2, not mid-form.
