"""Recompute state updates and CPU time in the processor chapter."""
def main():
    value = 7
    rows = []
    for enabled in [True, False, True]:
        proposed = (value + 1) & 0xF
        value = proposed if enabled else value
        rows.append((proposed, value))
    assert rows == [(8, 8), (9, 8), (9, 9)]
    assert (8 + 13, 0x100 + 4) == (21, 0x104)
    memory = {0x210: 42, 0x218: 0}
    base = 0x200
    x9 = memory[base + 16]
    memory[base + 24] = x9
    assert (base + 16, base + 24, x9, memory[0x218]) == (0x210, 0x218, 42, 42)
    assert [0x120 - 12 if 9 == right else 0x120 + 4 for right in (9, 8)] == [0x114, 0x124]
    delays = (180, 110, 170, 220, 70)
    mix = ((20, 5), (60, 4), (20, 3))
    assert 100 * sum(delays) == 75000
    assert sum(count * cycles for count, cycles in mix) * 240 == 96000
    assert [11, 25][1] == 25
    assert (4 + 5, 0 & (4 + 5), 0x20 + 4) == (9, 0, 0x24)
    assert 0x240 - 8 == 0x238 and 0x80 + 20 == 0x94
    assert max((350, 500)) == 500 and 4 * 250 == 1000


if __name__ == "__main__":
    main()
