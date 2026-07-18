"""Move files into folders by extension or by modification date."""

from __future__ import annotations

import os
import shutil
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class OrganizePlan:
    moves: list[tuple[str, str]] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.moves)

    def preview(self) -> str:
        return "\n".join(f"{s}  ->  {d}" for s, d in self.moves)


def organize_by_extension(root: str, on_move: Callable[[str, str], None] | None = None) -> OrganizePlan:
    """Group files into subfolders named by extension (``.pdf``, ``.jpg``…)."""
    plan = OrganizePlan()
    buckets: dict[str, list[str]] = defaultdict(list)
    for name in os.listdir(root):
        full = os.path.join(root, name)
        if os.path.isfile(full):
            ext = os.path.splitext(name)[1].lower() or ".other"
            buckets[ext].append(full)

    for ext, files in buckets.items():
        dest_dir = os.path.join(root, ext.lstrip("."))
        for f in files:
            dst = os.path.join(dest_dir, os.path.basename(f))
            plan.moves.append((f, dst))
            if on_move is not None:
                on_move(f, dst)
            else:
                os.makedirs(dest_dir, exist_ok=True)
                shutil.move(f, dst)
    return plan


def organize_by_date(root: str, on_move: Callable[[str, str], None] | None = None) -> OrganizePlan:
    """Group files into ``YYYY-MM`` folders by modification time."""
    plan = OrganizePlan()
    for name in os.listdir(root):
        full = os.path.join(root, name)
        if not os.path.isfile(full):
            continue
        mtime = os.path.getmtime(full)
        ym = time.strftime("%Y-%m", time.localtime(mtime))
        dest_dir = os.path.join(root, ym)
        dst = os.path.join(dest_dir, name)
        plan.moves.append((full, dst))
        if on_move is not None:
            on_move(full, dst)
        else:
            os.makedirs(dest_dir, exist_ok=True)
            shutil.move(full, dst)
    return plan
