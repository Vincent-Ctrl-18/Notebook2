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


def main():
    assert blocked_and_ready(1, 4, 5) == (3, 1)
    assert blocked_and_ready(2, 8, 10) == (6, 2)
    assert list(fork_trace(2)) == [("A", "B"), ("A", "B", "C", "D")]
    assert [len(stage) for stage in fork_trace(3)] == [2, 4, 8]
    assert read_closed_pipe(b"ABC", 2) == [b"AB", b"C", b""]
    assert read_closed_pipe(b"ABCDE", 3) == [b"ABC", b"DE", b""]


if __name__ == "__main__":
    main()
