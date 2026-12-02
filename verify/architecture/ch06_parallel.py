"""Recompute parallel work, speedup, bandwidth, and transfer timing."""
from fractions import Fraction
from math import ceil


def reduction_trace(values):
    levels = [values]
    while len(levels[-1]) > 1:
        nodes = levels[-1]
        levels.append([sum(nodes[i:i + 2]) for i in range(0, len(nodes), 2)])
    return levels


def main():
    values = [3, 1, 4, 1, 5, 9, 2, 6]
    trace = reduction_trace(values)
    assert trace[1:] == [[4, 5, 14, 8], [9, 22], [31]]
    assert sum(map(len, trace[1:])) == 7
    elapsed = 20 + Fraction(80, 8)
    assert elapsed == 30 and 100 / elapsed == Fraction(10, 3)
    assert (100 / elapsed) / 8 == Fraction(5, 12) and 100 / 20 == 5
    assert max([3, 3, 3, 11]) == 11
    assert ceil(10 / (128 // 32)) == 3 and Fraction(10, 12) == Fraction(5, 6)
    assert [min(120, 30 * intensity) for intensity in (2, 8)] == [60, 120] and 120 / 30 == 4
    assert (6 + 16 / 2, 4 * 6 + 16 / 2) == (14, 32)
    assert len(reduction_trace(list(range(16)))) - 1 == 4 and 16 - 1 == 15
    assert 20 + Fraction(60, 4) == 35 and 80 / 20 == 4
    assert ceil(13 / (256 // 64)) == 4 and min(200, 20 * 3) == 60
    assert 5 + 12 / 4 == 8 and max([2, 4, 4, 8]) + 3 == 11


if __name__ == "__main__":
    main()
