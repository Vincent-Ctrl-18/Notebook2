"""Chapter 15 mount namespace examples and independent-open offset checks."""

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


if __name__ == "__main__":
    main()
    print("Chapter 15 mount path, file identity and open-offset checks passed.")
