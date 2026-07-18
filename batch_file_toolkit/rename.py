"""Bulk renaming with a preview plan (dry-run first)."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class RenamePlan:
    moves: list[tuple[str, str]] = field(default_factory=list)

    def preview(self) -> str:
        return "\n".join(f"{src}  ->  {dst}" for src, dst in self.moves)

    @property
    def count(self) -> int:
        return len(self.moves)


def build_rename_plan(
    files: list[str],
    pattern: str,
    replacement: str,
    case_sensitive: bool = True,
) -> RenamePlan:
    """Build a plan: regex-``pattern`` ➜ ``replacement`` on each basename.

    Works on basenames only (never touches directories), so it can't escape the
    folder. ``replacement`` may use ``\\1`` backrefs.
    """
    flags = 0 if case_sensitive else re.IGNORECASE
    rx = re.compile(pattern, flags)
    plan = RenamePlan()
    for f in files:
        if not os.path.isfile(f):
            continue
        base = os.path.basename(f)
        new_base = rx.sub(replacement, base)
        if new_base != base:
            plan.moves.append((f, os.path.join(os.path.dirname(f), new_base)))
    return plan


def apply_plan(plan: RenamePlan, on_move: Callable[[str, str], None] | None = None) -> int:
    """Execute a plan (or preview via ``on_move``)."""
    done = 0
    for src, dst in plan.moves:
        if on_move is not None:
            on_move(src, dst)
        else:
            os.rename(src, dst)
        done += 1
    return done
