PY := .venv/bin/python

.PHONY: all test check-memory lcr model
all: lcr model

model:
	$(PY) workspace/scripts/frontier.py

test:
	$(PY) -m pytest workspace/tests -v

check-memory:
	$(PY) workspace/scripts/check_memory.py memories/lit_matrix.md memories/reg_checklist.md memories/bank_profile.md memories/anthropic_patterns.md memories/global_plan.md memories/formula_provenance.md

lcr:
	$(PY) workspace/scripts/extract_lcr.py
