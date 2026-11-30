#!/usr/bin/env python3
"""Measure prompt-time wiki context against a golden set, read-only.

The golden set lives outside Git (it holds real prompts). Each item names the project
directory the prompt came from and the wiki documents a person or a real session needed:

  {"schema_version": 1, "items": [{"id": "gj-01", "project": "/path/to/repo",
    "prompt": "...", "expected": ["sys-wiki/aidp/gj/...md"], "thread": "sys-wiki/...md"?}]}

Metrics per run: recall of expected documents in the injected set, hit rate (at least one
expected document injected), record share, latency p50/p95 and how many items resolved to
repo-only. Nothing is recorded as a retrieval trace and no wiki file is written.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wiki_context  # noqa: E402

HOOK_MIN_SCORE = 40
HOOK_MAX_DOCS = 4


def evaluate(golden: dict, *, wiki_root: str | None = None, project_key: str = "project") -> dict:
    rows = []
    for item in golden["items"]:
        started = time.perf_counter()
        try:
            resolved = wiki_context.resolve(Path(item.get(project_key) or item["project"]), wiki_root)
            routed = wiki_context.routed_documents(resolved, item["prompt"])
            error = None
        except Exception as exc:  # an evaluation must report failures, not stop on them
            routed, error = {"documents": [], "mode": "error"}, f"{type(exc).__name__}: {exc}"
        elapsed = time.perf_counter() - started
        documents = routed.get("documents", [])
        injected = [doc.get("relative_path") for doc in documents]
        # What the per-prompt hook actually shows (prompt-wiki-context.mjs MIN_SCORE/MAX_DOCS).
        shown = [doc.get("relative_path") for doc in documents
                 if (doc.get("score") if doc.get("score") is not None else HOOK_MIN_SCORE) >= HOOK_MIN_SCORE][:HOOK_MAX_DOCS]
        expected = [path for path in item.get("expected", []) if path]
        found = [path for path in expected if path in injected]
        thread = item.get("thread")
        rows.append({
            "id": item["id"], "mode": routed.get("mode"), "error": error,
            "seconds": round(elapsed, 3), "injected": injected, "shown": shown,
            "records": sum(1 for doc in documents if doc.get("type") == "record"),
            "expected": len(expected), "found": len(found), "found_shown": sum(1 for p in expected if p in shown),
            "missing": [p for p in expected if p not in injected],
            "thread_hit": (thread in injected) if thread else None,
        })
    scored = [row for row in rows if row["expected"]]
    latencies = sorted(row["seconds"] for row in rows)
    def pct(q: float) -> float:
        return latencies[min(len(latencies) - 1, int(round(q * (len(latencies) - 1))))] if latencies else 0.0
    threads = [row["thread_hit"] for row in rows if row["thread_hit"] is not None]
    summary = {
        "items": len(rows),
        "recall": round(sum(r["found"] for r in scored) / max(1, sum(r["expected"] for r in scored)), 3),
        "hook_recall": round(sum(r["found_shown"] for r in scored) / max(1, sum(r["expected"] for r in scored)), 3),
        "hit_rate": round(sum(1 for r in scored if r["found"]) / max(1, len(scored)), 3),
        "full_recall_items": sum(1 for r in scored if r["found"] == r["expected"]),
        "repo_only_items": sum(1 for r in rows if r["mode"] != "wiki-bounded"),
        "errors": sum(1 for r in rows if r["error"]),
        "record_injections": sum(r["records"] for r in rows),
        "thread_hit_rate": round(sum(threads) / len(threads), 3) if threads else None,
        "latency_p50": round(statistics.median(latencies), 3) if latencies else 0.0,
        "latency_p95": round(pct(0.95), 3),
    }
    return {"summary": summary, "rows": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--golden", required=True)
    parser.add_argument("--wiki-root")
    parser.add_argument("--project-key", default="project",
                        help="golden field naming the project dir (e.g. project_if_connected)")
    parser.add_argument("--out", help="write the full JSON report here")
    parser.add_argument("--baseline", help="compare against an earlier report")
    args = parser.parse_args()
    report = evaluate(json.loads(Path(args.golden).read_text()), wiki_root=args.wiki_root, project_key=args.project_key)
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1))
    summary = report["summary"]
    if args.baseline:
        before = json.loads(Path(args.baseline).read_text())["summary"]
        summary = {key: {"before": before.get(key), "after": value} for key, value in summary.items()}
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
