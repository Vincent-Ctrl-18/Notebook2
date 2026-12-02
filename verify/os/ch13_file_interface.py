"""Chapter 13 examples and self-test checks using independent byte/path operations."""

import io
import mmap
import posixpath
import tempfile


def mode_string(mode):
    """Decode each owner's three access bits in conventional rwx order."""
    return "".join(
        letter if mode & (1 << bit) else "-"
        for bit, letter in zip(range(8, -1, -1), "rwxrwxrwx")
    )


def namespace_state(directory, symlink_target, open_handle):
    """A simple read-only model of the one target inode in example 13.3."""
    inode = 17
    links = list(directory.values()).count(inode)
    symlink_resolves = directory.get(symlink_target) == inode
    still_referenced = links > 0 or open_handle
    return links, symlink_resolves, open_handle, still_referenced


def main():
    stream = io.BytesIO(b"abcdefghij")
    assert (stream.read(3), stream.tell()) == (b"abc", 3)
    assert stream.seek(2, io.SEEK_CUR) == 5
    assert (stream.read(4), stream.tell()) == (b"fghi", 9)
    assert posixpath.normpath(posixpath.join("/home/lin/class", "../shared/./os.txt")) == (
        "/home/lin/shared/os.txt"
    )

    names = {"a": 17, "b": 17}
    assert namespace_state(names, "a", True) == (2, True, True, True)
    del names["a"]
    assert namespace_state(names, "a", True) == (1, False, True, True)
    del names["b"]
    assert namespace_state(names, "a", True) == (0, False, True, True)
    assert namespace_state(names, "a", False) == (0, False, False, False)

    assert mode_string(0o640) == "rw-r-----"
    assert mode_string(0o761) == "rwxrw---x"
    assert 8192 + 100 == 8292

    stream.seek(8)
    assert (len(stream.read(4)), stream.tell(), len(stream.read(4))) == (2, 10, 0)
    records = [bytes([i]) * 96 for i in range(10)]
    assert b"".join(records).index(b"\x07" * 96) == 672
    assert posixpath.normpath(posixpath.join("/home/lin/os", "../notes/x")) == (
        "/home/lin/notes/x"
    )
    assert mode_string(0o754) == "rwxr-xr--"

    with tempfile.TemporaryFile() as file:
        file.write(b"abcd")
        file.flush()
        with mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_COPY) as private:
            private[0:1] = b"x"
            assert private[:4] == b"xbcd"
        file.seek(0)
        assert file.read() == b"abcd"

    # Further interface examples use a fresh stream and byte slice.
    first_open, second_open = [io.BytesIO(b"ABCDEFGHIJ") for _ in range(2)]
    assert (first_open.read(2), first_open.tell()) == (b"AB", 2)
    assert (second_open.getvalue()[7:9], second_open.tell()) == (b"HI", 0)
    assert first_open.seek(1, io.SEEK_CUR) == 3
    assert (first_open.read(2), first_open.tell(), second_open.tell()) == (b"DE", 5, 0)
    assert (second_open.read(1), second_open.tell()) == (b"A", 1)
    assert divmod(4096 + 5000, 4096) == (2, 904)
    assert 0 <= 5000 < 8192 and not 0 <= 8192 < 8192
    assert 4096 + 5000 == 9096
    def permissions(directory, file):
        search = directory & 1
        return (
            bool(directory & 4),
            bool(search and file & 4),
            bool(search and file & 2),
            bool(search and directory & 2),
        )

    assert permissions(0o705 & 7, 0o644 & 7) == (True, True, False, False)
    assert permissions(0o704 & 7, 0o644 & 7) == (True, False, False, False)
    assert (64 + 9 * 96, 64 + 10 * 96) == (928, 1024)
    assert posixpath.normpath(posixpath.join("/home/lin", "../archive/v2", "x")) == "/home/archive/v2/x"
    assert 16384 + 12 == 16396


if __name__ == "__main__":
    main()
    print("Chapter 13 byte offsets, path lookup, links, mode bits and private mapping passed.")
