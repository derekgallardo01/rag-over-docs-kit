"""Run the 10-case golden eval suite checking top-1 precision, citations & refusals."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from rag_over_docs import RAGPipeline

GOLDEN_PATH = Path(__file__).resolve().parent / "golden_eval.json"


def run_evals(golden_path: Path = GOLDEN_PATH) -> dict[str, Any]:
    cases = json.loads(golden_path.read_text(encoding="utf-8"))
    pipeline = RAGPipeline()
    passed = 0
    results: list[dict[str, Any]] = []

    for case in cases:
        res = pipeline.answer(case["query"])
        if case["expect_refusal"]:
            ok = res.refused and len(res.citations) == 0
            detail = f"refused={res.refused} citations={len(res.citations)}"
        else:
            top_doc = res.citations[0].doc_id if res.citations else None
            has_url = bool(res.citations and res.citations[0].source_url.startswith("https://"))
            has_text = case["expected_substring"] in res.answer
            ok = (not res.refused) and (top_doc == case["expected_doc_id"]) and has_url and has_text
            detail = f"top_doc={top_doc} url={has_url} substring={has_text}"
        if ok:
            passed += 1
        results.append({"id": case["id"], "passed": ok, "detail": detail})

    return {"total": len(cases), "passed": passed, "results": results}


def main() -> int:
    summary = run_evals()
    print(f"Golden Eval Suite: {summary['passed']}/{summary['total']} cases PASSED")
    for item in summary["results"]:
        mark = "PASS" if item["passed"] else "FAIL"
        print(f"  [{mark}] {item['id']} -> {item['detail']}")
    return 0 if summary["passed"] == summary["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
