# Multi-Agent Risk Research Architecture Blueprint

## 1. Purpose & Initialization Instructions
This document defines the scaffolding, memory architecture, and agent boundaries for a quantitative risk management research project. 

*Instructions for AI Assistant:* 
Do not begin executing the risk modeling or data extraction yet. Use this specification to help me initialize the directory structure, refine the project thesis in global_plan.md, and draft the system prompts for the Lead Agent and Subagents. Strictly adhere to Anthropic's agentic engineering patterns (examples: Orchestrator-Workers, Context Resets over Compaction, and Structured File-Based Memory). I also encourage searching more publications from Anthropic that are useful enough for our task to be adopted.

---

## 2. Core Architectural Principles (Anthropic Patterns)
* *Orchestrator-Workers Topology:* A central *Lead Researcher Agent* decomposes the problem, maintains the global state, and delegates isolated tasks to specialized *Subagents*. Subagents never communicate directly with each other; they report compressed findings back to the Lead Agent.
* *Context Isolation & Resets (Anti-Context Anxiety):* To prevent models from rushing tasks or losing reasoning quality as the context window fills ("context anxiety"), heavy document ingestion is isolated inside disposable subagent sessions. When a session grows large, perform a *context reset* (clear history and spawn a fresh agent initialized from /memories/global_plan.md) rather than relying solely on in-place conversation compaction.
* *Strict Subagent Boundaries:* Every subagent prompt must explicitly define four constraints:
  1. *Objective:* Single, narrow analytical goal.
  2. *Output Format:* Exact schema (Markdown table, JSON, or structured checklist).
  3. *Allowed Sources/Tools:* Specific folders or tools (e.g., Python interpreter) permitted.
  4. *Exclusions:* Explicit boundaries on what not to analyze to prevent duplicate work across agents.
* *Code-First Quantitative Execution:* LLMs must never perform financial math, ratio calculations, or backtesting via token generation. All numerical work must be executed via deterministic Python scripts in /workspace.

---

## 3. Directory & Memory Structure
To prevent memory clutter and ensure persistence across context resets, all project files follow a strict separation between raw inputs, curated agent memory, and executable code:

text
/risk-project
 ├── /inputs                  # READ-ONLY raw source documents
 │    ├── /papers             # Academic PDFs (methodologies, dated vs. current)
 │    ├── /regulations        # Regulatory frameworks & validation guidelines
 │    ├── /bank_filings       # Public statements, 10-Ks, Pillar 3 disclosures
 │    └── /market_data        # Historical time-series data for backtesting
 ├── /memories                # PERSISTENT AGENT STATE (curated, low-clutter)
 │    ├── global_plan.md      # Lead Agent's polished thesis, scope, & task state
 │    ├── lit_matrix.md       # Triage table of papers (Status, Math, Assumptions)
 │    ├── reg_checklist.md    # Hard compliance thresholds & validation rules
 │    └── bank_profile.md     # Extracted balance sheet figures + exact citations
 ├── /workspace               # EXECUTABLE CODE & ARTIFACTS
 │    ├── /scripts            # Python modeling & backtesting scripts
 │    └── /outputs            # Backtest logs, validation metrics, & plots
 └── /.claude/agents          # Subagent system prompt definitions (.md files)


### Memory Hygiene Rules
* *No Raw Dumps:* Subagents must compress findings before writing to /memories.
* *Mandatory Citations:* Every rule in reg_checklist.md and every figure in bank_profile.md must include the exact source filename, page number, and table/section reference.
* *Handoff Protocol:* Before terminating, a subagent updates its assigned file in /memories and returns only the file path and a 3-bullet executive summary to the Lead Agent.

---

## 4. Agent Roster & Responsibilities

| Agent Role | Context Scope | Primary Responsibility | Target Memory File |
| :--- | :--- | :--- | :--- |
| *Lead Researcher* | Persistent (via resets) | Interviews user to polish rough thesis; manages task queue; synthesizes cross-domain findings; spots backtest gaps. | /memories/global_plan.md |
| *Literature Triage* | Isolated / Disposable | Evaluates /inputs/papers against modern market regimes; separates Foundational/Current from Dated methods; extracts mathematical formulations. | /memories/lit_matrix.md |
| *Regulatory Compliance* | Isolated / Disposable | Parses /inputs/regulations; extracts hard constraints, capital/liquidity thresholds, and model validation requirements. | /memories/reg_checklist.md |
| *Bank Data Extractor* | Isolated / Disposable | Parses /inputs/bank_filings; extracts historical balance sheet inputs, risk-weighted assets, and risk appetite disclosures. | /memories/bank_profile.md |
| *Quant & Backtester* | Isolated + Python Env | Translates selected methodology into Python scripts; runs backtests on /inputs/market_data + bank figures; tests against reg_checklist.md. | /workspace/scripts/ & /outputs/ |

---

## 5. Next Steps for Setup
1. *Thesis Refinement:* Run an interactive session with the Lead Researcher to sharpen the rough risk management goal into concrete target metrics, asset classes, and time horizons.
2. *File Scaffolding:* Create the directory tree above and populate /inputs with available documents.
3. *Prompt Generation:* Generate individual .md system prompt files in /.claude/agents for each of the four subagents using the 4-boundary rule.