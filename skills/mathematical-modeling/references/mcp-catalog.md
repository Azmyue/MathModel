# MCP Server Catalog for Mathematical Modeling

Curated from GitHub API search + awesome-mcp-servers list (August 2026).
Organized by pipeline stage.

## 1. Math Computation Engines

| MCP | Stars | Lang | Description | Repo |
|-----|-------|------|-------------|------|
| **fermat-mcp** | 20★ | Python | SymPy + NumPy + Matplotlib unified. Best for symbolic/numeric math + plotting. | https://github.com/abhiphile/fermat-mcp |
| **math-mcp** | 170★ | TypeScript | Basic arithmetic, statistics, trigonometry. Simple but popular. | https://github.com/EthanHenrickson/math-mcp |
| **mathematica-mcp** | 41★ | Python | Connects to Wolfram Mathematica for symbolic computation, visualization, notebook automation. Requires Mathematica 14+ license. | https://github.com/AbhiRawat4841/mathematica-mcp |
| **mcp-wolframalpha** | 84★ | Python | Wolfram Alpha API. Natural language math/science queries. Requires API key. | https://github.com/akalaric/mcp-wolframalpha |
| **MCP-Mathematics** | 13★ | — | Comprehensive math computation server. | https://github.com/SHSharkar/MCP-Mathematics |
| **vibe-math-mcp** | 6★ | — | High-performance math with Polars for optimized data operations. | https://github.com/apetta/vibe-math-mcp |

## 2. Jupyter / Code Execution

| MCP | Stars | Lang | Description | Repo |
|-----|-------|------|-------------|------|
| **jupyter-mcp-server** | 1239★ | Python | Real-time control of Jupyter Notebooks by AI. Cell manipulation, code execution, output reading. Best in class. | https://github.com/datalayer/jupyter-mcp-server |
| **jupyter-notebook-mcp** | — | Python | Connects Jupyter Notebook to AI for direct interaction. | https://github.com/jjsantos01/jupyter-notebook-mcp |

## 3. Data Analysis & Visualization

| MCP | Stars | Lang | Description | Repo |
|-----|-------|------|-------------|------|
| **networkx-mcp-server** | — | Python | Graph analysis and visualization via NetworkX. Network models, centrality, pathfinding. | https://github.com/Bright-L01/networkx-mcp-server |
| **optuna-mcp** | — | Python | Official Optuna MCP: hyperparameter search and optimization task orchestration. | https://github.com/optuna/optuna-mcp |
| **mcp-server-data-exploration** | — | Python | Autonomous CSV data exploration with intelligent insights. | https://github.com/reading-plus-ai/mcp-server-data-exploration |
| **vizro-mcp** | — | Python | McKinsey's tool for validated data charts and dashboards. | https://github.com/mckinsey/vizro-mcp |
| **MCPR** | — | — | Model Context Protocol for R: AI agents in interactive live R sessions. Statistical modeling. | https://github.com/phisanti/MCPR |
| **stella-mcp** | — | Python | Stella system dynamics models (.stmx, XMILE format). Differential equation simulation. | https://github.com/bradleylab/stella-mcp |
| **mcp-echarts** | — | — | Generate Apache ECharts visualizations dynamically. | https://github.com/hustcc/mcp-echarts |
| **mcp-mermaid** | — | — | Generate Mermaid diagrams and charts dynamically. | https://github.com/hustcc/mcp-mermaid |
| **kaggle-mcp** | — | Python | Connect to Kaggle: download and analyze datasets. | https://github.com/arrismo/kaggle-mcp |

## 4. Paper Writing & LaTeX

| MCP | Stars | Lang | Description | Repo |
|-----|-------|------|-------------|------|
| **overleaf-mcp** | 45★ | Python | Overleaf project sync via Git. Read/write LaTeX files, parse sections/equations/citations. | https://github.com/YounesBensafia/overleaf-mcp-server |
| **paper-mcp** | 0★ | Python | 41 tools: arXiv/S2/OpenAlex search + full-text retrieval + image→LaTeX OCR + LaTeX lint + PDF→text. Hosted at latex-tools.online/mcp. | https://github.com/MCPServings/paper-mcp |
| **tome-mcp / precis-mcp** | 1★ | Python | Research paper library: PDFs, BibTeX, semantic search (ChromaDB), citations, Semantic Scholar integration. Deprecated → use `precis-mcp`. | https://github.com/retospect/tome-mcp |
| **scitex-writer** | — | Python | LaTeX compilation system with automatic versioning, diff generation, cross-platform reproducibility. | https://github.com/scitex-ai/scitex-writer |
| **latex-mathml-mcp** | 7★ | Node.js | Converts LaTeX math expressions to MathML format via MathJax-node. | https://github.com/HappyAny/latex-mathml-mcp-server |

## 5. Literature Search & Citation

| MCP | Stars | Lang | Description | Repo |
|-----|-------|------|-------------|------|
| **semantic-scholar-mcp** | — | — | Semantic Scholar API: citation graph, author profiles, paper recommendations. | https://github.com/smaniches/semantic-scholar-mcp |
| **scholar-sidekick-mcp** | — | — | Academic search assistant. | https://github.com/mlava/scholar-sidekick-mcp |

## Recommended Stack for Math Modeling

Minimal (install 2 MCPs):
1. `fermat-mcp` — covers SymPy + NumPy + Matplotlib (model + compute + plot)
2. `jupyter-mcp-server` — interactive notebook control

Full stack (add for paper phase):
3. `overleaf-mcp` — if using Overleaf for LaTeX
4. `paper-mcp` — literature search + LaTeX tools
5. `networkx-mcp-server` — if graph theory models needed
6. `optuna-mcp` — if optimization problems needed
