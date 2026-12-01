"""Simulate serialized I/O stages and finite-buffer pipelines."""

from fractions import Fraction


def timeline(stages):
    wall = 0
    cpu_busy = 0
    intervals = []
    for duration, cpu_needed in stages:
        intervals.append((wall, wall + duration))
        wall += duration
        if cpu_needed:
            cpu_busy += duration
    return cpu_busy, wall, intervals


def pipeline(block_count, fill_time, work_time, buffers):
    fill_done = 0
    cpu_done = 0
    free_at = [0] * buffers
    schedule = []
    for block in range(block_count):
        slot = block % buffers
        fill_start = max(fill_done, free_at[slot])
        fill_done = fill_start + fill_time
        cpu_start = max(fill_done, cpu_done)
        cpu_done = cpu_start + work_time
        free_at[slot] = cpu_done
        schedule.append(((fill_start, fill_done), (cpu_start, cpu_done)))
    return schedule


# Worked example 12.1, elapsed and CPU-busy time with intervals.
assert timeline([(240, True), (64, True)]) == (304, 304, [(0, 240), (240, 304)])
assert timeline([(240, False), (3, True), (64, True)]) == (
    67, 307, [(0, 240), (240, 243), (243, 307)]
)
assert timeline([(5, True), (240, False), (3, True)]) == (
    8, 248, [(0, 5), (5, 245), (245, 248)]
)

# Worked example 12.2, each buffer fill and consume step.
assert pipeline(3, 4, 6, 1) == [((0, 4), (4, 10)), ((10, 14), (14, 20)), ((20, 24), (24, 30))]
assert pipeline(3, 4, 6, 2) == [((0, 4), (4, 10)), ((4, 8), (10, 16)), ((10, 14), (16, 22))]
assert pipeline(4, 4, 6, 2)[-1][1][1] - pipeline(3, 4, 6, 2)[-1][1][1] == 6

# Quantitative self-tests 4, 5 and 6.
assert timeline([(7, True), (300, False), (4, True)])[:2] == (11, 311)
assert pipeline(5, 3, 2, 1)[-1][1][1] == 25
double = pipeline(5, 3, 2, 2)
assert [fill[1] for fill, _ in double] == [3, 6, 9, 12, 15]
assert double[-1][1][1] == 17
assert Fraction(96, 1024) / Fraction(12, 1000) == Fraction("7.8125")

print("ch12 | I/O timing and finite-buffer pipelines")
