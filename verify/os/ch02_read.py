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
