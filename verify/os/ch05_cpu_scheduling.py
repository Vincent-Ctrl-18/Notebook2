"""Recompute the single-CPU scheduling tables and numeric self-checks."""
from collections import deque
from fractions import Fraction
from operator import itemgetter


def schedule(jobs, policy):
    """Return the scheduled process for each tick, retaining SRTF ties."""
    left = {name: burst for name, (_, burst) in jobs.items()}
    current = None
    trace = []
    for time in range(sum(left.values())):
        ready = [name for name, (arrival, _) in jobs.items()
                 if arrival <= time and left[name]]
        if policy == "srtf":
            current = min(ready, key=lambda name: (left[name], name != current, jobs[name][0]))
        elif not current or not left[current]:
            priority = 1 if policy == "sjf" else 0
            current = min(ready, key=lambda name: jobs[name][priority])
        trace.append(current)
        left[current] -= 1
    return trace


def round_robin(jobs, quantum):
    remaining = {name: burst for name, (_, burst) in jobs.items()}
    waiting = deque()
    trace = []
    slices = []
    previous = None
    for time in range(sum(remaining.values())):
        waiting.extend(name for name, (arrival, _) in jobs.items() if arrival == time)
        if time == 0 or used == quantum or remaining[previous] == 0:
            if previous and remaining[previous]:
                waiting.append(previous)
            previous = waiting.popleft()
            used = 0
            slices.append((time, previous))
        used += 1
        remaining[previous] -= 1
        trace.append(previous)
    return trace, slices


def metrics(jobs, trace):
    result = []
    for name, (arrival, burst) in jobs.items():
        slots = [time for time, current in enumerate(trace) if current == name]
        completed = slots[-1] + 1
        turnaround = completed - arrival
        result.append((completed, turnaround, turnaround - burst, slots[0] - arrival))
    return result


def mlfq(jobs):
    limits = 1, 2, float("inf")
    left = {name: burst for name, (_, burst) in jobs.items()}
    level = dict.fromkeys(jobs, 0)
    used = dict.fromkeys(jobs, 0)
    trace = []
    for time in range(sum(left.values())):
        ready = [name for name, (arrival, _) in jobs.items()
                 if arrival <= time and left[name]]
        current = min(ready, key=level.__getitem__)
        trace.append((current, level[current]))
        left[current] -= 1
        used[current] += 1
        if left[current] and used[current] == limits[level[current]]:
            level[current] += 1
            used[current] = 0
    return trace


JOBS = {"A": (0, 5), "B": (1, 2), "C": (2, 1)}
for kind, timeline, waits, average in [
    ("fcfs", "AAAAABBC", [0, 4, 5], Fraction(3)),
    ("sjf", "AAAAACBB", [0, 5, 3], Fraction(8, 3)),
    ("srtf", "ABBCAAAA", [3, 0, 1], Fraction(4, 3)),
]:
    trace = schedule(JOBS, kind)
    assert "".join(trace) == timeline
    found_waits = list(map(itemgetter(2), metrics(JOBS, trace)))
    assert found_waits == waits
    assert Fraction(sum(found_waits), len(found_waits)) == average

rr_trace, starts = round_robin(JOBS, 2)
assert starts == [(0, "A"), (2, "B"), (4, "C"), (5, "A"), (7, "A")]
assert metrics(JOBS, rr_trace) == [(8, 8, 3, 0), (4, 3, 1, 1), (5, 3, 2, 2)]
assert mlfq({"A": (0, 4), "B": (2, 1)}) == [
    ("A", 0), ("A", 1), ("B", 0), ("A", 1), ("A", 2),
]
assert schedule(JOBS, "srtf")[2:4] == ["B", "C"]
small_jobs = {"A": (0, 2), "B": (1, 1)}
small_trace, _ = round_robin(small_jobs, 1)
assert small_trace == ["A", "B", "A"]
assert list(map(itemgetter(2), metrics(small_jobs, small_trace))) == [1, 0]
assert Fraction(4, 6) == Fraction(2, 3)
assert Fraction(2, 6) == Fraction(1, 3)
arrival, first_run, complete, cpu, io = 2, 4, 9, 3, 2
assert complete - arrival - cpu - io == first_run - arrival == 2
assert (first_run-arrival) + (8-6) == 4
ratios = [1 + Fraction(wait, burst) for wait, burst in [(4, 4), (2, 1)]]
assert ratios == [2, 3]
print("ch05 CPU 调度复算通过")
