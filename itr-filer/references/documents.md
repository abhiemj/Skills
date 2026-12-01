# Documents: what to download and why

Ask the user to put everything in one folder. Tell them which ones are optional for their case.

| Document | Where to get it | Used for | Notes |
|---|---|---|---|
| **Form 16** (Part A + B) | Employer / HR portal, one per employer | Salary breakup, exemptions, TDS on salary | Part A comes from TRACES; Part B is the employer's computation. Not password-protected usually |
| **AIS** (Annual Information Statement) | Portal → top menu *AIS* → *Annual Information Statement* → download PDF or **JSON** | Department's view of salary, interest, dividends, share/MF sales, TDS | PDF password = PAN in lowercase + DOB as DDMMYYYY. The JSON download is easier to read. |
| **TIS** (Taxpayer Information Summary) | Same AIS page | Category totals the portal uses for pre-fill | Same password |
| **Form 26AS** | Portal → *e-File → Income Tax Returns → View Form 26AS* (redirects to TRACES) | TDS/TCS actually credited, advance / self-assessment tax | Password = DOB as DDMMYYYY |
| Bank interest certificates | Net banking → certificates / tax | Savings + FD/RD interest | Check FD interest that has accrued but not been paid out |
| Capital-gains statement | Broker (Zerodha Console → Tax P&L, Groww, etc.), CAMS / KFintech for mutual funds | STCG/LTCG with dates | Only if anything was sold during the FY |
| Rent receipts + landlord PAN | User | HRA (old regime) | Landlord PAN needed if rent > ₹1 lakh/yr |
| 80C / 80D / NPS / home-loan certificates | Insurer, PPF passbook, ELSS statement, NPS statement, lender | Old-regime deductions | Only matters if the old regime is possible |

## Privacy
- Everything stays in the user's folder. Claude reads the extracted text locally.
- Claude never types or asks for the PDF passwords. The user runs the extractor with `!` and types
  them into a hidden prompt.
- If the user pastes a screenshot, ask them to crop out PAN, Aadhaar, account numbers and mobile.
