"""batch-file-toolkit: safe batch file operations (rename, dedupe, organize, hash)."""

__version__ = "0.1.0"

from .hashes import file_hash, hash_tree
from .dedupe import find_duplicates, remove_duplicates
from .rename import build_rename_plan, apply_plan
from .organize import organize_by_extension, organize_by_date

__all__ = [
    "file_hash",
    "hash_tree",
    "find_duplicates",
    "remove_duplicates",
    "build_rename_plan",
    "apply_plan",
    "organize_by_extension",
    "organize_by_date",
]
