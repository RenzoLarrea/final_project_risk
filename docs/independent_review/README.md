# Independent argument test

Purpose: ask a fresh model (Opus or Fable), with no access to the team's conclusions, what argument the evidence supports. Agreement with the team's paper is then independent support. A different, stronger argument is a finding. Same idea as the holdout set used to test the critics.

## Steps
1. Commit current work. The blind copy is built from the committed HEAD.
2. `bash docs/independent_review/make_blind_copy.sh` builds `~/duke/final_project_risk_blind`, which holds `inputs/`, `workspace/`, `context/` (no deck), `Makefile` and `GOALS.md`. It has no `docs/`, `memories/`, paper, reviews, `.claude/` or git history.
3. In that folder: `uv venv .venv && uv pip install -r workspace/requirements.txt && make test`.
4. Start a fresh Claude session in the blind folder and paste `prompt_blind.md`. Optionally run it twice, once with Opus and once with Fable, and compare.
5. Copy each result to `docs/independent_review/blind_argument_<model>.md` in the main repo.
6. Start a fresh session in the main repo and paste `prompt_informed.md` (one per model).
7. Bring the comparison back to the Lead session. Any change it proposes goes through the usual route (evidence row, Verifier, decisions log).

## Known leaks (the blind copy is not perfectly blind)
- Code comments and `workspace/outputs/MANIFEST.md` describe the team's design: variant names, frozen allocations, "reported mix". The analyst sees the team's methods, not its conclusions or argument.
- `inputs/SOURCES.md` and `inputs/audits/` show what the team chose to collect.
