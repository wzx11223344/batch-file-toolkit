"""Duplicate detection and safe removal."""

from __future__ import annotations

import os
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable

from .hashes import file_hash


@dataclass
class DupReport:
    groups: dict[str, list[str]] = field(default_factory=dict)
    wasted_bytes: int = 0
    removed: list[str] = field(default_factory=list)


def find_duplicates(paths: list[str], algo: str = "sha256") -> DupReport:
    """Group files by content hash. Each group with >1 member is a dup set."""
    by_hash: dict[str, list[str]] = defaultdict(list)
    sizes: dict[str, int] = {}
    for p in paths:
        if not os.path.isfile(p):
            continue
        try:
            h = file_hash(p, algo)
        except OSError:
            continue
        by_hash[h].append(p)
        sizes[h] = os.path.getsize(p)

    report = DupReport()
    for h, members in by_hash.items():
        if len(members) > 1:
            report.groups[h] = sorted(members)
            report.wasted_bytes += sizes[h] * (len(members) - 1)
    return report


def remove_duplicates(
    report: DupReport,
    keep: str = "first",
    on_remove: Callable[[str], None] | None = None,
) -> DupReport:
    """Delete redundant copies, keeping one per group.

    ``keep='first'`` keeps the alphabetically-first path. ``on_remove`` lets the
    caller preview/log (pass a no-op to do a dry run).
    """
    for members in report.groups.values():
        keep_path = sorted(members)[0] if keep == "first" else members[-1]
        for m in members:
            if m == keep_path:
                continue
            if on_remove is not None:
                on_remove(m)
            else:
                try:
                    os.remove(m)
                except OSError:
                    pass
            report.removed.append(m)
    return report
