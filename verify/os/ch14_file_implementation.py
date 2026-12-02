"""Chapter 14 block addressing, FD behavior and journal state checks."""

import os
from pathlib import Path
import tempfile


def walk_directory(table, root_inode, names):
    route = [root_inode]
    for name in names:
        route.append(table[route[-1]][name])
    return route


def follow_fat(first, fat, file_block):
    for _ in range(file_block):
        first = fat[first]
    return first


def indirect_indices(index, direct, fanout):
    """Find the level and entries in the traditional inode block map."""
    if index < direct:
        return 0, (index,)
    remaining = index - direct
    for level in range(1, 4):
        capacity = fanout ** level
        if remaining < capacity:
            indices = []
            for digit in range(level - 1, -1, -1):
                slot, remaining = divmod(remaining, fanout ** digit)
                indices.append(slot)
            return level, tuple(indices)
        remaining -= capacity
    raise IndexError(index)


def allocate(bitmap, length):
    start = bitmap.index("0" * length)
    updated = bitmap[:start] + "1" * length + bitmap[start + length:]
    return list(range(start, start + length)), updated


def simulate_crash(after):
    """Persist the prefix of a five-step atomic-block teaching trace, then replay."""
    home = {"inode": None, "used": False}
    desired = {"inode": 50, "used": True}
    log = {}
    committed = False
    data_present = False
    for step in range(1, after + 1):
        if step == 1:
            data_present = True
        elif step == 2:
            log.update(desired)
        elif step == 3:
            committed = True
        elif step == 4:
            home["inode"] = desired["inode"]
        else:
            home["used"] = desired["used"]
            committed = False
    if committed:
        home.update(log)
    return home, data_present


def main():
    table = {0: "stdin", 1: "stdout", 2: "stderr"}
    del table[1]
    available = next(fd for fd in range(3) if fd not in table)
    table[available] = "log.txt"
    assert (available, table[2]) == (1, "stderr")

    directory = {2: {"abc": 83}, 83: {"xyz": 45}, 45: {"f.txt": 92}}
    assert walk_directory(directory, 2, ["abc", "xyz", "f.txt"]) == [2, 83, 45, 92]

    block, offset = divmod(9000, 4096)
    assert (block, offset, 200 + block) == (2, 808, 202)
    assert follow_fat(200, {200: 91, 91: 314}, block) == [200, 91, 314][block] == 314
    assert indirect_indices(1040, 12, 4096 // 4) == (2, (0, 4))
    assert indirect_indices(11, 12, 1024) == (0, (11,))
    assert indirect_indices(1035, 12, 1024) == (1, (1023,))
    assert indirect_indices(1036, 12, 1024) == (2, (0, 0))

    assert allocate("11000101", 3) == ([2, 3, 4], "11111101")
    bits = 8 * 1024 * 8
    assert (bits, bits * 4096 // (1024 ** 2)) == (65536, 256)
    for step in (0, 1, 2):
        assert simulate_crash(step)[0] == {"inode": None, "used": False}
    for step in (3, 4, 5):
        assert simulate_crash(step) == ({"inode": 50, "used": True}, True)

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "offset-example.txt"
        path.write_bytes(b"abcd")
        with path.open("rb", buffering=0) as first, path.open("rb", buffering=0) as second:
            duplicate = os.dup(first.fileno())
            try:
                assert first.read(2) == b"ab"
                assert second.tell() == 0
                assert os.lseek(duplicate, 0, os.SEEK_CUR) == 2
            finally:
                os.close(duplicate)

    block, offset = divmod(12345, 4096)
    assert (block, 800 + block, offset) == (3, 803, 57)
    assert 4096 * (4096 // 4) == 4 * (1024 ** 2)
    assert allocate("10110001", 2) == ([4, 5], "10111101")

    # Extents, allocator trace and redo with/without persistent home state.
    extents = [(0, 300, 2), (4, 900, 3)]
    def locate_extent(byte_offset):
        index, within = divmod(byte_offset, 4096)
        for file_start, volume_start, length in extents:
            if 0 <= index - file_start < length:
                volume_block = volume_start + index - file_start
                return index, within, volume_block, 2048 + 8 * volume_block
        return index, within, None, None


    assert locate_extent(24677) == (6, 101, 902, 9264)
    assert locate_extent(12345) == (3, 57, None, None)
    blocks, bitmap = allocate("110011001000", 3)
    assert (blocks, bitmap) == ([9, 10, 11], "110011001111")
    bitmap = bitmap[:4] + "00" + bitmap[6:]
    assert bitmap == "110000001111"
    assert allocate(bitmap, 4) == ([2, 3, 4, 5], "111111001111")
    assert "111111001111".count("0") * 4 == 8

    updates = [(True, 20), (False, 30)]
    for home in (10, 20):
        for committed, value in updates:
            if committed:
                home = value
        assert home == 20
    assert 0 <= 7 - 5 < 4 and 100 + 7 - 5 == 102 and not 0 <= 9 - 5 < 4
    assert 16384 // 8 == 2048 and 16384 * 2 // 1024 == 32
    assert indirect_indices(515, 4, 4096 // 8) == (1, (511,))
    assert indirect_indices(516, 4, 4096 // 8)[0] == 2


if __name__ == "__main__":
    main()
    print("Chapter 14 FD, path, block indexing, free-space and journal checks passed.")
