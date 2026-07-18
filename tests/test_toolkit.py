import os
import tempfile

from batch_file_toolkit.hashes import file_hash, hash_tree
from batch_file_toolkit.dedupe import find_duplicates, remove_duplicates
from batch_file_toolkit.rename import build_rename_plan, apply_plan
from batch_file_toolkit.organize import organize_by_extension, organize_by_date


def _write(tmp, name, content=b"hello"):
    p = os.path.join(tmp, name)
    with open(p, "wb") as f:
        f.write(content)
    return p


def test_file_hash_stable_and_distinct():
    with tempfile.TemporaryDirectory() as d:
        a = _write(d, "a.txt", b"same")
        b = _write(d, "b.txt", b"same")
        c = _write(d, "c.txt", b"different")
        assert file_hash(a) == file_hash(b)
        assert file_hash(a) != file_hash(c)


def test_hash_tree():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "x.txt", b"x")
        sub = os.path.join(d, "sub")
        os.makedirs(sub)
        _write(sub, "y.txt", b"y")
        tree = hash_tree(d)
        assert set(tree) == {"x.txt", os.path.join("sub", "y.txt")}


def test_find_duplicates_one_group():
    with tempfile.TemporaryDirectory() as d:
        p1 = _write(d, "1.txt", b"dup")
        p2 = _write(d, "2.txt", b"dup")
        _write(d, "3.txt", b"unique")
        rep = find_duplicates([p1, p2, os.path.join(d, "3.txt")])
        assert len(rep.groups) == 1
        # wasted = size of one copy
        assert rep.wasted_bytes == os.path.getsize(p1)


def test_remove_duplicates_keeps_one():
    with tempfile.TemporaryDirectory() as d:
        p1 = _write(d, "1.txt", b"dup")
        p2 = _write(d, "2.txt", b"dup")
        rep = find_duplicates([p1, p2])
        removed = []
        remove_duplicates(rep, on_remove=removed.append)
        assert len(removed) == 1
        # the kept one still exists
        assert os.path.exists(p1) or os.path.exists(p2)


def test_rename_plan_preview_and_apply():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "photo_001.jpg", b"x")
        _write(d, "photo_002.jpg", b"y")
        files = [os.path.join(d, f) for f in os.listdir(d)]
        plan = build_rename_plan(files, r"photo_", "img_")
        assert plan.count == 2
        # dry-run first
        seen = []
        apply_plan(plan, on_move=lambda s, t: seen.append((s, t)))
        assert len(seen) == 2
        # real apply
        plan2 = build_rename_plan(files, r"photo_", "img_")
        apply_plan(plan2)
        names = os.listdir(d)
        assert "img_001.jpg" in names and "img_002.jpg" in names


def test_rename_pattern_no_match_no_moves():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "keep.txt", b"x")
        plan = build_rename_plan([os.path.join(d, "keep.txt")], r"zzz", "qqq")
        assert plan.count == 0


def test_organize_by_extension():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "a.pdf", b"1")
        _write(d, "b.pdf", b"2")
        _write(d, "c.png", b"3")
        plan = organize_by_extension(d)  # real move
        assert plan.count == 3
        assert os.path.isdir(os.path.join(d, "pdf"))
        assert os.path.isdir(os.path.join(d, "png"))
        assert set(os.listdir(os.path.join(d, "pdf"))) == {"a.pdf", "b.pdf"}


def test_organize_by_date_dryrun():
    with tempfile.TemporaryDirectory() as d:
        _write(d, "a.txt", b"1")
        moves = []
        plan = organize_by_date(d, on_move=lambda s, t: moves.append((s, t)))
        assert plan.count == 1
        # dry-run: file still in root
        assert os.path.exists(os.path.join(d, "a.txt"))
