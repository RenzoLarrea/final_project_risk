# Merged review: paper draft 1 (2026-12-07)

Baseline: c65a221 (later commits 6f64e6a, 0b72524 changed wording and tooling only). Inputs: docs/review/gap_report.md (GA-1..11), docs/review/adversarial_review.md (PR-1..9, EX-1..8), docs/review/claim_evidence_matrix.md. Agents' wording kept for the gaps; ranking is the Lead's merge of the two rankings.

Lead spot-checks (6, all confirmed): GA-1 tr_fwd 2.1882/2.1922/2.2003 vs accrual 2.1882/2.3330/2.6225 at caps 0/5/15 (frontier_switches.csv V0); GA-2 bank_profile H2-H3 hedged AFS 25,062 and pay-fixed notional 25,154 (31 Dec 2025), 12 CFR 249.22(a)(3) at ecfr line 753; GA-4 m* 0.989 at 5% and SC(x0) 99.89%; PR-3 V1 5% oil net -0.0796 (switch_tables.md); PR-2 full window 31 Dec-30 Jun: 5% optimum 0.8312 vs reported mix 0.7758 (replay_results.csv); EX-1 follows from paper Sec. 5.4 (LCR independent of x).

## Ranked list

| # | Finding (short) | Origin | Rubric | Tag | Routing |
|---|---|---|---|---|---|
| 1 | Question (maximize income) does not match the answer (keep bonds, optional add-on to 5%); cap level not derived | PR-1 (+GA-1, GA-4) | 1 (20%) | RETHINK | User: decision U1 |
| 2 | Recommended point (V1, 5%) has the worst oil-window net (-0.0796); not reported | PR-3 | 3 | ADAPT | Lead text; numbers via paper_numbers keys |
| 3 | Oil window starts 27 Feb (ex post); full 31 Dec-30 Jun window reverses 5% optimum vs x0; drift/full windows computed but untabulated | PR-2 | 2 | ADAPT | quant-backtester: tables for all three windows incl. switch variants (existing replay files) |
| 4 | Accrual "income" gain is a term-premium bet: tr_fwd almost flat along the frontier; accrual not defended as "profit" | GA-1 | 2 | ADAPT | Report tr_fwd beside accrual; defend accrual for an AOCI opt-out bank; "accrual-maximizing" wording |
| 5 | LCR limit/trigger sits in a mix table with no mix lever | EX-1 | 3 | ADAPT | Two-tier limit table: size (LCR, Category II) vs mix (loss, SC, m*) |
| 6 | AFS fair-value hedges (~25.1bn, about the whole AFS Treasury line) ignored; replayed x0 is a par, unhedged 5y proxy at market coupon; 249.22(a)(3) not cited | GA-2 + EX-4 | 2, 3 | FILL + ADAPT | bank-data-extractor: hedged asset class (needs FY2025 10-K local; fetch list item 10); Lead: label x0 proxy, cite 249.22(a)(3); quant: hedged-share band 0-100% (reporting only) |
| 7 | Rate shock and outflows treated as independent; Reg YY requires a combined scenario | EX-3 | 2 | ADAPT | Relabel m* under parallel-up as combined-scenario break-even; text in 5.4/9 |
| 8 | Triggers breached on day one (m* < 1, SC 99.89% < 100%); m* trigger in the formula's invalid region; limit levels unanchored; no board tolerance | GA-4 + EX-5 + EX-2 | 3 | ADAPT (+FILL) | Lead: re-base triggers to changes from the 31 Dec level, anchor to an external reference (252.34(a),(g); OCC 15% whole-bank; USB "relatively neutral to 50bp"); levels remain TEAM choices |
| 9 | Funding-liquidity (demand) side missing; Category II size gap is the larger risk and is unsized; materiality of a 0.031bn mix decision | GA-5 + PR-7 + EX-7 | 1, 3 | RETHINK (data parts FILL/ADAPT) | User: decision U2 |
| 10 | Validation shows rates moved, not that the framework worked: no limit-utilization test, no next-quarter run of the proposal | GA-6 (+PR-4) | 2, 3 | ADAPT | quant: limit utilization (realized MTM % T1 vs cap); next-quarter table (Table 4 metrics at 31 Mar, 30 Jun 2026); name in-sample/out-of-sample/out-of-period |
| 11 | Payback ignores book-yield pickup (P4 promised it); contradicts 2023-25 repositioning practice | GA-3 | 3 | ADAPT + FILL | quant: book-basis earn-back column; literature-triage: one read practice source |
| 12 | SC charges full MTM though Treasuries can be repoed / pledged at the discount window | GA-7 | 2 | FILL + ADAPT | regulatory: DW margins table + one Fed source as reg_checklist row; Lead: SC labeled sale-based upper bound |
| 13 | x0 placement ignores the disclosed maturity split (1-5y / 5-10y); near-efficiency verdict near-circular | GA-8 | 2 | FILL + ADAPT | Verifier: EX-13 Note 4 maturity rows; quant: x0 from disclosed buckets as a placement variant (new file) |
| 14 | Corner at the longest bucket offered (10y); no >10y check | PR-6 | 2 | ADAPT | quant: sensitivity with a 20y/30y bucket (new output) |
| 15 | No duration / duration-gap metric though brief names it and Sec. 8 promises it | GA-10 | 3 | ADAPT | quant: pool modified duration per allocation; drop "gap to funding" or define it |
| 16 | Half-finished facts: "reportedly" annual report, OCC 250bn scope (USB inside it), opt-out is bank-level vs consolidated Tier 1, HTM 9.1 subtraction typed in prose | GA-9 | 5 | FILL + ADAPT | Lead text; 9.1 to a paper_numbers key or removed |
| 17 | Repo sources unused: SR 10-6, 2023 CFP addendum, BCBS 2023, DIS70, FDIC OIG; one-period form rests on Halaj alone | GA-11 | 5 | FILL | Lead text from Verified reg_checklist rows |
| 18 | No model performance thresholds / ongoing monitoring (SR 26-2) | EX-6 | 3 | FILL + ADAPT | regulatory: confirm SR 26-2 locally first |
| 19 | Placeholders render (D1, variant, authors); presentation deck | PR-5, PR-9 | 4, 5 | RETHINK | Deferred by the user to the end (team); no action now |
| 20 | Overclaim wording list | PR-8 | 5 | ADAPT | Lead text |

## User decisions (RETHINK)

- **U1 (PR-1).** Restate the research question as "Is USB's buffer mix efficient, and what limits should govern changes to it?", with income maximization as the tool, the reinvest-only frontier (V1) as the main decision set and V0 as the benchmark showing what selling would buy, and a written rule for the cap level. Lead recommendation: yes. It matches what the evidence supports and needs no model change.
- **U2 (GA-5).** Add the funding side as the second half of the answer: a funding profile from the LCR outflow lines already extracted, and a script-sized Category II buffer shortfall (alpha = 1). Lead recommendation: yes, as a size result beside the mix result; no new model.

Status: awaiting user on U1, U2. ADAPT/FILL items 2-8, 10-18, 20 proceed after the answers (several depend on U1 wording).
