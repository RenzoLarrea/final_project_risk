PY := .venv/bin/python

## acm prints the ACM / Kim-Wright term premia (stdout only, no output file)
.PHONY: acm all billscap mbshedge gapshare gate2q26 test check-memory check-outputs lcr rcb model switches mbs switchreplay mbsreplay validate s4tables eveinputs evedelta paper paper-numbers
all: lcr rcb model switches mbs validate mbsreplay switchreplay review billscap mbshedge gapshare gate2q26 s4tables eveinputs evedelta check-outputs

model:
	$(PY) workspace/scripts/frontier.py

switches:
	$(PY) workspace/scripts/switches.py

## mbs: AFS agency MBS extension frontiers (model_spec 13); allocations only, no replay
mbs:
	$(PY) workspace/scripts/mbs.py

## mbsreplay: replay of the frozen MBS frontiers (hash-checked first); never rebuilds them
mbsreplay:
	$(PY) workspace/scripts/mbs.py --replay

switchreplay:
	$(PY) workspace/scripts/switches.py --replay

acm:
	$(PY) -I workspace/scripts/read_acm.py

review:
	$(PY) workspace/scripts/review_metrics.py

## billscap: reported-mix sensitivity to the bills cap (x0_bills_cap.csv); reporting only
billscap:
	$(PY) -c "import sys; sys.path.insert(0,'workspace/scripts'); import review_metrics as r; r.main_bills_cap()"

## mbshedge: whole AFS buffer (Treasury pool + AFS agency MBS) worst loss under hedged-share attributions (mbs_hedged_band*.csv); reporting only
mbshedge:
	$(PY) -c "import sys; sys.path.insert(0,'workspace/scripts'); import review_metrics as r; r.main_mbs_hedge()"

## gapshare: income gap to frontier as % of FY2025 NII (income_gap_share.csv); reporting only
gapshare:
	$(PY) -c "import sys; sys.path.insert(0,'workspace/scripts'); import review_metrics as r; r.main_income_gap_share()"

## gate2q26: repositioning earn-back gate re-run at 30 Jun 2026 (gate_2q26.csv); reporting only
gate2q26:
	$(PY) -c "import sys; sys.path.insert(0,'workspace/scripts'); import review_metrics as r; r.main_gate_2q26()"

## eveinputs: whole-bank EVE phase 1 step 1a: USBNA balance-sheet input table, deposit mapping and NMD band table (no EVE result)
eveinputs:
	$(PY) workspace/scripts/eve_inputs.py

## evedelta: whole-bank EVE phase 1 step 1b: USBNA change in EVE at 31 Dec 2025, six shocks x 18 cases (ESTIMATE; hash-checks FROZEN_EVE first)
evedelta:
	$(PY) workspace/scripts/eve_engine.py

test:
	$(PY) -m pytest workspace/tests -v

check-memory:
	$(PY) workspace/scripts/check_memory.py memories/lit_matrix.md memories/reg_checklist.md memories/bank_profile.md memories/anthropic_patterns.md memories/global_plan.md memories/formula_provenance.md

check-outputs:
	$(PY) workspace/scripts/check_outputs.py workspace/outputs

lcr:
	$(PY) workspace/scripts/extract_lcr.py
	$(PY) workspace/scripts/extract_lcr.py --2022-23

## rcb: RC-B holdings by type per quarter and the 4Q25-3Q26 shift trace (rcb_holdings.csv, shift_trace.csv)
rcb:
	$(PY) workspace/scripts/extract_rcb.py

validate:
	$(PY) workspace/scripts/validate.py --build-2023
	$(PY) workspace/scripts/validate.py

s4tables:
	$(PY) workspace/scripts/s4_tables.py

paper-numbers:
	$(PY) workspace/scripts/paper_numbers.py

paper: paper-numbers
	$(PY) workspace/scripts/render_paper.py
	cd docs/paper && pandoc build/paper.md -o paper.pdf --pdf-engine=typst --resource-path=.:../../workspace/outputs
