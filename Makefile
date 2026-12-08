PY := .venv/bin/python

## acm prints the ACM / Kim-Wright term premia (stdout only, no output file)
.PHONY: acm all billscap test check-memory check-outputs lcr model switches mbs switchreplay mbsreplay validate s4tables paper paper-numbers
all: lcr model switches mbs validate mbsreplay switchreplay review billscap s4tables check-outputs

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

test:
	$(PY) -m pytest workspace/tests -v

check-memory:
	$(PY) workspace/scripts/check_memory.py memories/lit_matrix.md memories/reg_checklist.md memories/bank_profile.md memories/anthropic_patterns.md memories/global_plan.md memories/formula_provenance.md

check-outputs:
	$(PY) workspace/scripts/check_outputs.py workspace/outputs

lcr:
	$(PY) workspace/scripts/extract_lcr.py
	$(PY) workspace/scripts/extract_lcr.py --2022-23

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
