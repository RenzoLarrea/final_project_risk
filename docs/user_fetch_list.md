# Sources you can fetch from your side (for when you have time)

Written 2026-12-06. These are items the agents could not reach (login walls, 404s, rate limits, or files not in `inputs/`). Drop files into the folder shown, and tell the Lead; an agent then reads and verifies them. Items are ordered by how much they would change the paper.

| # | What | Why it matters | Where to put it | Where to get it |
|---|---|---|---|---|
| 1 | DONE 2026-12-06 (you added them) USB 4Q22 and 1Q23 LCR disclosures, and USBNA Call Reports for 4Q22 and 1Q23 | Turns the 2023 replay from curve-only (4Q25 pool applied to 2022 curves) into one with USB's actual 2022 balance sheet | `inputs/bank_filings/` | USB investor relations (LCR disclosures); FFIEC CDR (Call Reports) |
| 2 | DONE 2026-12-06 (you added it) USB 10-Q for 2Q26 (filed 2026-08-06), Interest Rate Risk section, about p. 18 | NII sensitivity at 30 Jun 2026; currently a GAP, so the post-shock NII comparison has only the 4Q25 figures | `inputs/bank_filings/` | https://www.sec.gov/Archives/edgar/data/36104/000003610426000044/usb-20260630.htm (save as PDF) |
| 3 | DONE but did not help: Operating Circular 1 has no interest or day-count text. Still needed: Federal Reserve Board / Reserve Banks documentation on how interest on balances (IORB) is computed and credited (day-count basis) | Closes the act/360 vs act/365 question for reserve income (about 1.4%; ranking does not change) | `inputs/regulations/` | federalreserve.gov (Reserve Maintenance / Interest on Reserve Balances pages, Regulation D appendix or implementation notes); frbservices.org balances documentation |
| 4 | Basel text for the NII scenarios: SRP31.90 and the DIS70 disclosure template | F32: SRP31.90 says two NII scenarios, DIS70 shows six; we labeled our choice | `inputs/regulations/` | bis.org/basel_framework |
| 5 | Feldberg, G. (2023-03-27), "Lessons from applying the liquidity coverage ratio to Silicon Valley Bank", Yale School of Management (Program on Financial Stability), saved as PDF | Supports the paper's opening claim that the LCR does not distinguish maturity (lit_synthesis §1.1, §5 para 1; F30); still Unverified, no local copy | `inputs/papers/` | Yale SOM website (free) |
| 6 | OCC Comptroller's Handbook text on liquidity and interest-rate risk | Open question in the handoff; supports the "supervisory practice" sections | `inputs/regulations/` | occ.treas.gov |
| 7 | Brent crude daily prices, Jan-Jun 2026 (FRED series DCOILBRENTEU) | Dates the oil shock in the paper; not downloaded yet | `inputs/market_data/` | https://fred.stlouisfed.org/series/DCOILBRENTEU (Download CSV) |
| 8 | Fed H.4.1 or USB Call Report data on the GSE agency vs Ginnie split (if you find it) | Only needed if you later want the agency sensitivity; not public in the filings we hold | `inputs/` | optional |
| 9 | Drehmann and Fu, BIS Working Paper 1372 (PDF; the agent was blocked by a bot challenge) | Last of the three current papers for the full-text literature triage | `inputs/papers/drehmann2026_bis1372.pdf` | https://www.bis.org/publ/work1372.pdf (open in a browser, save as PDF) |

Notes
- For anything from SEC EDGAR, please save the full page as PDF so page numbers can be cited.
- Items 1 and 3 are the most useful; the rest are small gaps.

| 10 | USB FY2025 Form 10-K including Exhibit 13 (Annual Report), saved as PDF | Gap review: MVE/EVE limits, securities duration, which AFS class is hedged ($25.1bn hedged AFS vs $24.0bn AFS Treasuries), Category II statement; earlier rows cite it via WebFetch only | `inputs/bank_filings/USB-10-K-2025.pdf` | SEC EDGAR (U.S. Bancorp, CIK 36104), filed Feb 2026 |
| 11 | Hanson et al. (2024), Brookings Papers on Economic Activity, Spring 2024 (liquidity rules and price risk of long securities), PDF | Optional: backs one sentence in lit_synthesis §1.4; if not fetched, that sentence is cut | `inputs/papers/` | brookings.edu (BPEA) |
