"""Verify the timing, cache, and energy examples and quantitative self-tests."""
from fractions import Fraction as F


def cohort_finish(count, work_time, workers):
    """Return completion times for a batch arriving together."""
    return [((job // workers) + 1) * work_time for job in range(count)]


def cold_block_fetches(indices, elements_per_block):
    return len({index // elements_per_block for index in indices})


def cpu_time(instructions, cpi, cycles_per_second):
    return F(instructions * cpi, cycles_per_second)


def instruction_mix(counts, cycle_costs):
    return sum(n * cost for n, cost in zip(counts, cycle_costs))


def main():
    # 1.1–1.2: cache misses and time across the same cohort.
    assert cold_block_fetches(range(3), 2) == 2
    assert [n // 2 for n in range(3)] == [0, 0, 1]
    serial = cohort_finish(2, 4, 1)
    parallel = cohort_finish(2, 4, 2)
    assert serial == [4, 8] and parallel == [4, 4]
    assert [F(sum(trace), 2) for trace in (serial, parallel)] == [F(6), F(4)]
    assert [F(2, trace[-1]) for trace in (serial, parallel)] == [F(1, 4), F(1, 2)]

    # 1.3–1.4: independent cycle accounting.
    first = cpu_time(6 * 10**8, F(3, 2), 3 * 10**9)
    second = cpu_time(6 * 10**8, F(6, 5), 2 * 10**9)
    assert (first, second, second / first) == (F(3, 10), F(9, 25), F(6, 5))
    a, b = (4, 3, 1), (2, 4, 1)
    a_cycles, b_cycles = (instruction_mix(counts, (1, 2, 4)) for counts in (a, b))
    assert a_cycles == b_cycles == 14
    assert (F(a_cycles, sum(a)), F(b_cycles, sum(b))) == (F(7, 4), F(2))
    assert cpu_time(a_cycles * 10**6, 1, 2 * 10**9) == F(7, 1000)

    # 1.5–1.6: fixed portion and constant cycle count are stated in the prompt.
    original, improvable = 100, 60
    fixed = original - improvable
    new = fixed + F(improvable, 3)
    assert (new, original / new, F(original, fixed)) == (F(60), F(5, 3), F(5, 2))
    assert F(improvable, F(original, 2) - fixed) == 6
    voltage = F(9, 10)
    frequency = F(4, 5)
    power = voltage**2 * frequency
    time = 1 / frequency
    assert (power, time, power * time) == (F(81, 125), F(5, 4), F(81, 100))

    # Q2–Q10.
    assert (int("41", 16), chr(0x41)) == (65, "A")
    finish = cohort_finish(4, 5, 2)
    assert finish[-1] == 10 and F(4, finish[-1]) == F(2, 5)
    assert F(10**9, 4 * 10**9) == F(1, 4)
    assert cpu_time(3 * 10**8, 2, 25 * 10**8) == F(6, 25)
    assert F(instruction_mix((75, 25), (1, 5)), 100) == 2
    assert (F(80 - 64, 80), F(80, 64)) == (F(1, 5), F(5, 4))
    assert 1 / (1 - F(3, 10)) == F(10, 7) < 2
    assert F(7, 10) * F(3, 2) == F(21, 20)
    assert cold_block_fetches(range(7), 4) == 2
    print("architecture ch01: performance, latency, cache, power verified")


if __name__ == "__main__":
    main()
