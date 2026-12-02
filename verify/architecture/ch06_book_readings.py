"""Recompute the worked numbers in the textbook readings for chapters 1, 4 and 6."""

from fractions import Fraction
from itertools import combinations
import math


def machine_cost():
    pitch = 1920 * 4
    assert pitch == 7680
    assert pitch + 2 * 4 == 7688
    results = []
    for area in (1, 2):
        count = math.pi * 15**2 / area
        yield_fraction = (1 + 0.1 * area) ** -2
        good = count * yield_fraction
        results.append(
            (round(count), round(yield_fraction * 100, 1), round(good), round(6000 / good, 1))
        )
    assert results == [(707, 82.6, 584, 10.3), (353, 69.4, 245, 24.4)]
    assert Fraction(12_000_000, 8_000_000) == Fraction(3, 2)
    assert Fraction(12_000_000, 2_000_000_000) == Fraction(6, 1000)
    assert Fraction(70, 100) == Fraction(7, 10)
    assert Fraction(120, 250) == Fraction(12, 25)
    assert math.isclose(math.sqrt(Fraction(80, 40)), 1.4142135624, rel_tol=1e-9)


def gates_and_state():
    for a in (0, 1):
        for b in (0, 1):
            for select in (0, 1):
                gate_out = (a & (1 - select)) | (b & select)
                assert gate_out == (a, b)[select]
                assert ((a ^ b ^ select), ((a & b) | ((a ^ b) & select))) == (
                    (a + b + select) % 2,
                    (a + b + select) // 2,
                )
    for a in range(16):
        for b in range(16):
            assert (a + (b ^ 15) + 1) & 15 == (a - b) % 16


def gpu_dataflow():
    n = 70
    block_size = 32
    blocks = (n + block_size - 1) // block_size
    assert blocks == 3
    assert [sum(block * block_size + lane < n for lane in range(block_size)) for block in range(blocks)] == [32, 32, 6]
    assert 1 * block_size + 3 == 35
    assert [65_536 // (128 * used) for used in (64, 96)] == [8, 5]
    accesses = ((0, 4, 8, 12), (4, 8, 12, 16), (0, 16, 32, 48))
    assert [16 * len({addr // 16 for addr in row}) for row in accesses] == [16, 32, 64]
    assert [[row * width % 4 for row in range(4)] for width in (4, 5)] == [[0, 0, 0, 0], [0, 1, 2, 3]]

    values = [3, 1, 4, 1, 5, 9, 2, 6]
    levels = []
    while len(values) > 1:
        half = len(values) // 2
        values = [a + b for a, b in zip(values[:half], values[half:])]
        levels.append(values)
    assert levels == [[8, 10, 6, 7], [14, 17], [31]]
    starts, cols, values = [0, 2, 3], [0, 3, 1], [2, 5, 7]
    x = [1, 2, 3, 4]
    assert [sum(values[i] * x[cols[i]] for i in range(a, b)) for a, b in zip(starts, starts[1:])] == [22, 14]


def scaling():
    cost_microseconds = lambda size: 3 + Fraction(size, 2000)
    assert cost_microseconds(8000) == 7
    assert 8 * cost_microseconds(1000) == 28
    assert max((20, 20, 20, 55)) == 55
    cut = {0, 1}
    ring = [(n, (n + 1) % 4) for n in range(4)]
    full = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    cross = lambda edges: sum((a in cut) != (b in cut) for a, b in edges)
    assert (cross(ring), cross(full)) == (2, 4)
    assert round(float(Fraction(100, 30)), 2) == 3.33
    assert round(100 * Fraction(100, 4 * 30)) == 83
    assert round(100 * Fraction(100, 112)) == 89


def check_machine_cost_exercises():
    # Examples 1.1 and 1.2: pixel address and variable-frequency timing.
    width, pixel_bytes, pitch = 640, 4, 2688
    row_offset, column_offset = 3 * pitch, 82 * pixel_bytes
    assert (row_offset, column_offset, pitch - width * pixel_bytes) == (8064, 328, 128)
    assert row_offset + column_offset == 8392
    assert 0x8000 + row_offset + column_offset == 0xA0C8

    cycles = (3_000_000, 6_000_000)
    frequencies = (1_500_000_000, 3_000_000_000)
    times_in_ms = [Fraction(cycle * 1000, hz) for cycle, hz in zip(cycles, frequencies)]
    assert times_in_ms == [2, 2] and sum(times_in_ms) == 4
    assert Fraction(sum(cycles), 6_000_000) == Fraction(3, 2)

    # Q2–Q4: wafer cost, energy per request, and benchmark geometric mean.
    wafer_diameter, die_area = 20, 1
    bare_dies = math.pi * (wafer_diameter / 2)**2 / die_area
    yield_fraction = (1 + Fraction(1, 4) * die_area) ** -2
    good = bare_dies * yield_fraction
    assert yield_fraction == Fraction(64, 100)
    assert round(good) == 201 and round(4000 / good, 2) == 19.89
    energies = [Fraction(watts, throughput) for watts, throughput in ((80, 160), (135, 450))]
    assert energies == [Fraction(1, 2), Fraction(3, 10)]
    ratios = [Fraction(reference, tested) for reference, tested in ((100, 40), (80, 50))]
    assert ratios == [Fraction(5, 2), Fraction(8, 5)]
    assert math.sqrt(math.prod(ratios)) == 2


def check_logic_exercises():
    # Example 4.1: ripple carries for unsigned subtraction.
    a, b, width = 0b1001, 0b0011, 4
    inverted_b = b ^ ((1 << width) - 1)
    assert inverted_b == 0b1100
    carry, trace, result = 1, [], 0
    for index in range(width):
        a_bit, b_bit = (a >> index) & 1, (inverted_b >> index) & 1
        carry_out, sum_bit = divmod(a_bit + b_bit + carry, 2)
        trace.append((a_bit, b_bit, carry, sum_bit, carry_out))
        result |= sum_bit << index
        carry = carry_out
    assert trace == [(1, 0, 1, 0, 1), (0, 0, 1, 1, 0), (0, 1, 0, 1, 0), (1, 1, 0, 0, 1)]
    assert result == a - b == 0b0110

    # Example 4.2: clocked register with an enable input.
    q, sampled = 0, []
    for enabled, data in [(0, 1), (1, 1), (0, 0), (1, 0)]:
        q = data if enabled else q
        sampled.append(q)
    assert sampled == [0, 1, 1, 0]

    # Q1–Q4: the selector, lookahead, decoded write enable and wait states.
    a, b, mask = 0b1010, 0b0101, 0b1111
    select_masks = (0, mask)
    assert [((a & (mask ^ select)) | (b & select)) for select in select_masks] == [a, b]

    a, b = 0b11, 0b01
    g, p = a & b, a ^ b
    g0, g1, p0, p1 = g & 1, g >> 1, p & 1, p >> 1
    assert (g0, g1, p0, p1) == (1, 0, 0, 1)
    carry_in = 0
    c1 = g0 | (p0 & carry_in)
    c2 = g1 | (p1 & g0) | (p1 & p0 & carry_in)
    result = (c2 << 2) | ((p1 ^ c1) << 1) | (p0 ^ carry_in)
    assert (c1, c2, result) == (1, 1, 0b100)

    address, write_enabled = 0b110, False
    decoded = [line for line in range(8) if line == address]
    assert decoded == [6]
    assert [line for line in decoded if write_enabled] == []

    load_states = ["F", "D", "E"]
    for ready in (False, False, True):
        load_states.append("M")
        if ready:
            load_states.append("W")
            break
    assert load_states == ["F", "D", "E", "M", "M", "M", "W"]


def check_gpu_exercises():
    # Examples 6.1 and 6.2: launch geometry and reduction levels.
    count, block_size = 100, 32
    blocks = math.ceil(count / block_size)
    active = [sum(block * block_size + lane < count for lane in range(block_size))
              for block in range(blocks)]
    assert blocks == 4 and active == [32, 32, 32, 4]
    assert 2 * block_size + 7 == 71

    values = [2, 7, 1, 9, 3, 5, 4, 8]
    levels = []
    while len(values) > 1:
        half = len(values) // 2
        values = [a + b for a, b in zip(values[:half], values[half:])]
        levels.append(values)
    assert levels == [[5, 12, 5, 17], [10, 29], [39]]

    # Q1–Q4: aligned transactions, registers, banks, and sparse multiplication.
    requests = ((12, 16, 20, 24), (16, 20, 24, 28))
    segment_counts = [len({byte // 16 for address in row for byte in range(address, address + 4)})
                      for row in requests]
    assert [16 * count for count in segment_counts] == [32, 16]
    assert divmod(65_536, 256 * 80) == (3, 4096)

    indices = [[row * width + 1 for row in range(4)] for width in (8, 9)]
    assert indices == [[1, 9, 17, 25], [1, 10, 19, 28]]
    assert [[index % 8 for index in row] for row in indices] == [[1, 1, 1, 1], [1, 2, 3, 4]]

    starts, columns, values, vector = [0, 1, 3], [2, 0, 2], [2, 5, -1], [4, 1, 3]
    result = [sum(values[i] * vector[columns[i]] for i in range(a, b))
              for a, b in zip(starts, starts[1:])]
    assert result == [6, 17]


def check_cluster_exercises():
    # Examples 6.1 and 6.2: communication and scaling.
    latency_us, bytes_per_us = 6, 1000
    elapsed = [packets * (latency_us + Fraction(size, bytes_per_us))
               for packets, size in ((1, 3000), (4, 750))]
    assert elapsed == [9, 27] and elapsed[1] - elapsed[0] == 18
    strong_speedup = Fraction(120, 40)
    assert strong_speedup == 3 and strong_speedup / 4 == Fraction(75, 100)
    assert Fraction(120, 150) == Fraction(80, 100)

    # Q1–Q3 and Q5: tail time, bisection, cache lines, and Roofline.
    assert max(18, 25, 42, 27) + 5 == 47

    links = [(node, (node + 1) % 6) for node in range(6)]
    cuts = [sum((a in side) != (b in side) for a, b in links)
            for side in combinations(range(6), 3)]
    assert min(cuts) == 2
    assert 2 * min(cuts) == 4

    cache_lines = [address - address % 64 for address in (0x1000, 0x1008, 0x1040)]
    assert cache_lines == [0x1000, 0x1000, 0x1040]

    intensity = Fraction(2_000_000_000, 500_000_000)
    assert intensity == 4 and min(200, 30 * intensity) == 120


if __name__ == "__main__":
    machine_cost()
    gates_and_state()
    gpu_dataflow()
    scaling()
    check_machine_cost_exercises()
    check_logic_exercises()
    check_gpu_exercises()
    check_cluster_exercises()
    print("Textbook readings: machine cost, digital logic, GPU and cluster examples passed.")
