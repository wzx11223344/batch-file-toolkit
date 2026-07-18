"""File hashing helpers (content-addressed identity)."""

from __future__ import annotations

import hashlib
import os
from typing import Iterator


def file_hash(path: str, algo: str = "sha256", chunk: int = 1 << 20) -> str:
    """Return the hex digest of a file's contents."""
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def hash_tree(root: str, algo: str = "sha256") -> dict[str, str]:
    """Map ``relative_path -> hash`` for every regular file under ``root``."""
    out: dict[str, str] = {}
    for dirpath, _, files in os.walk(root):
        for fn in files:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            out[rel] = file_hash(full, algo)
    return out
