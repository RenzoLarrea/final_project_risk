# Banking risk project chat log

This transcript preserves the visible conversation in order, including the voice transcriptions. Source citation markers are expanded into links below. Attachments are linked.

## User

I’m going to voice soon. But these slides here are the context. The image is reference of the project work.

After a meet with the prof, he suggested something along the lines of:
1. Liquidity risk - maximize profit subject to some liquidity requirements. Look at demand (Basel covers the liquidity cover ratio), and supply.
2. Yield curve impact. Given time t, interest rate, and some yield curve? Consider how shift/duration changes based on shocks. Model it with EVE, NII, and liquidity, as mentioned by Basel accords.

My goal here is to see any resources online, case studies, or any blog, where a genuine expert in this work shares how they approach such a problem.

Note that our presentation is too broad, so we must shorten it down. Preferably something along the lines of what the prof said.

[Presentation PDF](https://chatgpt.com/library?file_id=libfile_91f3f246c8c08191ba931268ff4caeb7&account_id=c84a5097-223d-4fb8-9323-ab166fefa27b) · [Project brief image](https://chatgpt.com/library?file_id=libfile_f4868837afe881918842402942cc9db8&account_id=c84a5097-223d-4fb8-9323-ab166fefa27b)

## Assistant

I’ll read the slides alongside the assignment brief and look for practitioner examples that could help you turn your professor’s suggestions into a single project.

I’d narrow the project to **one decision U.S. Bancorp’s treasury team could make: how much of its liquidity buffer to hold in reserves, short-term Treasury bills, and longer-term Treasuries.** That gives both of your professor’s suggestions a role. The liquidity requirement defines which allocations are feasible, and yield-curve shocks show what each allocation does to earnings and economic value.

### The best resources for your project

1. **[Federal Reserve researchers — How Have Banks Been Managing the Composition of High-Quality Liquid Assets?](https://www.stlouisfed.org/publications/review/2019/07/12/how-have-banks-been-managing-the-composition-of-high-quality-liquid-assets)**. Start with the model around Figure 4. The authors look at how large U.S. banks actually held their liquidity buffers, then model a treasurer choosing among reserves, Treasuries, and agency mortgage-backed securities. They show how a bank’s tolerance for risk changes the preferred mix. You can borrow the portfolio decision and replace their risk-return objective with your professor’s formulation: maximize expected interest income subject to a liquidity floor and a limit on losses under rate shocks.
2. **[U.S. Bancorp’s June 2026 10-Q, Table 9](https://www.sec.gov/Archives/edgar/data/36104/000003610426000044/usb-20260630.htm)**. This is the most relevant firsthand account. The bank says its asset-liability committee reviews net interest income sensitivities monthly and uses them to guide strategy. Table 9 shows projected 12-month NII under immediate ±50 and ±200 basis point scenarios. The filing also explains how deposit pricing, funding decisions, and mortgage prepayments affect the results. Pair it with the [bank’s quarterly LCR disclosures](https://ir.usbank.com/financials/Supporting-Documents/default.aspx) to anchor the liquidity side of the model.
3. **[FDIC Interest Rate Risk Management Case Study](https://fdicoig.gov/reports-publications/audits-and-evaluations/interest-rate-risk-management-case-study)**. This gives you the examiner’s perspective across 98 institutions. Read the discussion of income simulation, economic value of equity, and depositor behavior to see what supervisors probe when a bank reports rate sensitivity. Use [Basel’s interest-rate risk guidance](https://www.bis.org/committees/bcbs/basel-framework/standard/srp/98/inforce/2026-01-01/published/2024-07-16) for the actual shock shapes. Basel distinguishes six EVE scenarios from two NII scenarios, which helps you explain why a steepener belongs in the value analysis alongside parallel shocks.

### What I’d keep in the presentation

Your deck already has the core pieces on slides 13–14 and 18. I’d combine them into this research question:

> How should U.S. Bancorp allocate a fixed liquidity buffer to maximize expected 12-month net interest income while meeting a 30-day liquidity requirement and limiting losses under yield-curve shocks?

| Model piece | What to do |
|---|---|
| **Liquidity demand** | Start with disclosed 30-day net stressed outflows. Add one higher-runoff scenario as a sensitivity test. |
| **Liquidity supply** | Allocate a fixed budget across eligible reserves, T-bills, and longer Treasuries. Use the reported LCR as the baseline benchmark. In the joint stress, show how much coverage remains after repricing the securities and increasing outflows. Label that result *stressed liquidity coverage*. |
| **Yield-curve impact** | Take the curve on one snapshot date. Apply parallel up/down shocks and one steepener. Reprice the securities’ cash flows at their respective maturities and estimate 12-month NII using reinvestment and repricing assumptions. A single duration number is a reasonable first pass for a parallel move. A steepener needs maturity-specific rate changes. |
| **Decision** | Compare a reserves-heavy mix, a bills-heavy mix, and a mix with longer Treasuries. Show which allocation earns the most among those that meet the liquidity floor and the chosen loss limit. |

The important measurement distinction from your slide 13 is worth preserving. **If you only reprice the liquidity portfolio, report its change in present value.** You can also report the *incremental* effect of the reallocation on EVE under a fixed-rest-of-bank assumption. A whole-bank EVE estimate requires the cash flows of the broader balance sheet, including liabilities and hedges. Likewise, compare your baseline to the disclosed LCR and use Table 9 as a benchmark for any whole-bank NII estimates. Then freeze the allocation and test it on a held-out rate move.

I’d cut the Ridge/XGBoost deposit forecasts, the 60/90-day cash-survival engine, and the separate comparisons of swaps, secured funding, and deposit pricing. If the team wants to keep the oil episode, use it as **one historical yield-curve replay** and start from a bank snapshot available before the replay. The main result can fit on one slide: three allocations, their expected earnings, their stressed liquidity coverage, and their worst value loss.

## User (voice)

Hi, Chat. And uh, first resource you shared, I believe the one about how have banks been managing composition of HQLA, does it talk about Eve, NII, and the Basel Accords too

## Assistant (voice)

Good catch. Let me double-check that.

I’ll pin down exactly where it sits with EVE, NII, and the Basel rules.

## User (voice)

Thanks

## Assistant (voice)

So, yes on Basel III, but no on EVE and NII. I'd use it for the liquidity-buffer setup, and use the Basel standards for the yield-curve shocks. That LCR paper doesn’t really do the EVE or NII stuff. It's more about how banks choose their liquidity mix reserves, Treasuries, MBS. It looks at that trade-off through the LCR. For your project, that gives you the feasible allocations to compare. Then to analyze the yield-curve impact, use Basel’s scenarios. That’s where they spell out the six EVE shocks and the two NII ones.

## User (voice)

Okay, thanks

## Assistant (voice)

You’re welcome. I’m happy to help narrow it down further if you’d like.

## User

Reading the first paper, I stumbled across this other one whose goal is:
The primary goal of this research is to propose a model of optima. asset structure usefu
in context of stress testing of banks.
ss testing of banks. It allows for relaxing of the standard static balance sheet
assumptions taken in most of the top-down stress tests, thereby reducing the arbitrariness of
assumptions about evolution of banks' balance sheet. This, ideally, should help in analyzing
phenomena such as delveraging, esp. in the loan portfolios, in response to a general aggravation
of credit risk in the economy or to funding strains. Our ambition is to develop a flexible tool
that allows for analysing implications of complex and comprehensive macroeconomic stress
testing scenarios. They usually involve large number of parameters and the framework has
to incorporate at least the most important ones, such as various types of yield curves, credit
quality measures (default probabilities and CDS spreads) and term and product structure of
funding sources.

Does that look relevant to the project?

## Assistant

Yes. **It’s relevant to the optimization half of your U.S. Bancorp project.** The idea to borrow is that a stress test can ask two questions: “What happens to the current balance sheet under stress?” and “What balance-sheet adjustment would improve the outcome, given the bank’s constraints?”

That’s the connection between the two papers. The Fed’s HQLA paper gives you a concrete decision to model: the mix of reserves and securities in the liquidity buffer. This second paper gives you a way to frame that decision inside a stress test: compare the existing allocation with an optimized allocation under the same scenario. Its full scope also includes loan deleveraging, credit deterioration, and changes in funding structure. Those are natural extensions, but they’d bring back much of the breadth you’re trying to cut from the slides.

For your project, I’d adapt it this way:

1. **Stress the starting portfolio.** Apply a yield-curve shock and a higher-outflow scenario to a U.S. Bancorp snapshot.
2. **Test one decision.** Let the model change the mix of reserves, T-bills, and longer Treasuries within a fixed budget. Choose the mix with the highest expected 12-month interest income that meets your liquidity floor and stays within your stressed value-loss limit.
3. **Compare both mixes on the same shocks.** Report 30-day liquidity coverage, the change in the portfolio’s present value, and the incremental effect on 12-month NII. Choose the allocation before the held-out test so it can’t benefit from knowing which shock actually occurred.

One distinction matters when reading the paper: **a model can let the bank change its asset mix and still be a one-period model.** Comparing two allocations under stress is feasible for your project. Modeling how the bank repeatedly sells assets, replaces funding, and responds to withdrawals as stress unfolds is a larger exercise.

I’d read the paper’s **decision variables, objective function, liquidity constraints, and timing assumptions** next. The excerpt establishes a close fit for the optimization. You’d need the model section to see whether it also calculates EVE or NII in the way you need.

## User

Is a one period model ok? Both papers are from 2014, not 2026. Is the three steps you outlined also something the industry does?

## Assistant

I’ll check recent supervisory guidance and U.S. Bancorp’s disclosures to see which parts of the three-step approach reflect current practice.

**Yes. A one-period model is a defensible choice for your project.** I’d call it a **single-decision liquidity-buffer model**. You choose the allocation once, then measure its 30-day liquidity coverage, 12-month earnings impact, and change in present value under rate shocks. Those metrics can span different horizons even though the model makes just one allocation decision.

The industry uses the **stress-testing and decision-making logic** behind the three steps. The exact optimization is your research design.

| Your step | What current practice supports |
|---|---|
| **1. Stress the starting balance sheet** | U.S. Bancorp’s September 2026 10-Q reports 12-month NII sensitivity to immediate ±50 and ±200 basis-point shocks. The OCC’s liquidity handbook describes testing bank-specific and market-wide funding stresses across multiple horizons. |
| **2. Consider changing the asset mix** | U.S. Bancorp says its asset-liability committee reviews NII sensitivities monthly to guide strategy. The OCC says liquidity stress tests should inform the size of the liquid-asset cushion. Those sources support using stress results to guide decisions. The three-asset optimizer is your formulation, and the public disclosures don’t establish that U.S. Bancorp uses it. |
| **3. Compare the alternatives under the same shocks** | Basel provides standardized starting assumptions for comparing rate sensitivity. For disclosure, ΔEVE uses runoff of existing positions and 12-month ΔNII assumes like-for-like replacement. Applying the same shocks to your baseline and proposed mixes borrows that comparison logic. U.S. Bancorp’s internal NII analysis also allows deposits and pricing to respond to scenarios. |

One date correction: the Fed HQLA article we discussed was published in **2019**. Use it and the 2014 paper for the modeling ideas, and cite the 2026 U.S. Bancorp filing and Basel framework for current practice. The evidence here doesn’t establish that banks predominantly use one-period optimization today.

For your deck, I’d **pick the allocation before the shock**, then hold that decision fixed for a historical replay. That answers a concrete treasury question: *What liquidity buffer should we enter the stress with?* If your question changes to *What should we sell or borrow as withdrawals unfold?*, that’s when a multi-period model becomes necessary.

## User

Do you think you can turn this whole raw chat we had into some file? for log purposes. It's useful context for the project

## Assistant

I’ll put the conversation into a Markdown log with speaker labels so it’s easy to archive and search.

## User

make sure to include the sources you mentioned too

## Source index

- [St. Louis Fed Review (2019), How Have Banks Been Managing the Composition of High-Quality Liquid Assets?](https://www.stlouisfed.org/publications/review/2019/07/12/how-have-banks-been-managing-the-composition-of-high-quality-liquid-assets)
- [Federal Reserve Board working paper version, revised in 2018](https://www.federalreserve.gov/econres/feds/how-have-banks-been-managing-the-composition-of-high-quality-liquid-assets.htm)
- [U.S. Bancorp June 2026 Form 10-Q, including Table 9](https://www.sec.gov/Archives/edgar/data/36104/000003610426000044/usb-20260630.htm)
- [U.S. Bancorp September 2026 Form 10-Q, including Table 9](https://www.sec.gov/Archives/edgar/data/36104/000003610426000058/usb-20260930.htm)
- [U.S. Bancorp quarterly LCR disclosures](https://ir.usbank.com/financials/Supporting-Documents/default.aspx)
- [FDIC OIG, Interest Rate Risk Management Case Study](https://fdicoig.gov/reports-publications/audits-and-evaluations/interest-rate-risk-management-case-study)
- [OCC Comptroller’s Handbook, Liquidity](https://www.occ.gov/publications-and-resources/publications/comptrollers-handbook/files/liquidity/pub-ch-liquidity.pdf)
- [Basel LCR20, Liquidity Coverage Ratio calculation](https://www.bis.org/committees/bcbs/basel-framework/standard/lcr/20/inforce/2019-12-15/published/2022-12-08)
- [Basel SRP31, Interest rate risk in the banking book](https://www.bis.org/committees/bcbs/basel-framework/standard/srp/31/inforce/2026-01-01/published/2024-07-16)
- [Basel SRP98, Application guidance and interest-rate shocks](https://www.bis.org/committees/bcbs/basel-framework/standard/srp/98/inforce/2026-01-01/published/2024-07-16)
- [Basel DIS70, EVE and NII disclosure assumptions](https://www.bis.org/basel_framework/chapter/DIS/70.htm?inforce=20191215&published=20191215&tldate=20160217)

The second paper discussed in the chat is represented by the excerpt the user supplied. Its title and link were not supplied in the conversation.
