# Allocating a Liquidity Buffer Under Rate and Liquidity Stress: U.S. Bancorp

Course paper (due 21 Dec 2026). A linear program allocates U.S. Bancorp's movable liquidity buffer among reserves, Treasury bills and Treasury notes to maximize 12-month income under the LCR, a stressed coverage constraint and a Basel-shock loss cap. The frozen 31 Dec 2025 allocations are then replayed through 2026 and March 2023. All allocations are model outputs, not the bank's policy.

The compiled paper is committed at `docs/paper/paper.pdf`, so you only need to build if you change something.

## Requirements

| Tool | Tested version | Needed for |
|---|---|---|
| Python | 3.12 | everything |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | 0.13 | creating the venv (plain `python -m venv` + `pip` also works) |
| GNU make | any | running the steps |
| [pandoc](https://pandoc.org/installing.html) | 3.14 | `make paper` only |
| [typst](https://github.com/typst/typst/releases) | 0.15.1 | `make paper` only (pandoc's PDF engine; no LaTeX needed) |

Use Linux, macOS or WSL. On native Windows, see the note at the end.

## Setup (once)

```bash
git clone https://github.com/RenzoLarrea/final_project_risk.git
cd final_project_risk
uv venv .venv --python 3.12
uv pip install -r workspace/requirements.txt
```

All Python packages live in `.venv/` (gitignored). Don't install them globally. The Makefile always calls `.venv/bin/python`.

## Build

```bash
make all      # rebuild every model output in workspace/outputs (~1.5 min)
make test     # 321 tests (~1 min)
make paper    # fill numbers into the paper and compile docs/paper/paper.pdf
```

On a fresh clone, `make all` reproduces the committed `workspace/outputs/` byte for byte, so `git status` should show no changes afterwards. If it does, something in your environment differs (check the package versions). A rebuilt `paper.pdf` differs from the committed one only in embedded metadata, so it will show as modified even when its text is the same.

Other checks:

```bash
make check-outputs   # sanity checks on workspace/outputs (also the last step of make all)
make check-memory    # format checks on the research notes in memories/
make acm             # print ACM / Kim-Wright term premia (stdout only)
```

Each target is commented in the `Makefile`.

## Editing the paper

- Edit **`docs/paper/paper.md`**, never `docs/paper/build/` (generated and gitignored).
- Numbers in the paper are tokens like `{{lcr.headroom_usd_bn}}`, filled from `workspace/outputs/paper_numbers.csv` by `make paper`. Don't type model numbers by hand. If a number changes, change the script that produces it and rerun `make all` and `make paper`. An unknown token stops the build with a `KeyError`.
- The frozen allocations (`frontier_base.csv`, `frontier_theta.csv`, `reported_mix.csv`) are hash-checked by `validate.py`. If they change, `make all` fails on purpose.

## Layout

```
inputs/          read-only sources: bank_filings/, regulations/, papers/, market data
memories/        curated research notes with citations (plan, bank profile, reg checklist, lit matrix)
workspace/
  scripts/       model, replays, paper-number registry, renderer
  tests/         pytest suite
  outputs/       generated CSVs and figures (committed; MANIFEST.md describes them)
docs/
  paper/         paper.md (source) and paper.pdf (compiled)
  specs/, plans/ model spec and build plans
  review/        gap and adversarial reviews
  decisions.md, team_decisions.md
```

`context/` holds course material and is not fully in the repo: copyrighted PDFs there are gitignored.

## Native Windows

The Makefile assumes a Unix venv layout. Use WSL, or pass the Windows interpreter path: `make PY=.venv/Scripts/python all`. `make paper` also uses `cd ... &&`, which needs a POSIX shell (Git Bash works).
