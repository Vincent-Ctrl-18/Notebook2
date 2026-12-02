"""Recompute the worked values in the two chapter 5 textbook notes."""
from fractions import Fraction

from ch05_cache import cache_trace, decode


def check_cache_access():
    transfers_per_second = 3_200_000_000
    bytes_per_transfer = 64 // 8
    assert Fraction(transfers_per_second * bytes_per_transfer, 10**9) == Fraction(256, 10)
    assert Fraction(64, transfers_per_second * bytes_per_transfer) * 10**9 == Fraction(5, 2)

    addresses = [0x00, 0x20, 0x00, 0x40, 0x20]
    blocks = [address // 16 for address in addresses]
    assert decode(0x20, 16, 2) == (1, 0, 0)
    assert cache_trace(blocks, sets=2, ways=2) == [
        (False, None, (0,)),
        (False, None, (0, 2)),
        (True, None, (2, 0)),
        (False, 2, (0, 4)),
        (False, 0, (4, 2)),
    ]
    assert [hit for hit, _, _ in cache_trace(blocks, sets=4, ways=1)] == [
        False, False, True, False, True,
    ]

    queries = [1000, 100, 10]
    incremental_times = [1, 5, 40]
    total_time = sum(count * time for count, time in zip(queries, incremental_times))
    assert total_time == 1900
    assert Fraction(total_time, queries[0]) == Fraction(19, 10)
    assert Fraction(queries[2], queries[1]) == Fraction(1, 10)
    assert Fraction(queries[2], queries[0]) == Fraction(1, 100)

    instruction_misses = 1000 * Fraction(1, 100)
    data_misses = 400 * Fraction(5, 100)
    l2_cycles = (instruction_misses + data_misses) * 8
    memory_cycles = 6 * 70
    total_cycles = 1000 + l2_cycles + memory_cycles
    assert (l2_cycles, memory_cycles, total_cycles) == (240, 420, 1660)
    assert Fraction(total_cycles, 1000) == Fraction(83, 50)

    arrivals = [8 + 2 * index for index in range(4)]
    ordered = dict(zip([0, 1, 2, 3], arrivals))
    critical_first = dict(zip([2, 3, 0, 1], arrivals))
    assert (max(ordered.values()), ordered[2], critical_first[2]) == (14, 12, 8)
    assert max(critical_first.values()) == 14
    first_return, second_ready = 18, 4
    assert (max(second_ready, first_return) + 18, second_ready + 18) == (36, 22)

    tag, group, offset = decode(0xD4, 16, 4)
    old_tag = 1
    assert (tag, group, offset) == (3, 1, 4)
    assert ((old_tag * 4 + group) * 16, 0xD4 - offset) == (0x50, 0xD0)


def matrix_product(left, right):
    return [
        [sum(a * b for a, b in zip(row, column)) for column in zip(*right)]
        for row in left
    ]


def check_matrix_block():
    left = [[1, 2, 0, 1], [3, 4, 2, 0]]
    right = [[2, 0], [1, 3], [5, 1], [2, 4]]
    first_block = matrix_product([row[:2] for row in left], right[:2])
    second_block = matrix_product([row[2:] for row in left], right[2:])
    assert first_block == [[4, 6], [10, 12]]
    assert second_block == [[2, 4], [10, 2]]
    combined = [
        [a + b for a, b in zip(first_row, second_row)]
        for first_row, second_row in zip(first_block, second_block)
    ]
    assert combined == matrix_product(left, right) == [[6, 10], [20, 14]]
    assert 3 * 8 * 32**2 == 24 * 1024
    assert 3 * 8 * 48**2 == 54 * 1024


def check_reliability_and_translation():
    old = Fraction(1000, 1010)
    new = Fraction(1000, 1001)
    assert round(old * 100, 2) == Fraction(9901, 100)
    assert round(new * 100, 2) == Fraction(999, 10)
    assert 365 * 24 * 60 * Fraction(1, 10_000) == Fraction(5256, 100)
    first_enough = next(bits for bits in range(1, 8) if 2**bits >= 64 + bits + 1)
    assert first_enough == 7

    page_bytes = 4096
    guest_page, offset = divmod(0x402A, page_bytes)
    guest_pages = {0x4: 0x27}
    host_pages = {0x27: 0x10B}
    guest_physical = guest_pages[guest_page] * page_bytes + offset
    host_physical = host_pages[guest_physical // page_bytes] * page_bytes + offset
    assert (guest_page, offset, guest_physical, host_physical) == (4, 0x02A, 0x2702A, 0x10B02A)

    page_number, offset = divmod(0x00C05018, page_bytes)
    upper, lower = divmod(page_number, 1024)
    root, next_table, physical_page = 0x10000, 0x29000, 0x32
    assert (upper, lower, offset) == (3, 5, 0x018)
    assert (root + 4 * upper, next_table + 4 * lower) == (0x1000C, 0x29014)
    assert physical_page * page_bytes + offset == 0x32018

    for ways, expected in [(8, (64, 12)), (4, (128, 13))]:
        sets = 32 * 1024 // (64 * ways)
        end_of_index = (sets * 64).bit_length() - 1
        assert (sets, end_of_index) == expected

    pages = [["A", 1, 0], ["B", 1, 1], ["C", 0, 1]]
    hand, cleared = 0, []
    while pages[hand][1]:
        cleared.append(pages[hand][0])
        pages[hand][1] = 0
        hand = (hand + 1) % len(pages)
    assert cleared == ["A", "B"] and pages[hand] == ["C", 0, 1]


def check_raid():
    data = [0x3C, 0xA5, 0x17]
    parity = data[0] ^ data[1] ^ data[2]
    assert parity == 0x8E
    assert parity ^ data[0] ^ data[2] == 0xA5
    new_data = 0xA1
    updated = parity ^ data[1] ^ new_data
    assert updated == data[0] ^ new_data ^ data[2] == 0x8A


if __name__ == "__main__":
    check_cache_access()
    check_matrix_block()
    check_reliability_and_translation()
    check_raid()
    print("Chapter 5 textbook calculations passed.")
