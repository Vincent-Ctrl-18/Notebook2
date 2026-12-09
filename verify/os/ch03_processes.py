"""Check process traces, fork tree counts, and reads from a closed pipe."""
import os


def fork_trace(rounds):
    outstanding = ["A"]
    for _ in range(rounds):
        children = [chr(65 + len(outstanding) + i) for i in range(len(outstanding))]
        outstanding.extend(children)
        yield tuple(outstanding)


def blocked_and_ready(start, ready, dispatch):
    segments = [*zip([start, ready], [ready, dispatch])]
    return tuple(len(range(a, b)) for a, b in segments)


def read_closed_pipe(data, count):
    reader, writer = os.pipe()
    try:
        try:
            assert os.write(writer, data) == len(data)
        finally:
            os.close(writer)

        chunks = []
        while True:
            chunk = os.read(reader, count)
            chunks.append(chunk)
            if not chunk:
                return chunks
    finally:
        os.close(reader)


def verify_pipe_with_retained_writer():
    """Example 3.3: duplicate the kernel reference that a child inherits."""
    from errno import EAGAIN

    reader, writer = os.pipe()
    with (
        os.fdopen(reader, "rb", buffering=0) as child_read,
        os.fdopen(writer, "wb", buffering=0) as parent_write,
    ):
        with os.fdopen(os.dup(writer), "wb", buffering=0):
            assert parent_write.write(b"ABC") == 3
            parent_write.close()
            assert os.read(child_read.fileno(), 2) == b"AB"
            assert os.read(child_read.fileno(), 2) == b"C"
            os.set_blocking(child_read.fileno(), False)
            try:
                os.read(child_read.fileno(), 2)
            except BlockingIOError as error:
                assert error.errno == EAGAIN
            else:
                raise AssertionError("An empty pipe with an open writer must report EAGAIN")
        assert os.read(child_read.fileno(), 2) == b""


def main():
    assert blocked_and_ready(1, 4, 5) == (3, 1)
    assert blocked_and_ready(2, 8, 10) == (6, 2)
    assert list(fork_trace(2)) == [("A", "B"), ("A", "B", "C", "D")]
    assert [len(stage) for stage in fork_trace(3)] == [2, 4, 8]
    assert read_closed_pipe(b"ABC", 2) == [b"AB", b"C", b""]
    assert read_closed_pipe(b"ABCDE", 3) == [b"ABC", b"DE", b""]
    verify_pipe_with_retained_writer()


if __name__ == "__main__":
    main()


def verify_branch_wait_and_offsets():
    from tempfile import TemporaryDirectory
    from pathlib import Path

    def markers(who_forks_again):
        visits = [("A", "parent"), ("B", "child")]
        for actor, branch in visits[:]:
            if branch == who_forks_again:
                visits.append((actor + "_child", "second"))
        return tuple(actor for actor, _ in visits)

    assert markers("child") == ("A", "B", "B_child")
    assert markers("parent") == ("A", "B", "A_child")
    assert blocked_and_ready(2, 5, 7) == (3, 2)
    assert max(0, 5 - 6) == 0
    with TemporaryDirectory() as temp:
        path = Path(temp, "data")
        path.write_bytes(b"ABCDE")
        with open(path, "rb", buffering=0) as parent:
            with os.fdopen(os.dup(parent.fileno()), "rb", buffering=0) as inherited:
                assert parent.read(2) == b"AB"
                assert inherited.read(1) == b"C" and parent.tell() == 3
                with open(path, "rb", buffering=0) as independent:
                    assert independent.read(1) == b"A" and independent.tell() == 1
                assert parent.tell() == 3
        with open(path, "rb", buffering=0) as a, open(path, "rb", buffering=0) as b:
            assert a.read(2) == b"AB" and b.read(1) == b"A"
            assert (a.tell(), b.tell()) == (2, 1)


if __name__ == "__main__":
    verify_branch_wait_and_offsets()
