PY := .venv/bin/python

.PHONY: all test check-memory lcr
all:
	@echo "No analysis scripts yet (added from S3). Run 'make test' and 'make check-memory'."

test:
	$(PY) -m pytest workspace/tests -v

check-memory:
	$(PY) workspace/scripts/check_memory.py memories/lit_matrix.md memories/reg_checklist.md memories/bank_profile.md memories/anthropic_patterns.md memories/global_plan.md memories/formula_provenance.md

lcr:
	$(PY) workspace/scripts/extract_lcr.py
