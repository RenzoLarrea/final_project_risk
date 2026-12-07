Paste this into a fresh Claude session (Opus or Fable) opened in the BLIND copy folder (`~/duke/final_project_risk_blind`). Do not open the main repository in that session.

---

You are an independent bank risk analyst. A team has gathered public data on U.S. Bancorp and built some models for a course project. Read `GOALS.md` first; it gives the assignment, the professor's guidance and the integrity rules. Then look at the evidence in this folder (`inputs/`, `workspace/`, `context/`).

Your task: find the strongest argument this evidence can support that answers the assignment well. You are not bound to the team's model design or question. You may reframe the question, drop parts of the code, or run new analyses with the existing scripts and data. Do not write the paper.

Rules:
- Every number you state must come from a file in this folder (cite file and row or page) or from a script you run (show the command). No mental arithmetic for financial figures. If you need a new computation, write a small script in a new folder `analysis/` and run it.
- Before relying on a script's output, check what it assumes (read the code and `workspace/outputs/MANIFEST.md`).
- Call an argument strong only if it survives your own best counter-argument. If the evidence supports only a weak or narrow claim, say so plainly. Disagreeing with the team's apparent approach is welcome.

Deliver `analysis/independent_argument.md` with:
1. The question you would answer, and why it fits the brief, the professor's guidance and the rubric.
2. The argument, as a chain of claims, each with its evidence (file, row or page, or command).
3. Strength rating (strong / moderate / weak) for the whole argument and for each claim, with reasons.
4. The best counter-argument, and what would make your argument fail.
5. What the team's code and outputs get right, what they get wrong or leave out, and what evidence is missing that would most change your conclusion.
6. A one-paragraph recommendation to U.S. Bancorp's ALCO that your argument supports, labelled as the analyst's view.
