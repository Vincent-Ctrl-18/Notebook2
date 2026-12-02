"""Replay cache hits, dirty evictions and AMAT without using the widget."""
from fractions import Fraction


def decode(address, block_size, sets):
    number, offset = divmod(address, block_size)
    tag, slot = divmod(number, sets)
    return tag, slot, offset


def cache_trace(blocks, sets, ways):
    entries = [[] for _ in range(sets)]
    trace = []
    for block in blocks:
        line = entries[block % sets]
        hit = block in line
        evicted = None
        if hit:
            line.remove(block)
        elif len(line) >= ways:
            evicted = line.pop(0)
        line.append(block)
        trace.append((hit, evicted, tuple(line)))
    return trace


def main():
    blocks = [a // 16 for a in range(0x20, 0x34, 4)]
    assert blocks == [2, 2, 2, 2, 3]
    assert [t[0] for t in cache_trace(blocks, 2, 1)] == [False, True, True, True, False]
    addresses = [0x16, 0x14, 0x36, 0x16]
    assert [decode(a, 4, 8) for a in addresses] == [(0, 5, 2), (0, 5, 0), (1, 5, 2), (0, 5, 2)]
    assert [t[0] for t in cache_trace([a // 4 for a in addresses], 8, 1)] == [False, True, False, False]
    assert cache_trace([1, 5, 1, 9, 5], 4, 2) == [
        (False, None, (1,)), (False, None, (1, 5)), (True, None, (5, 1)),
        (False, 5, (1, 9)), (False, 1, (9, 5)),
    ]
    current = None
    dirty = False
    reads = writes = 0
    for block, writing in [('A', False), ('A', True), ('B', False), ('A', False)]:
        if current != block:
            writes += int(dirty)
            reads += 1
            dirty = False
            current = block
        dirty |= writing
    assert (reads, writes) == (3, 1)
    assert (1000 + 50 * 6 + 10 * 60) / 1000 == 1.9
    assert (64 // (8 * 2), (8 - 1).bit_length(), (4 - 1).bit_length()) == (4, 3, 2)
    assert decode(0x2D, 4, 4) == (2, 3, 1) and 1 % 8 == 9 % 8
    assert 2 + Fraction(1, 10) * 40 == 6
    assert Fraction(8, 100) * Fraction(25, 100) == Fraction(2, 100)
    assert cache_trace([1, 2, 1, 3], 1, 2)[-1][1] == 2


if __name__ == "__main__":
    main()
