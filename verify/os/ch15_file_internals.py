"""Chapter 15 mount namespace examples and independent-open offset checks."""

import io
import os
from pathlib import Path, PurePosixPath
import tempfile


def lookup(absolute, mount_points, filesystems):
    """Resolve a normalized absolute path with no symlinks or dot segments."""
    path = PurePosixPath(absolute)
    mount_point = max(
        (p for p in mount_points if path.is_relative_to(p)),
        key=lambda p: len(p.parts),
    )
    fs_name = mount_points[mount_point]
    inode = filesystems[fs_name].get(path.relative_to(mount_point))
    return None if inode is None else (fs_name, inode)


def main():
    filesystems = {
        "root": {
            PurePosixPath("mnt/study/local.txt"): 90,
            PurePosixPath("media/old.txt"): 93,
        },
        "study": {PurePosixPath("os/notes.txt"): 19},
        "a": {PurePosixPath("todo.txt"): 42},
        "b": {PurePosixPath("todo.txt"): 42},
        "media": {PurePosixPath("new.txt"): 10},
        "data": {PurePosixPath("a/b/x"): 38},
    }
    mounts = {PurePosixPath("/"): "root"}
    assert lookup("/mnt/study/local.txt", mounts, filesystems) == ("root", 90)
    mounts[PurePosixPath("/mnt/study")] = "study"
    assert lookup("/mnt/study/local.txt", mounts, filesystems) is None
    assert lookup("/mnt/study/os/notes.txt", mounts, filesystems) == ("study", 19)
    del mounts[PurePosixPath("/mnt/study")]
    assert lookup("/mnt/study/local.txt", mounts, filesystems) == ("root", 90)

    mounts[PurePosixPath("/mnt/a")] = "a"
    mounts[PurePosixPath("/mnt/b")] = "b"
    first = lookup("/mnt/a/todo.txt", mounts, filesystems)
    second = lookup("/mnt/b/todo.txt", mounts, filesystems)
    assert first == ("a", 42) and second == ("b", 42) and first != second

    mounts[PurePosixPath("/media")] = "media"
    assert lookup("/media/new.txt", mounts, filesystems) == ("media", 10)
    assert lookup("/media/old.txt", mounts, filesystems) is None
    del mounts[PurePosixPath("/media")]
    assert lookup("/media/old.txt", mounts, filesystems) == ("root", 93)
    mounts[PurePosixPath("/mnt/data")] = "data"
    assert lookup("/mnt/data/a/b/x", mounts, filesystems) == ("data", 38)

    with tempfile.TemporaryDirectory() as folder:
        original = Path(folder) / "x.txt"
        alias = Path(folder) / "alias.txt"
        original.write_bytes(b"abcdefghij")
        os.link(original, alias)
        assert os.path.samefile(original, alias)
        with original.open("rb", buffering=0) as left, alias.open("rb", buffering=0) as right:
            assert left.read(1) == b"a"
            assert (left.tell(), right.tell()) == (1, 0)

        with original.open("rb", buffering=0) as left, original.open("rb", buffering=0) as right:
            duplicate = os.dup(left.fileno())
            try:
                assert left.read(5) == b"abcde"
                assert (right.tell(), os.lseek(duplicate, 0, os.SEEK_CUR)) == (0, 5)
            finally:
                os.close(duplicate)

    # Nested mount visibility, separate opens, and inherited offsets.
    layers = {
        "root": {PurePosixPath("opt/data/local.txt"): 1},
        "a": {PurePosixPath("note.txt"): 2, PurePosixPath("archive/r.txt"): 3},
        "b": {PurePosixPath("r.txt"): 4},
    }
    nested = {
        PurePosixPath("/"): "root",
        PurePosixPath("/opt/data"): "a",
        PurePosixPath("/opt/data/archive"): "b",
    }
    assert lookup("/opt/data/note.txt", nested, layers) == ("a", 2)
    assert lookup("/opt/data/archive/r.txt", nested, layers) == ("b", 4)
    assert lookup("/opt/data/local.txt", nested, layers) is None
    del nested[PurePosixPath("/opt/data/archive")]
    assert lookup("/opt/data/archive/r.txt", nested, layers) == ("a", 3)

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "x"
        path.write_bytes(b"abcdef")
        with path.open("rb", buffering=0) as parent, path.open("rb", buffering=0) as fresh:
            assert parent.read(2) == b"ab"
            inherited = os.dup(parent.fileno())
            try:
                parent.close()
                assert (os.read(inherited, 1), os.lseek(inherited, 0, os.SEEK_CUR)) == (b"c", 3)
                assert (fresh.read(2), fresh.tell()) == (b"ab", 2)
            finally:
                os.close(inherited)

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "q11"
        path.write_bytes(b"abcdefghijkl")
        with path.open("rb", buffering=0) as original:
            assert original.read(2) == b"ab"
            inherited = os.dup(original.fileno())
            try:
                assert os.read(inherited, 3) == b"cde"
                assert original.read(1) == b"f"
                assert (os.lseek(inherited, 0, os.SEEK_CUR), original.tell()) == (6, 6)
            finally:
                os.close(inherited)


    cached_file = io.BytesIO(b"wxyz")
    device_file = io.BytesIO(b"abcd")
    for regular_file in (cached_file, device_file):
        assert (len(regular_file.read(4)), regular_file.tell()) == (4, 4)


if __name__ == "__main__":
    main()
    print("Chapter 15 mount path, file identity and open-offset checks passed.")
