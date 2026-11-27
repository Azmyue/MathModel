---
name: mathematical-modeling
title: Mathematical Modeling Pipeline
description: "Math modeling, optimization, and simulation to paper."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [Math, Modeling, Optimization, Simulation, LaTeX, Competition, MCM, ICM, CUMCM, Data Analysis, Visualization]
    category: research
    related_skills: [math-modeling-contest, paper-writing-templates, mathmodelagent, 3coding-visual, nature-academic-search, nature-paper-card, nature-ref-verifier, nature-figure, nature-statistics, arxiv, grounded-citations, jupyter-live-kernel, litprog-skill, plan, pdf, docx, xlsx]
---

# Mathematical Modeling Pipeline

End-to-end pipeline for mathematical modeling competitions (MCM/ICM, CUMCM) and
applied modeling projects. Covers: problem analysis, literature review, model
assumption, model construction, numerical solution, sensitivity analysis,
visualization, and paper writing.

This is a **distinct class** from ML paper writing — see `research-paper-writing`
for NeurIPS/ICML/ICLR papers. The overlap is in the paper-writing phase; the
modeling and computation phases are entirely different.

## Pipeline Stages

### Stage 1: Problem Analysis & Planning
- Read the problem statement carefully, identify decision variables, objectives, constraints.
- Use the `plan` skill to write a structured implementation plan.
- Identify the modeling type: optimization, differential equations, statistical,
  graph theory, simulation, machine learning, or hybrid.

### Stage 2: Literature Review
- Use the `arxiv` skill to search relevant papers (categories: `math.OC`, `math.AP`, `cs.AI`, `stat.ML`).
- Use the `grounded-citations` skill to track sources and prevent hallucinated references.
- Use `paper-mcp` (external MCP) for arXiv/Semantic Scholar/OpenAlex unified search.

### Stage 3: Model Construction
- Symbolic derivation: SymPy (Python), or `fermat-mcp` MCP server.
- Complex computation: Wolfram Alpha via `mcp-wolframalpha`, or Mathematica via `mathematica-mcp`.
- Graph/network models: NetworkX, or `networkx-mcp-server` MCP.
- System dynamics / differential equations: `stella-mcp` MCP, or SciPy `solve_ivp` / `odeint`.
- Optimization: PuLP/CVXPY/OR-Tools, or `optuna-mcp` MCP for hyperparameter optimization.
- Statistical modeling: statsmodels, scikit-learn; R via `MCPR` MCP.

### Stage 4: Numerical Solution & Computation
- Use `jupyter-live-kernel` skill for iterative, stateful Python exploration.
- Use `execute_code` for one-shot scripts.
- Competition coding stage: load `3coding-visual` and run with `/mnt/data20g/math-modeling/.venv/bin/python` (or `mma doctor` first).
- Use `jupyter-mcp-server` (external MCP, 1239★) for AI-controlled Jupyter notebooks.

### Stage 5: Results Analysis & Visualization
- matplotlib + SciencePlots for publication-quality figures.
- `mma figure --list` / `mathmodel-figure-templates` for Taylor/raincloud/ROC-style charts (replace simulated data).
- `vizro-mcp` MCP for dashboards; `mcp-server-data-exploration` for CSV analysis.
- Sensitivity analysis: vary parameters, plot result envelopes.

### Stage 6: Paper Writing
- **CUMCM/MCM contest paper:** `math-modeling-contest` + `paper-writing-templates`, not this stage's ML templates.
- Other Chinese contests (Huawei / 华数 / 五一 / 电工): `5writing` LaTeX templates.
- Use `research-paper-writing` skill only for NeurIPS/ICML-style papers.
- Gate: `mma writing-check` after the tex exists.

## Environment Setup

The server typically needs these packages (check before starting):

```bash
pip install scipy matplotlib pandas scikit-learn pulp cvxpy statsmodels seaborn plotly
# For LaTeX:
sudo apt-get install texlive-full pandoc
# Or minimal:
sudo apt-get install texlive-latex-extra texlive-fonts-recommended texlive-science pandoc
```

Already available on this server: `numpy`, `sympy`, `networkx`.
Contest coding venv: `/mnt/data20g/math-modeling/.venv` (numpy/scipy/pandas/matplotlib/sklearn/openpyxl). Use it via `mma doctor` / `$MMA_PY`.

## MCP Server Catalog

See `references/mcp-catalog.md` for the full curated list of MCP servers
organized by pipeline stage, with GitHub links and star counts.

## Pitfalls

1. **Missing packages mid-modeling**: SciPy, matplotlib, pandas are NOT installed
   by default — check and install BEFORE starting computation, not during.
2. **LaTeX not installed**: The server may not have `texlive` or `pandoc`. Without
   these, the `litprog-skill` and `research-paper-writing` LaTeX workflows will fail.
   Install first or fall back to `docx` skill.
3. **GitHub API rate limiting**: When searching for MCP repos via GitHub API,
   unauthenticated requests are limited to 10/minute. Batch searches or use a token.
4. **Math modeling ≠ ML papers**: Don't use `research-paper-writing` skill for the
   modeling itself — it's designed for NeurIPS/ICML experiments, not optimization/
   differential equation problems. Use it only for the final paper formatting phase.

## Overlap Note

`research-paper-writing` covers NeurIPS/ICML/ICLR ML papers — its LaTeX templates
and experiment-design methodology overlap with this skill's Stage 6 (Paper Writing).
If the user is writing a competition modeling paper (not an ML paper), use THIS skill
for the full pipeline and borrow only the LaTeX/BibTeX formatting from `research-paper-writing`.

## Cross-References

- `research-paper-writing` — LaTeX templates, BibTeX, experiment design for academic papers
- `arxiv` — Literature search via arXiv API + Semantic Scholar
- `grounded-citations` — Citation tracking and fact-checking
- `jupyter-live-kernel` — Stateful Python REPL for iterative modeling
- `litprog-skill` — Literate programming: Markdown + code → PDF
- `plan` — Implementation planning before modeling
- `mathmodelagent` — MathModelAgent stages (coding, drawio, verify, cup templates)
- `3coding-visual` / `4drawio` / `6verity` — contest compute / non-data figures / writing gate
