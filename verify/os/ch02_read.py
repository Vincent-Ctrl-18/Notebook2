"""Check the actual lengths and positions of the chapter's file reads."""
from io import BytesIO


def main():
    stream = BytesIO(b"ABC")
    assert stream.read(4) == b"ABC" and stream.tell() == 3
    assert stream.read(4) == b"" and stream.tell() == 3

    stream = BytesIO(b"abcdefghij")
    stream.seek(4)
    assert stream.read(4) == b"efgh" and stream.tell() == 8
    assert stream.read(4) == b"ij" and stream.tell() == 10

    buffer = bytearray([0xFF] * 8)
    assert BytesIO(b"abcde").readinto(buffer) == 5
    assert buffer == b"abcde\xff\xff\xff"


if __name__ == "__main__":
    main()


def verify_chunk_overhead():
    from fractions import Fraction
    from itertools import repeat

    def read_plan(total, chunk):
        full, remainder = divmod(total, chunk)
        requests = list(repeat(chunk, full)) + ([remainder] if remainder else [])
        fixed = 2 * len(requests)
        return len(requests), requests[-1], fixed, fixed + sum(requests) * Fraction(1, 10)

    assert read_plan(1000, 1) == (1000, 1, 2000, 2100)
    assert read_plan(1000, 128) == (8, 104, 16, 116)
    assert read_plan(1000, 256) == (4, 232, 8, 108)


if __name__ == "__main__":
    verify_chunk_overhead()
