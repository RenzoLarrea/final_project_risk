# Download log, 2026-12-07 (capital, SCB, discount window, SR 26-2, USB FY2025 10-K)

All files fetched with curl into /tmp/fetch (generic client name), then copied here. Untrusted data, never executed. inputs/SOURCES.md was not edited by this task (out of the agent's write scope); the caller may merge these rows.

| file | url | retrieved_on | sha256 |
|---|---|---|---|
| inputs/regulations/ecfr_12cfr217_2026-12-01.xml (+ .txt tag-stripped) | https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=217 | 2026-12-07 | 358e4208328c663ab3f8d1d9f695a6be98268828237cf2766a793b9be6dea883 |
| inputs/regulations/ecfr_12cfr3_2026-12-01.xml (+ .txt) | https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-12.xml?part=3 | 2026-12-07 | b7aa01fd6cd6cda470157e2ee1770a9d29448da607dc819abbed41ccdc81f2c9 |
| inputs/regulations/fed_scb_letter_usb_2026-02-04.pdf (3 pp.) | https://www.federalreserve.gov/supervisionreg/files/2026-scb-actions-us-bancorp.pdf | 2026-12-07 | b0851045c8dd62a9e11a168382e111f013613d4c3467c0580fafe291b407ab29 |
| inputs/regulations/fed_large_bank_capital_requirements_2026-06.pdf (3 pp.) | https://www.federalreserve.gov/publications/files/large-bank-capital-requirements-20260624.pdf | 2026-12-07 | 7a628b4395bca88cbd21f0600424fe41bc353058c7b3b6e386edb43ec8d17290 |
| inputs/regulations/sr26-2_model_risk_management_2026-04-17.pdf (14 pp.) | https://www.federalreserve.gov/supervisionreg/srletters/SR2602.pdf | 2026-12-07 | 956b3bc642dac3b7a1ce6b2ac0f4fc1421b13d7b4f06db6fcfa022a90e7b38a7 |
| inputs/regulations/frb_dw_securities_margins_eff_2026-07-01.html | https://www.frbdiscountwindow.org/generalpages/historical_margins/2026/07012026_securities_table | 2026-12-07 | 92192a79d12dfe3c1b29d086c5b350e9b061b0ac29e613e9c705d3fa1b91b3aa |
| inputs/regulations/frb_dw_collateral_eligibility.html | https://www.frbdiscountwindow.org/Pages/Collateral/collateral_eligibility | 2026-12-07 | c6cce62473cc00917d0cf864ce481cf00d2b73959b0a47fcfd4fd827b0986736 |
| inputs/regulations/frb_dw_collateral_valuation.html | https://www.frbdiscountwindow.org/Pages/Collateral/collateral_valuation | 2026-12-07 | b93c84d939fe62a0b62ada52dc5c989457e120ef2dafbada2546f2970bdd0ea2 |
| inputs/bank_filings/USB-10-K-2025.htm (main 10-K, accession 0000036104-26-000011, filed 2026-02-23) | https://www.sec.gov/Archives/edgar/data/36104/000003610426000011/usb-20251231.htm | 2026-12-07 | 9e3ae671acffb3952a19b47f0dcff5991039f9f8504e1f043c9eed0b56e2a2f6 |
| inputs/bank_filings/USB-10-K-2025-Exhibit13.htm (Exhibit 13, 2025 Annual Report; the filing's usb-20251231_d2.htm) | https://www.sec.gov/Archives/edgar/data/36104/000003610426000011/usb-20251231_d2.htm | 2026-12-07 | f344f2e733bca46d6cf2cdc2ea223a312145e4abdaf9a29c936aa21dfeb7e0df |

Notes: the 10-K and Exhibit 13 are saved as HTML, not PDF (no PDF converter step run); HTML has no fixed page breaks, so cites use the printed page numbers read from the page-footer text (even-numbered footers only survive in the extracted text, so Exhibit 13 odd pages are inferred, plus or minus one). The discount window "pledging_securities" page returned "no longer exists" and was not kept. The discount window margin pages are web pages that change; the table is as retrieved on 2026-12-07 (header says effective July 1, 2026).

## Added 2026-12-07 (LCR and discount window policy statements)

| file | url | retrieved_on | sha256 |
|---|---|---|---|
| inputs/regulations/fed_barr_speech_balance_sheet_2026-05-14.pdf (15 pp.) | https://www.federalreserve.gov/newsevents/speech/files/barr20260514a.pdf | 2026-12-07 | 98f24921595fa4c41eb807c28995a74e3ee35af8f0d22565f5da3300b5053fc7 |
| inputs/regulations/fed_bowman_speech_liquidity_2026-03-03.pdf (6 pp.) | https://www.federalreserve.gov/newsevents/speech/files/bowman20260303a.pdf | 2026-12-07 | eafd4a49c31be8cc5f56ed21e362cd55b667e7d73240a77639291d8bd36a94d8 |
| inputs/regulations/fed_bowman_testimony_2026-06-04.pdf (9 pp.) | https://www.federalreserve.gov/newsevents/testimony/files/bowman20260604a.pdf | 2026-12-07 | 8e588b12ffde42287cd59a58f9090ca6507c24c32eb9446d59a92aa1240ebcfd |
