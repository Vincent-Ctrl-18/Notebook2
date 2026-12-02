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


def check_coherence():
    memory = 3
    copies = {"A": ("I", None), "B": ("I", None)}
    trace = []
    for cpu, write in [("A", None), ("B", None), ("A", 9), ("B", None),
                       ("B", 12), ("A", None)]:
        peer = "B" if cpu == "A" else "A"
        state, value = copies[cpu]
        peer_state, peer_value = copies[peer]
        if write is not None:
            copies[cpu] = ("M", write)
            copies[peer] = ("I", None)
            observed = None
        elif state == "I":
            if peer_state == "M":
                memory = peer_value
                copies[peer] = ("S", peer_value)
            observed = memory
            copies[cpu] = ("S", observed)
        else:
            observed = value
        trace.append((copies["A"][0], copies["B"][0], observed, memory))
    assert trace == [
        ("S", "I", 3, 3), ("S", "S", 3, 3), ("M", "I", None, 3),
        ("S", "S", 9, 9), ("I", "M", None, 9), ("S", "S", 12, 12),
    ]


def check_cache_details():
    capacity, line_size, ways, address_width = 32 * 1024, 64, 4, 32
    lines = capacity // line_size
    sets = lines // ways
    offset_bits = (line_size - 1).bit_length()
    index_bits = (sets - 1).bit_length()
    tag_bits = address_width - offset_bits - index_bits
    tag_bytes = (tag_bits + 2) * lines // 8
    tree_bytes = (ways - 1) * sets // 8
    assert (lines, sets, offset_bits, index_bits, tag_bits) == (512, 128, 6, 7, 19)
    assert (tag_bytes, tree_bytes, capacity + tag_bytes + tree_bytes) == (1344, 48, 34160)

    tag, index, offset = decode(0x1B4, 16, 4)
    assert (tag, index, offset) == (6, 3, 4)
    assert (2 * 4 + index) * 16 == 0xB0
    assert 0x1B4 - offset == 0x1B0 and 2 + 30 + 70 == 102

    blocks = [0, 2, 0, 1, 3, 2]
    direct = cache_trace(blocks, 2, 1)
    shadow = cache_trace(blocks, 1, 2)
    seen = set()
    types = []
    for block, actual, comparison in zip(blocks, direct, shadow):
        if actual[0]:
            types.append("hit")
        elif block not in seen:
            types.append("cold")
        else:
            types.append("conflict" if comparison[0] else "capacity")
        seen.add(block)
    assert types == ["cold", "cold", "conflict", "cold", "cold", "capacity"]

    row = [i for i in range(4) for j in range(4)]
    column = [i for j in range(4) for i in range(4)]
    tiled = [i for base_i in (0, 2) for base_j in (0, 2)
             for j in range(base_j, base_j + 2) for i in range(base_i, base_i + 2)]
    assert [sum(not h for h, _, _ in cache_trace(order, 1, 2))
            for order in (row, column, tiled)] == [4, 16, 4]

    sets = (64 * 1024) // (64 * 4)
    i = (sets - 1).bit_length()
    assert (i, 40 - i - 6) == (8, 26)
    assert len({address // 64 for address in range(0x3E, 0x3E + 8)}) == 2


def check_page_and_memory():
    virtual = 0x806050AC
    indices = [(virtual >> bit) & 0x1FF for bit in (30, 21, 12)]
    offset = virtual & 0xFFF
    assert (indices, offset) == ([2, 3, 5], 0x0AC)
    assert [table * 4096 + index * 8 for table, index in
            zip([0x20, 0x31, 0x4B], indices)] == [0x20010, 0x31018, 0x4B028]
    assert 0x12345 * 4096 + offset == 0x123450AC
    assert 0x70000 + 511 * 8 == 0x70FF8

    def encode(data):
        bits = [0] * 9
        masks = (1, 2, 4)
        for position, value in zip((3, 5, 6, 7), data):
            bits[position] = value
        for mask in masks:
            bits[mask] = sum(bits[pos] for pos in range(1, 8) if pos & mask) % 2
        bits[8] = sum(bits[1:8]) % 2
        return bits

    def receive(code, flipped):
        bits = code.copy()
        for pos in flipped:
            bits[pos] ^= 1
        syndrome = 0
        for i in range(1, 8):
            if bits[i]:
                syndrome ^= i
        return syndrome, sum(bits[1:]) % 2

    code = encode((1, 0, 1, 1))
    assert ''.join(map(str, code[1:])) == "01100110"
    assert receive(code, [6]) == (6, 1)
    assert receive(code, [3, 5]) == (6, 0)
    assert receive(code, [8]) == (0, 1)

    open_row = None
    costs = []
    for requested_row in (4, 4, 5, 4):
        delay = 12
        if requested_row != open_row:
            delay += 18
            if open_row is not None:
                delay += 12
        open_row = requested_row
        costs.append(delay)
    assert costs == [30, 12, 42, 42] and sum(costs) == 126

    i_penalty = Fraction(2, 100) * 20
    d_penalty = Fraction(35, 100) * Fraction(4, 100) * 30
    seconds = (Fraction(12, 10) + i_penalty + d_penalty) * 10**8 / (2 * 10**9)
    assert (i_penalty, d_penalty, seconds) == (Fraction(2, 5), Fraction(21, 50), Fraction(101, 1000))
    assert 1 + Fraction(1, 4) * Fraction(8, 100) * 15 == Fraction(13, 10)


def check_sum_program():
    values = [7, -3, 12, 4]
    total = 0
    sums = []
    for value in values:
        total += value
        sums.append(total)
    assert sums == [7, 4, 16, 20]
    addresses = [0x1000 + 8 * i for i in range(len(values))]
    misses = [sum(not hit for hit, _, _ in cache_trace([a // size for a in addresses], 1, 2))
              for size in (16, 8)]
    assert misses == [2, 4]
    ideal = 5 * len(values) + 4
    load_uses = len(values)
    mispredictions = len(values) - 1
    cycles = [ideal + load_uses + 2 * mispredictions + 6 * misses_at_size for misses_at_size in misses]
    assert cycles == [46, 58] and cycles[0] * 2 == 92


def main():
    check_sum_program()
    check_coherence()
    check_cache_details()
    check_page_and_memory()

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
