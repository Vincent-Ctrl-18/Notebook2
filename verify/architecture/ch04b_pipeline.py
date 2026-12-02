"""Check path timing, a true load-use bubble, and branch penalties."""
from fractions import Fraction


def stage_times(input_instructions):
    """Schedule EX after ID, with value availability at the start of EX."""
    ready = {}
    next_fetch = 1
    traces = []
    for reads, writes, is_load in input_instructions:
        decode = next_fetch + 1
        execution = max(decode + 1, *(ready.get(src, 0) for src in reads), 0)
        next_fetch += 1 + execution - (decode + 1)
        if writes:
            ready[writes] = execution + (2 if is_load else 1)
        traces.append((decode - 1, decode, execution, execution + 1, execution + 2))
    return traces


def main():
    delays = (190, 120, 190, 230, 100)
    assert sum(delays) == 830 and (max(delays) + 20) * 5 == 1250
    assert 10 * sum(delays) == 8300 and (10 + len(delays) - 1) * (max(delays) + 20) == 3500
    assert abs(8300 / 3500 - 2.37) < 0.002
    occurs = stage_times([([6], 5, True), ([5, 8], 7, False), ([7, 10], 9, False)])
    assert [t[2] for t in occurs] == [3, 5, 6] and occurs[-1][-1] == 8
    writes = [(5, 5 + 8), (5, 12 - 2)]
    assert dict(writes)[5] & 6 == 2
    assert 10000 * (1 + Fraction(20, 100) * Fraction(10, 100) * 2 + Fraction(5, 100)) == 10900
    assert 6 + 12 - 1 == 17 and 280 + 30 == 310
    assert 1 + Fraction(25, 100) * Fraction(8, 100) * 3 == Fraction(106, 100)
    assert 20 + 5 - 1 + 3 == 27


if __name__ == "__main__":
    main()
