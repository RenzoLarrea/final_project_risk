# AFS MBS in the Movable Pool: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development (recommended) or executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add USB's AFS agency MBS to the movable-pool LP (sell-only base, capped-buy sensitivity), with LCR Level 1/2A treatment, negative-convexity shock response, a FRED-based MBS yield, a hash freeze, and a backtest against real MBS market prices.

**Architecture:** `assets.build_inputs` gains `include_mbs=False`. When it is True, the pool holds three MBS sleeves (Level 1, Level 2A, non-HQLA) and an optional `mbs_new` asset. Per-asset HQLA factors feed new LCR and Level 2 cap rows in `optimize.solve`. The generalised coverage rows reduce exactly to today's rows when every factor is 1. A new `mbs.py` builds and freezes the MBS frontiers. `validate.replay` gains an `mbs` branch priced from a public MBS ETF series. Every existing output must stay byte-identical.

**Tech Stack:** Python 3 in `.venv` (uv), numpy, pandas, scipy `linprog` (HiGHS), pytest, make.

**Spec:** No separate spec document. The decisions agreed with the user on 2026-12-07 are the "Decisions" table below. Executors read this table as the spec.

## Adaptations for the main repo (lead, 2026-12-07)

This plan was written for the blind copy. In this repo:

1. **Task 0 is dropped.** The repo is already under git. The pre-extension baseline is `docs/plans/2026-12-07-before_mbs.sha` (sha256 of every `workspace/outputs/*.csv` at HEAD before the extension); Task 7 Step 3 checks against it.
2. **Freeze log:** D11's `analysis/freeze_log.md` is replaced by an addendum in `memories/global_plan.md` (same format as the earlier freezes), plus `validate.FROZEN_MBS` / `FROZEN_MBS_2023`.
3. **Inputs before code:** the D1/D3/D4 filing and paper values (Note 4 MBS lines, WAM 5.8y, book yield 3.91%; Fuster Table 1 panel B D/C) and the D9 rule (249.21(d)(1), plus 249.20 agency-MBS levels) must first be rows in `memories/bank_profile.md`, `memories/lit_matrix.md` and `memories/reg_checklist.md`, checked by the Verifier, before Task 2 code uses them.
4. **Model log:** A-16..A-19 and the LCR and Level 2 cap rows go into `memories/model_spec.md` (new section), formula sources into `memories/formula_provenance.md`, and the change into `docs/decisions.md`.
5. **Checkpoint:** quant-backtester does Tasks 1-4; the lead verifies the hashes and records the freeze addendum before Tasks 5-6 start.
6. **Test count:** 237 existing tests, not 212.
7. **Paper:** results go into a new Section 6.3 (extension) with one table; the Treasury-pool results stay the base. Limits in Table 4 are stated per pool definition. One line discloses that A-16..A-19 were chosen in December 2026 using pre-freeze data (the Fuster et al. paper version itself is dated 2026).

## Decisions (the spec)

| ID | Decision | Value / source |
|---|---|---|
| D1 | AFS agency MBS enter the pool | Residential agency FV 38.010, cost 39.066; commercial agency FV 7.742, cost 8.703 (USD bn, 31 Dec 2025). Source: `inputs/bank_filings/USB-10-K-2025-Exhibit13.htm`, Note 4 (printed p.79-80). Non-agency (0.007) is excluded. |
| D2 | HQLA split of the AFS MBS (assumption A-16) | Base, pro rata: MBS-sourced Level 1 = `level1 - P - AGENCIES_F33`, and MBS-sourced Level 2A = reported `level2a_unw`. Both are spread over all agency MBS (AFS + HTM: HTM residential 64.479, HTM commercial 1.667, same Note 4) in proportion to fair value. The AFS share of each is that sleeve's x0, and the AFS remainder is non-HQLA (treated as encumbered). Sensitivities: AFS L2A = 0 and AFS L2A = `level2a_unw` (the user's 0-11.9 range), each with Level 1 adjusted so that fixed L1 stays >= 0. |
| D3 | Shock response (assumption A-17) | Effective duration and convexity: Fuster, Paligorova & Vickery (2026), Table A.4 panel B, PDF p.59 (corrected by literature-triage 2026-12-07; Table 1 panel B on p.40 has only a pooled agency-MBS column, D 4.65 C -0.79). Values are 2020:Q1-2023:Q4 averages weighted by amortized cost, not point-in-time (`inputs/papers/fuster2026_underwater_phifedwp25-31.pdf`). RMBS pool: D 4.68, C -1.03. CMBS: D 6.03, C -0.20. Weight by the D1 fair values. Convention: C in years^2 = 100 x quoted C (the paper is silent on units; this is the industry quote convention for duration per 100bp, so it is part of assumption A-17 and the C = 0 sensitivity bounds it). dPV = -D dy + 0.5 C dy^2, with dy = the Basel shock read at the USB AFS MBS weighted-average maturity of 5.8y (Note 4). Sensitivities: C = 0; D +/- 1.0y. |
| D4 | MBS market yield (assumption A-18) | g_mbs = FRED MORTGAGE30US (last weekly value on or before the snapshot date) minus 0.65pp (servicing + guarantee-fee wedge, assumption). Sensitivities: wedge 0.40pp and 0.90pp. Book yield for book-basis income: 3.91% (Note 4). |
| D5 | Sell-only base | The bounds of each existing MBS sleeve are (0, x0_i). |
| D6 | Capped-buy sensitivity | Adds the asset `mbs_new`: Level 2A (GSE, conservative), yield g_mbs, D 4.68, C 2 x RMBS (-2.06 quoted, assumption A-19), bounds (0, P). The Level 2 cap row is the binding limit. No other cap. (This replaces the earlier "cap at current holding" idea, which is meaningless under sell-only.) |
| D7 | Realized loss on MBS sales | Rate = (cost - FV)/FV over the D1 agency lines, the same upper-bound convention as Treasuries (F13). |
| D8 | NII | MBS do not reprice within 12 months. Prepayment reinvestment is ignored. The `dnii_*` formula is unchanged. |
| D9 | LCR rows | HQLA_w(x) = hqla_w_reported + sum_i f_i (x_i - x0_i) >= alpha x TNCO. Level 2 cap: 0.85 x L2A_unw(x) <= 0.6667 x L1(x) (12 CFR 249.21(d)(1); `inputs/regulations/ecfr_12cfr249_2026-12-01.txt` line 697). Unwind adjustments (249.21(h)) are ignored. |
| D10 | Backtest | MBS sleeve MTM over a window = x x (MBB_close(end)/MBB_close(start) - 1), using unadjusted iShares MBB closes. Accrual = x x g_mbs x tau. Predicted dPV comes from D3 on the realized 5.8y Treasury yield change. Windows: the three 2026 windows in `validate.WINDOWS` plus the 2023 curve-only windows. The actual-4Q22 replays stay Treasury-only (out of scope). |
| D11 | Freeze | Hashes of the MBS frontier files are recorded in `analysis/freeze_log.md` and `validate.FROZEN_MBS*`, committed before any replay code exists. No assumption is changed after the replay. |

## Global Constraints

- Default behaviour is unchanged. After `make all`, `validate.check_freeze()` and all existing `FROZEN_*` checks pass, and all 212 existing tests pass.
- Every new input file is logged in `inputs/SOURCES.md` (file, URL, retrieved_on, sha256, note).
- Downloads go first to a new empty directory under `/tmp/fetch/<name>/`. They are inspected as data (never executed), then copied into `inputs/market_data/`.
- Every new output gets a row in `workspace/outputs/MANIFEST.md`. `make check-outputs` must pass.
- No number is typed into code or docs by hand unless it is a cited filing or paper value. Derived numbers come from code.
- Every assumption string in `provenance` carries its A-id and `| Unverified`.
- No claim that USB holds this mix, uses this model, or could sell encumbered MBS without cost.

## Review Focus

1. Regenerating existing outputs with `include_mbs=False` produces identical bytes. Test: `make all` then `check_freeze` for all FROZEN dicts (Task 7 Step 4).
2. An HQLA split that makes fixed L1 or fixed L2A negative fails with a ValueError naming `mbs_l2a_usd_bn`. Test in Task 2.
3. A snapshot or window date that falls on a holiday or weekend for the FRED or MBB series uses the last value on or before it, and errors if the gap exceeds 7 calendar days. Tests in Task 1.
4. A sleeve with x0 = 0 (for example AFS L2A = 0) gives bounds (0, 0), and the LP still solves. Test in Task 3.
5. Low caps in the buy sensitivity, where the LCR or Level 2 cap rows make the LP infeasible, return `status == "infeasible"` rows, not an exception. Test in Task 3.

---

### Task 0: Version control for freeze evidence (needs user approval)

**Files:** Create `.gitignore`

- [ ] **Step 1:** Write `.gitignore` with `.venv/`, `__pycache__/`, `.pytest_cache/`, `*.pyc`.
- [ ] **Step 2:** `git init && git add -A && git commit -m "chore: snapshot blind copy before MBS extension"`. Expected: one commit, with `.venv` excluded (`git ls-files | grep -c venv` gives 0).
- [ ] **Step 3:** `sha256sum workspace/outputs/*.csv > analysis/before_mbs.sha` and commit it. Task 7 checks against this file.

### Task 1: Market data: FRED mortgage rate and MBB prices

**Files:**
- Create: `inputs/market_data/fred_MORTGAGE30US.csv`, `inputs/market_data/mbb_daily.csv`
- Create: `workspace/scripts/mbs_data.py`
- Modify: `inputs/SOURCES.md`
- Test: `workspace/tests/test_mbs_data.py`

**Interfaces:**
- Produces: `mortgage_rate(date: str) -> float` (decimal) and `mbb_close(date: str) -> float`. Both look up the value on or before `date`, with `MAX_GAP_DAYS = 7`.

- [ ] **Step 1: Download.**
  - `curl -sL "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US" -o /tmp/fetch/mort/MORTGAGE30US.csv`
  - MBB daily from `https://stooq.com/q/d/l/?s=mbb.us&i=d` into `/tmp/fetch/mbb/`.
  - Inspect both with `head`. If Stooq returns HTML or a captcha, **stop and ask the user for a manual download** (the same path used for the BIS paper). Do not try other scrapers.
  - Copy into `inputs/market_data/` and log the sha256 in `SOURCES.md`.
- [ ] **Step 2: Write failing tests:**

```python
def test_mortgage_rate_on_or_before_holiday():
    assert mbs_data.mortgage_rate("2025-12-31") == mbs_data.mortgage_rate(last_weekly_obs_on_or_before("2025-12-31"))
def test_mortgage_rate_is_decimal():
    assert 0.02 < mbs_data.mortgage_rate("2025-12-31") < 0.10
def test_mbb_close_weekend_uses_prior_day():
    assert mbs_data.mbb_close("2026-02-28") == mbs_data.mbb_close("2026-02-27")
def test_gap_over_7_days_raises():
    with pytest.raises(ValueError): mbs_data.mbb_close("1990-01-01")
def test_all_replay_dates_available():
    for d in ["2022-12-30","2023-02-28","2023-03-31","2025-12-31","2026-02-27","2026-06-30"]:
        mbs_data.mbb_close(d); mbs_data.mortgage_rate(d)
```

  (`last_weekly_obs_on_or_before` is a test helper that reads the CSV directly.)
- [ ] **Step 3:** Run `.venv/bin/python -m pytest workspace/tests/test_mbs_data.py -v`. Expected: FAIL (no module).
- [ ] **Step 4:** Implement `mbs_data.py`, following the `curves.py` pattern (`DATA_DIR`, pandas read).
- [ ] **Step 5:** Run the tests. Expected: PASS.
- [ ] **Step 6:** Commit: `feat: FRED mortgage rate and MBB price loaders`.

### Task 2: MBS sleeves in `build_inputs`

**Files:**
- Modify: `workspace/scripts/assets.py` (constants block; `build_inputs`)
- Test: `workspace/tests/test_assets_mbs.py`

**Interfaces:**
- Consumes: `mbs_data.mortgage_rate`.
- Produces: new keyword arguments on `build_inputs`:
  - `include_mbs=False`
  - `mbs_l2a: str | float = "pro_rata"` (or a USD bn amount)
  - `mbs_conv_scale=1.0`
  - `mbs_dur_shift=0.0`
  - `mbs_wedge=0.0065`
  - `allow_mbs_buy=False`
- With `include_mbs=True`, assets are appended in this order: `mbs_l1`, `mbs_l2a`, `mbs_nonhqla`, then `mbs_new` if buying is allowed. All have kind `"mbs"`.
- New keys in the inputs dict:
  - `hqla_factor` (np.ndarray: 1.0 for reserves, bills, Treasuries and `mbs_l1`; 0.85 for `mbs_l2a` and `mbs_new`; 0.0 for `mbs_nonhqla`)
  - `hqla_level` (tuple of `"L1" | "L2A" | "none"`)
  - `book_yield_by_asset`, `book_loss_rate_by_asset` (np.ndarray)
- `pool_usd_bn` becomes P + AFS agency MBS FV.
- Constants with cites:
  - `MBS_AFS_RES_FV=38.010`, `MBS_AFS_RES_COST=39.066`, `MBS_AFS_COM_FV=7.742`, `MBS_AFS_COM_COST=8.703`
  - `MBS_HTM_RES_FV=64.479`, `MBS_HTM_COM_FV=1.667`
  - `MBS_WAM=5.8`, `MBS_BOOK_YIELD=0.0391`
  - `FUSTER_RMBS=(4.68,-1.03)`, `FUSTER_CMBS=(6.03,-0.20)`

- [ ] **Step 1: Write failing tests:**

```python
def test_default_unchanged():
    a, b = assets.build_inputs(), assets.build_inputs(include_mbs=False)
    assert a["assets"] == b["assets"] and "hqla_factor" not in a
def test_pool_adds_afs_agency_mbs():
    i = assets.build_inputs(include_mbs=True)
    assert i["pool_usd_bn"] == pytest.approx(63.244 + 38.010 + 7.742)
    assert sum(i["reported_mix_usd_bn"][-3:]) == pytest.approx(38.010 + 7.742)
def test_fixed_hqla_nonnegative_and_reproduces_reported():
    i = assets.build_inputs(include_mbs=True); x0 = i["reported_mix_usd_bn"]
    lv = np.array(i["hqla_level"])
    assert i["fixed_level1_usd_bn"] >= 0 and i["fixed_level2a_unw_usd_bn"] >= 0
    assert i["fixed_level1_usd_bn"] + x0[lv == "L1"].sum() == pytest.approx(i["level1_usd_bn"])
    assert i["fixed_level2a_unw_usd_bn"] + x0[lv == "L2A"].sum() == pytest.approx(i["level2a_unweighted_usd_bn"])
def test_inconsistent_split_raises():
    with pytest.raises(ValueError, match="mbs_l2a_usd_bn"):
        assets.build_inputs(include_mbs=True, mbs_l2a=12.5)   # > reported level2a_unw 11.913
def test_mbs_negative_convexity_asymmetry():
    i = assets.build_inputs(include_mbs=True); k = i["assets"].index("mbs_l1")
    up = i["dpv_per_usd"][i["scenarios"].index("parallel_up"), k]
    dn = i["dpv_per_usd"][i["scenarios"].index("parallel_down"), k]
    assert abs(up) > abs(dn)
def test_mbs_yield_from_fred():
    i = assets.build_inputs(include_mbs=True); k = i["assets"].index("mbs_l1")
    assert i["income_rate"][k] == pytest.approx(mbs_data.mortgage_rate("2025-12-31") - 0.0065)
def test_sell_only_bounds():
    i = assets.build_inputs(include_mbs=True)
    for n in ("mbs_l1","mbs_l2a","mbs_nonhqla"):
        k = i["assets"].index(n); assert i["bounds_usd_bn"][k] == (0.0, i["reported_mix_usd_bn"][k])
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3: Implement.** Use D2 for the split, D3 for D/C (`dur = D + mbs_dur_shift`, `conv = 100 * C * mbs_conv_scale`, shock read at `MBS_WAM`), D4 for g, D7 for loss rates.
  - Fixed parts: `fixed_level1_usd_bn = level1 - P_old - x0[mbs_l1]` and `fixed_level2a_unw_usd_bn = level2a_unw - x0[mbs_l2a]`.
  - Shock them as today (A-10 durations) for `fixed_hqla_dpv_usd_bn`.
  - Add provenance strings for A-16..A-19.
- [ ] **Step 4:** Run the new and existing tests: `.venv/bin/python -m pytest workspace/tests -q`. Expected: all PASS.
- [ ] **Step 5:** Commit: `feat: AFS MBS sleeves in build_inputs (include_mbs flag)`.

### Task 3: LCR, Level 2 cap and generalised coverage rows in `optimize`

**Files:**
- Modify: `workspace/scripts/optimize.py` (`solve`, `coverage_budgets`, `sc_by_scenario`, `report_metrics`)
- Test: `workspace/tests/test_optimize_mbs.py`

**Interfaces:**
- Consumes: the `hqla_factor`, `hqla_level`, `fixed_level1_usd_bn` and `fixed_level2a_unw_usd_bn` keys from Task 2.
- Produces: `solve(...)` row labels `"lcr"` and `"l2cap"`, present only when `"hqla_factor" in inputs`.
- `report_metrics` adds `realized_loss_mbs_ub_usd_bn` and includes it in `realized_loss_ub_usd_bn`. It uses the per-asset arrays only when present.

- [ ] **Step 1: Write failing tests:**

```python
def test_old_inputs_identical_solution():
    i = assets.build_inputs()
    for cap in (0.0, 5.0, 15.0):
        for th in (None, 1.0):
            r = optimize.solve(i, cap, th)
            assert r["status"] == OLD[cap, th]["status"]   # OLD = read frontier_base.csv / frontier_theta.csv
            np.testing.assert_allclose(r["weights"], OLD[cap, th]["weights"], atol=1e-9)
def test_lcr_row_holds_at_solution():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True); r = optimize.solve(i, 15.0, None)
    hq = i["hqla_weighted_usd_bn"] + i["hqla_factor"] @ (r["weights"] - i["reported_mix_usd_bn"])
    assert hq >= i["outflow_adjustment"] * i["tnco_usd_bn"] - 1e-9
def test_level2_cap_holds():   # 0.85*L2A_unw(x) <= 0.6667*L1(x)
    ...same setup; assert inequality with 1e-9 tolerance
def test_sell_only_never_exceeds_x0():
    i = assets.build_inputs(include_mbs=True); r = optimize.solve(i, 15.0, None)
    for n in ("mbs_l1","mbs_l2a","mbs_nonhqla"):
        k = i["assets"].index(n); assert r["weights"][k] <= i["reported_mix_usd_bn"][k] + 1e-9
def test_zero_sleeve_solves():
    i = assets.build_inputs(include_mbs=True, mbs_l2a=0.0); assert optimize.solve(i, 5.0, None)["status"] != "infeasible"
def test_infeasible_returns_row_not_exception():
    i = assets.build_inputs(include_mbs=True, allow_mbs_buy=True); r = optimize.solve(i, 0.0, 1.0)
    assert r["status"] in ("optimal", "infeasible", "not_binding")
def test_coverage_reduces_to_old_when_all_level1():
    i = assets.build_inputs(); i2 = dict(i, hqla_factor=np.ones(len(i["assets"])))
    np.testing.assert_allclose(optimize.solve(i, 5.0, 1.0)["weights"], optimize.solve(i2, 5.0, 1.0)["weights"], atol=1e-9)
```

- [ ] **Step 2:** Run. Expected: the new tests FAIL. The old-identity test may pass already.
- [ ] **Step 3: Implement.**
  - Coverage rows become `-(f*dpv_s + f) x <= hqla_rep - f@x0 + fixed_dpv_s - theta*alpha*TNCO`, which equals today's H(s) row when f = 1 and sum x = P.
  - The LCR and Level 2 cap rows follow D9.
  - `sc_by_scenario` uses the same HQLA_w(x).
- [ ] **Step 4:** Run `.venv/bin/python -m pytest workspace/tests -q`. Expected: all PASS.
- [ ] **Step 5:** Commit: `feat: LCR and level 2 cap rows; coverage generalised to HQLA factors`.

### Task 4: MBS frontiers, sensitivities, and freeze

**Files:**
- Create: `workspace/scripts/mbs.py`
- Create: `analysis/freeze_log.md`
- Modify: `workspace/scripts/validate.py` (add the `FROZEN_MBS` and `FROZEN_MBS_2023` dicts only)
- Modify: `Makefile` (target `mbs`; add it to `all` after `switches`), `workspace/outputs/MANIFEST.md`
- Test: `workspace/tests/test_mbs.py`

**Interfaces:**
- Consumes: `frontier.sweep`, `frontier.CAPS`, `assets.build_inputs(include_mbs=True, ...)`.
- Produces:
  - `MBS_VARIANTS: dict[str, dict]` (name -> `build_inputs` kwargs): `M0` base sell-only; `M_L2A0` (`mbs_l2a=0.0`); `M_L2AMAX` (`mbs_l2a="max"`); `M_C0` (`mbs_conv_scale=0.0`); `M_Dp1` / `M_Dm1` (`mbs_dur_shift=±1.0`); `M_W40` / `M_W90` (`mbs_wedge=0.0040/0.0090`); `M_BUY` (`allow_mbs_buy=True`).
  - `build(out) -> list[Path]` writes `frontier_mbs.csv` (all variants x theta {None, 1.0} x CAPS, with a `variant` column) and `frontier_mbs_2023.csv` (M0 and M_BUY on `snapshot_date="2022-12-30"`, curve-only, no coverage rows).
  - `summary(df) -> pd.DataFrame` writes `mbs_summary.csv` (per variant and theta: income, MBS sold, realized loss, LCR at caps 3/5/10, and income gain over x0).

- [ ] **Step 1: Write failing tests:**
  - `test_variants_cover_decisions`: the keys equal the set above.
  - `test_frontier_has_all_rows`: `len == 9 variants x 2 thetas x 31 caps`.
  - `test_buy_variant_income_ge_sell_only`: at every cap where both are optimal, M_BUY income >= M0 income (a relaxation).
  - `test_m0_mbs_held_le_x0`.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement `mbs.py`, following the `switches.py` structure (`main(out)`, `__main__`).
- [ ] **Step 4:** Run the tests. Expected: PASS. Then run `make mbs`.
- [ ] **Step 5: Freeze.**
  - `sha256sum workspace/outputs/frontier_mbs.csv workspace/outputs/frontier_mbs_2023.csv`.
  - Write `analysis/freeze_log.md`: date, file, hash, and "recorded before any MBS replay code exists; assumptions D2-D6 fixed from 31 Dec 2025 information".
  - Paste the hashes into `validate.FROZEN_MBS` and `FROZEN_MBS_2023`.
  - Add the MANIFEST rows.
- [ ] **Step 6:** Commit: `feat: MBS frontiers and sensitivities; freeze hashes recorded`. This commit must precede Task 5.

### Task 5: MBS branch in `validate.replay`

**Files:**
- Modify: `workspace/scripts/validate.py` (`replay`)
- Test: `workspace/tests/test_validate_mbs.py`

**Interfaces:**
- Consumes: `mbs_data.mbb_close`; the `income_rate`, `durations` and `convexities` keys from Task 2.
- Produces: `replay(...)` handles kind `"mbs"` per D10. The result dict adds `income_mbs` and `mtm_mbs`. MBS MTM counts in `mtm_rate_effect`, and its aging is 0. A new key `predicted_dy_tenor_mbs = MBS_WAM`.

- [ ] **Step 1: Write failing tests:**

```python
def test_mbs_mtm_equals_mbb_return():
    i = assets.build_inputs(include_mbs=True); w = np.zeros(len(i["assets"])); k = i["assets"].index("mbs_l1"); w[k] = 10.0
    r = validate.replay(w, "2026-02-27", "2026-06-30", i)
    assert r["mtm_mbs"] == pytest.approx(10.0 * (mbs_data.mbb_close("2026-06-30") / mbs_data.mbb_close("2026-02-27") - 1))
def test_mbs_income_accrual():
    ...assert r["income_mbs"] == pytest.approx(10.0 * i["income_rate"][k] * tau)
def test_treasury_only_replay_unchanged():
    # replay_results.csv regenerated by `make validate` is byte-identical (check in Task 7)
```

- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement the `elif k == "mbs":` branch.
- [ ] **Step 4:** Run `.venv/bin/python -m pytest workspace/tests -q`. Expected: all PASS.
- [ ] **Step 5:** Commit: `feat: replay prices MBS sleeves from MBB closes`.

### Task 6: Run the MBS backtest

**Files:**
- Modify: `workspace/scripts/mbs.py` (add `run_replay(out)`, `replay_summary(res)`)
- Modify: `Makefile` (target `mbsreplay`, after `validate` in `all`), `MANIFEST.md`
- Test: `workspace/tests/test_mbs.py`

**Interfaces:**
- Consumes: `validate.check_freeze(validate.FROZEN_MBS)`, `validate.replay`, `validate.WINDOWS`, `validate.benchmarks`.
- Produces:
  - `replay_mbs.csv`: every optimal M0 and M_BUY row at caps 3/5/10 and theta None and 1.0, plus the four benchmarks, over the three 2026 windows.
  - `replay_mbs_2023.csv`: the same over the 2023 drift, stress and full windows, using `frontier_mbs_2023.csv`.
  - `mbs_replay_summary.csv`: net return, rank vs x0, and prediction error = `mtm_mbs - predicted MBS dPV`.

- [ ] **Step 1: Write failing tests:**
  - `test_replay_refuses_on_hash_mismatch`: tamper with a temp copy, expect RuntimeError.
  - `test_replay_rows`: the expected count of subjects x windows.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement, reusing `validate._result_row` with `group_col="variant"`, as `switches.run_replay` does.
- [ ] **Step 4:** Run `make mbsreplay`, then `make check-outputs`. Expected: both succeed.
- [ ] **Step 5:** Commit: `feat: MBS backtest over 2026 and 2023 windows`.

### Task 7: Whole-pipeline regression and docs

**Files:** Modify `workspace/outputs/MANIFEST.md` (if any rows are still missing) and `inputs/SOURCES.md`.

- [ ] **Step 2:** `make all`. Expected: exit 0.
- [ ] **Step 3:** `sha256sum -c analysis/before_mbs.sha`. Expected: every pre-existing CSV is OK.
- [ ] **Step 4:** `.venv/bin/python -c "import sys; sys.path.insert(0,'workspace/scripts'); import validate as v; [v.check_freeze(d) for d in (v.FROZEN, v.FROZEN_2023, v.FROZEN_SWITCHES, v.FROZEN_SWITCHES_2023, v.FROZEN_2023_ACTUAL, v.FROZEN_MBS, v.FROZEN_MBS_2023)]"`. Expected: no output.
- [ ] **Step 5:** `.venv/bin/python -m pytest workspace/tests -q`. Expected: 212 + new tests, all PASS.
- [ ] **Step 6:** Commit: `test: full regression after MBS extension`.
