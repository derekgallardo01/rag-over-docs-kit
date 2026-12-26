# RAG Over Your Docs Kit — Citations + Re-Ranker + Golden Evals

[![CI](https://github.com/derekgallardo01/rag-over-docs-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/derekgallardo01/rag-over-docs-kit/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-34D399?style=flat-square)

Retrieval-Augmented Generation pipeline built with the controls a real deployment needs: **citation-first answers** (every claim links to its source document), a **query-aware second-pass re-ranker** (term coverage, heading alignment & exact phrase boosting over raw first-pass retrieval), **strict out-of-corpus refusal**, and a **golden eval set** gated in CI.

- **Live Interactive Demo (GitHub Pages):** https://derekgallardo01.github.io/rag-over-docs-kit/
- **Sample Batch App:** [`examples/question_answering.py`](./examples/question_answering.py)

![RAG Over Your Docs Architecture](./docs/images/rag_over_docs_architecture.png)

---

## Quickstart (Zero API Keys Required)

```bash
pip install -r requirements.txt

# 1. Run 9 pytest tests
python -m pytest -v

# 2. Run the 10-case golden eval suite
python -m evals.run_evals

# 3. Answer a batch of questions against the bundled corpus
python examples/question_answering.py
```

---

## Author

**Derek Gallardo** — AI Systems, Data Pipelines & M365 Automation Architect  
Licensed under the [MIT License](./LICENSE).
