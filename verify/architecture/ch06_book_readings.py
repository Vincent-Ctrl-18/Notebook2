"""Recompute the worked numbers in the textbook readings for chapters 1, 4 and 6."""

from fractions import Fraction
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


if __name__ == "__main__":
    machine_cost()
    gates_and_state()
    gpu_dataflow()
    scaling()
    print("Textbook readings: machine cost, digital logic, GPU and cluster examples passed.")
