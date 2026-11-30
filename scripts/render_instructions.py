#!/usr/bin/env python3
"""Write a canonical instruction body into an agent's own instruction file as one managed block.

Codex reads ``~/.codex/AGENTS.md`` as plain text (no ``@import``), and other installers (for
example Flowpass) add their own marked blocks to that same file. A symlink to the canonical body
would let those installers write into the public repository, so the file is generated instead:

- The managed block holds the canonical body verbatim and is replaced on every run.
- Everything outside the block is preserved in place, so another installer's block survives.
- A symlink at the target (the previous layout) is replaced by a real file; nothing is written
  through it.

Usage: render_instructions.py SOURCE TARGET {check|apply}
Prints ``same`` or ``changed``. ``check`` never writes.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys

BEGIN_PREFIX = "<!-- BEGIN AI-WORKING GLOBAL (auto"
END = "<!-- END AI-WORKING GLOBAL (auto) -->"
BLOCK = re.compile(re.escape(BEGIN_PREFIX) + r"[^\n]*-->\n.*?" + re.escape(END) + r"\n?", re.S)


def managed_block(source: str) -> str:
    with open(source, encoding="utf-8") as handle:
        body = handle.read().rstrip("\n")
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]
    begin = f"{BEGIN_PREFIX} · edit the canonical file and run ./bootstrap.sh · sha256:{digest}) -->"
    return f"{begin}\n{body}\n{END}\n"


def real_text(target: str) -> str | None:
    if os.path.islink(target) or not os.path.isfile(target):
        return None
    with open(target, encoding="utf-8") as handle:
        return handle.read()


def is_current(block: str, text: str | None) -> bool:
    """The managed block is present, first and exact. Other content is not ours to judge."""
    return text is not None and text.startswith(block) and len(BLOCK.findall(text)) == 1


def desired_text(block: str, text: str | None) -> str:
    rest = BLOCK.sub("", text).strip("\n") if text is not None else ""
    return block + (f"\n{rest}\n" if rest else "")


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[2] not in ("check", "apply"):
        print(__doc__, file=sys.stderr)
        return 2
    source, target, mode = argv
    block, text = managed_block(source), real_text(target)
    if is_current(block, text):
        print("same")
        return 0
    desired = desired_text(block, text)
    if mode == "apply":
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        temporary = f"{target}.ai-working-tmp"
        with open(temporary, "w", encoding="utf-8") as handle:
            handle.write(desired)
        os.chmod(temporary, 0o644)
        os.replace(temporary, target)  # Replaces a symlink itself, never its destination.
    print("changed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
