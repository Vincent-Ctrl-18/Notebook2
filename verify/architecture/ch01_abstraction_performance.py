"""Verify the timing, cache, and energy examples and quantitative self-tests."""
from fractions import Fraction as F
from heapq import heappop, heappush
from math import ceil, isclose, sqrt
from statistics import geometric_mean, mean


def cohort_finish(count, work_time, workers):
    """Return completion times for a batch arriving together."""
    return [((job // workers) + 1) * work_time for job in range(count)]


def cold_block_fetches(indices, elements_per_block):
    return len({index // elements_per_block for index in indices})


def cpu_time(instructions, cpi, cycles_per_second):
    return F(instructions * cpi, cycles_per_second)


def instruction_mix(counts, cycle_costs):
    return sum(n * cost for n, cost in zip(counts, cycle_costs))


def pipeline_schedule(count, durations, capacities):
    arrivals = [0] * count
    spans = [[] for _ in arrivals]
    for duration, capacity in zip(durations, capacities):
        available_at = [0] * capacity
        for job, arrival in enumerate(arrivals):
            start = max(arrival, heappop(available_at))
            finish = start + duration
            heappush(available_at, finish)
            spans[job].append((start, finish))
            arrivals[job] = finish
    return spans


def verify_extended_examples():
    # 1.7: distinguish instructions actually executed from array elements read.
    array = dict(zip(range(0x1000, 0x1018, 8), (7, -3, 12)))
    pointer, remaining, total = 0x1000, len(array), 0
    executed, reads, branch_targets, partial_sums = [], [], [], []
    while remaining:
        executed.extend(range(0x200, 0x214, 4))
        reads.append(pointer)
        total += array[pointer]
        partial_sums.append(total)
        pointer += 8
        remaining -= 1
        branch_targets.append(0x200 if remaining else 0x214)
    assert len(executed) == 15 and len(set(executed)) == 5
    assert reads == [0x1000, 0x1008, 0x1010] and pointer == 0x1018
    assert partial_sums == [7, 4, 16] and branch_targets == [0x200, 0x200, 0x214]

    # 1.8: compare each machine's own instruction count, CPI, and clock.
    a_cycles, b_cycles = 120_000_000 * F("1.8"), 100_000_000 * F("1.9")
    assert (a_cycles, b_cycles) == (216_000_000, 190_000_000)
    a_seconds, b_seconds = a_cycles / 2_400_000_000, b_cycles / 2_000_000_000
    assert (a_seconds, b_seconds, b_seconds / a_seconds) == (F("0.09"), F("0.095"), F(19, 18))
    assert b_cycles / a_seconds / 10**9 == F(19, 9)

    # 1.9: first derive a concrete miss count across the full run.
    instructions, base_cpi, frequency = 100_000_000, F("1.2"), 2 * 10**9
    accesses = instructions * F("0.30")
    misses = [accesses * rate for rate in (F("0.02"), F("0.01"), F(0))]
    assert misses == [600_000, 300_000, 0]
    cycles = [instructions * base_cpi + count * 50 for count in misses]
    assert [c / instructions for c in cycles] == [F("1.5"), F("1.35"), F("1.2")]
    old_ms, new_ms, ideal_ms = [c * 1000 / frequency for c in cycles]
    assert (old_ms, new_ms, ideal_ms) == (75, F("67.5"), 60)
    assert (old_ms / new_ms, old_ms / ideal_ms) == (F(10, 9), F(5, 4))

    # 1.10: aggregate unitless ratios separately from elapsed seconds.
    reference, machine_a, machine_b = (60, 60), (30, 60), (40, 40)
    ratios = [[F(ref, t) for ref, t in zip(reference, candidate)] for candidate in (machine_a, machine_b)]
    assert ratios == [[2, 1], [F(3, 2), F(3, 2)]]
    assert isclose(geometric_mean(ratios[0]), sqrt(2))
    assert isclose(geometric_mean(ratios[1]), 1.5)
    assert [mean([p, p, p, q]) for p, q in (machine_a, machine_b)] == [37.5, 40]
    assert ceil(F(95, 100) * 20) == 19

    # 1.11: the earliest free unit in each stage determines its starting time.
    durations = (2, 6, 3)
    serial, parallel = (pipeline_schedule(3, durations, (1, workers, 1)) for workers in (1, 2))
    assert serial == [[(0, 2), (2, 8), (8, 11)], [(2, 4), (8, 14), (14, 17)], [(4, 6), (14, 20), (20, 23)]]
    assert parallel == [[(0, 2), (2, 8), (8, 11)], [(2, 4), (4, 10), (11, 14)], [(4, 6), (8, 14), (14, 17)]]
    rates = [min(F(1, 2), F(workers, 6), F(1, 3)) for workers in (1, 2, 3)]
    assert rates == [F(1, 6), F(1, 3), F(1, 3)]

    # 1.12–1.13: expected die costs and integral of constant power over a job.
    good_dies = [available * yield_rate for available, yield_rate in ((400, F("0.9")), (240, F("0.7")))]
    assert good_dies == [360, 168]
    costs = [6000 / good_count for good_count in good_dies]
    assert costs == [F(50, 3), F(250, 7)] and costs[1] / costs[0] == F(15, 7)
    assert good_dies[1] / good_dies[0] == F(7, 15)
    energy = [(ms * dynamic, ms * leakage) for ms, dynamic, leakage in ((25, 10, 8), (40, 6, 8))]
    assert energy == [(250, 200), (240, 320)]
    assert [sum(parts) for parts in energy] == [450, 560] and sum(energy[1]) - sum(energy[0]) == 110

    # Q11–Q15.
    accesses = 20_000_000 // 4
    added_cycles = accesses * 4 // 100 * 40
    assert added_cycles == 8_000_000
    assert F(20_000_000 + added_cycles, 20_000_000) == F(7, 5)
    assert F(20_000_000 + added_cycles, 2_000_000_000) == F(14, 1000)
    assert geometric_mean((F(40, 10), F(80, 80))) == 2
    assert F(4800, 300 * F(80, 100)) == 20
    assert sum([4] * 10) + 2 == 42
    assert F(9) * F(40, 1000) == F(360, 1000)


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
    verify_extended_examples()
    print("architecture ch01: performance, latency, cache, power verified")


if __name__ == "__main__":
    main()
