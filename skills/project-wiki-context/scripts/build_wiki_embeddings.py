#!/usr/bin/env python3
"""Build or refresh the local semantic index for wiki retrieval (P6, 2026-12-03).

Embeds each canonical note's title + body with a local Ollama model (bge-m3) and stores unit
vectors keyed by path and body hash in ~/.local/state/ai-working/wiki-embeddings.jsonl. Only notes
whose body changed are re-embedded. Note text never leaves this machine. Retrieval ignores an
entry whose body hash no longer matches, so a stale index can only miss, never mislead.

  build_wiki_embeddings.py [--wiki-root PATH] [--batch 32]
  build_wiki_embeddings.py --install-agent   # hourly refresh LaunchAgent (macOS, machine-local)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wiki_context as wc  # noqa: E402


def embed(texts: list[str]) -> list[list[float]]:
    request = urllib.request.Request(wc.SEMANTIC_URL, data=json.dumps({"model": wc.SEMANTIC_MODEL, "input": texts}).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        vectors = json.load(response)["embeddings"]
    out = []
    for vector in vectors:
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        out.append([round(value / norm, 5) for value in vector])
    return out


def note_text(title: str, body: str) -> str:
    body = re.sub(r"\[\[.*?\]\]|raw-event:\S+", "", body)
    return f"{title}\n{body}"[:3000]


LABEL = "com.ai-working.wiki-embeddings"


def install_agent() -> int:
    """Hourly refresh (only changed notes are re-embedded; usually a few seconds)."""
    import plistlib
    import subprocess
    plist = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
    log = Path.home() / ".local/state/ai-working/wiki-embeddings.log"
    plist.write_bytes(plistlib.dumps({
        "Label": LABEL, "ProgramArguments": [sys.executable, str(Path(__file__).resolve())],
        "StartCalendarInterval": [{"Minute": 20}], "RunAtLoad": True, "ProcessType": "Background",
        "StandardOutPath": str(log), "StandardErrorPath": str(log)}))
    subprocess.run(["launchctl", "bootout", f"gui/{__import__('os').getuid()}", str(plist)], capture_output=True)
    subprocess.run(["launchctl", "bootstrap", f"gui/{__import__('os').getuid()}", str(plist)], check=True)
    print(json.dumps({"installed": str(plist)}))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wiki-root")
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--install-agent", action="store_true")
    args = parser.parse_args(argv)
    if args.install_agent:
        return install_agent()
    root = wc.find_wiki_root(args.wiki_root)
    existing = wc.load_semantic_index(root)
    rows, todo = [], []
    for path in sorted((root / "sys-wiki").rglob("*.md")):
        if path.name == "index.md" or path.is_symlink():
            continue
        try:
            metadata, body = wc.parse_frontmatter(path)
        except (OSError, UnicodeError):
            continue
        relative = path.relative_to(root).as_posix()
        sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
        if existing.get(relative, ("",))[0] == sha:
            rows.append({"root": str(root), "model": wc.SEMANTIC_MODEL, "path": relative, "sha": sha, "v": existing[relative][1]})
        else:
            todo.append((relative, sha, note_text(metadata.get("title", path.stem), body)))
    for start in range(0, len(todo), args.batch):
        chunk = todo[start:start + args.batch]
        for (relative, sha, _), vector in zip(chunk, embed([text for _, _, text in chunk])):
            rows.append({"root": str(root), "model": wc.SEMANTIC_MODEL, "path": relative, "sha": sha, "v": vector})
    wc.SEMANTIC_INDEX.parent.mkdir(parents=True, exist_ok=True)
    temporary = wc.SEMANTIC_INDEX.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")
    temporary.replace(wc.SEMANTIC_INDEX)
    print(json.dumps({"notes": len(rows), "embedded": len(todo), "index": str(wc.SEMANTIC_INDEX)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
