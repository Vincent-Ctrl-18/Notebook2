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

# Added ring-buffer positions, coalescing and weighted wait models.
def ring_trace(actions, capacity):
    head = tail = 0
    slots = [None] * capacity
    log = []
    for action in actions:
        if action is None:
            assert head != tail
            value = slots[head]
            head = (head + 1) % capacity
        elif (tail + 1) % capacity == head:
            value = None
        else:
            slots[tail] = action
            tail = (tail + 1) % capacity
            value = action
        log.append((head, tail, value))
    return log


assert ring_trace(["A", "B", "C", "D", None, "D", None, None, None], 4) == [
    (0, 1, "A"), (0, 2, "B"), (0, 3, "C"), (0, 3, None),
    (1, 3, "A"), (1, 0, "D"), (2, 0, "B"), (3, 0, "C"), (0, 0, "D"),
]
arrivals = list(range(0, 40, 5))
notifications = arrivals[3::4]
assert notifications == [15, 35] and [notifications[0] - arrival for arrival in arrivals[:4]] == [15, 10, 5, 0]
assert [8 * 2 + count * 3 for count in (len(arrivals), len(notifications))] == [40, 22]
assert timeline([(20, True), (180, False), (60, False), (10, True)])[:2] == (30, 270)
assert (40 * 20 + 10 * 270) // 50 == 70
assert (40 * 20 + 10 * 30) // 50 == 22 and 10 * 180 // 50 == 36
assert (1 - 3) % 8 == 6 and (8 - 1) - (1 - 3) % 8 == 1
assert (1200 - 1200 // 6) * 4 == 4000

print("ch12 | I/O timing and finite-buffer pipelines")
