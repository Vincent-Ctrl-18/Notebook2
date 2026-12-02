"""Recompute parallel work, speedup, bandwidth, and transfer timing."""
from fractions import Fraction
from math import ceil


def reduction_trace(values):
    levels = [values]
    while len(levels[-1]) > 1:
        nodes = levels[-1]
        levels.append([sum(nodes[i:i + 2]) for i in range(0, len(nodes), 2)])
    return levels


def workflow(batches, stage_times):
    available = [0] * len(stage_times)
    trace = []
    for _ in range(batches):
        prior = 0
        row = []
        for stage, duration in enumerate(stage_times):
            start = max(prior, available[stage])
            prior = available[stage] = start + duration
            row.append((start, prior))
        trace.append(row)
    return trace


def memory_segments(base, stride, lanes=8, width=4, segment=32):
    return {address // segment
            for lane in range(lanes)
            for address in range(base + lane * stride, base + lane * stride + width)}


def check_detailed_parallel_models():
    tasks = {
        "A": (4, ()), "B": (6, ("A",)), "C": (3, ("A",)),
        "D": (2, ("B", "C")), "E": (5, ("C",)), "F": (1, ("D", "E")),
    }
    earliest_end = {}
    for node, (duration, dependents) in tasks.items():
        earliest_end[node] = max((earliest_end[d] for d in dependents), default=0) + duration
    work = sum(duration for duration, _ in tasks.values())
    assert work == 21 and earliest_end == {"A": 4, "B": 10, "C": 7, "D": 12, "E": 12, "F": 13}
    worker_timelines = [("A", "B", "D", "F"), ("C", "E")]
    start = {node: earliest_end[node] - tasks[node][0] for node in tasks}
    for worker in worker_timelines:
        previous_end = 0
        for node in worker:
            assert start[node] >= previous_end
            previous_end = earliest_end[node]
    times = {p: 12 + Fraction(96, p) + p for p in (2, 4, 8, 16)}
    fastest = min(times, key=times.get)
    assert list(times.values()) == [62, 40, 32, 34] and fastest == 8
    assert Fraction(108, times[fastest] * fastest) == Fraction(27, 64)
    assert max(Fraction(28, 4), 9) == 9

    assert Fraction(4 * 3 + 2 * 5, (4 + 2) * 8) == Fraction(11, 24)
    assert sorted(x * 32 - 0x1000 for x in memory_segments(0x1000, 4)) == [0]
    assert sorted(x * 32 - 0x1000 for x in memory_segments(0x1000, 16)) == [0, 32, 64, 96]
    assert len(memory_segments(0x1024, 4)) == 2


def check_interconnect():
    from collections import deque

    def adjacent(node, size, wrap):
        x, y = node
        for target in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if wrap:
                yield tuple(coord % size for coord in target)
            elif all(0 <= coord < size for coord in target):
                yield target

    def distance(origin, destination, wrap):
        queue = deque([(origin, 0)])
        visited = {origin}
        while queue:
            current, steps = queue.popleft()
            if current == destination:
                return steps
            for node in adjacent(current, 4, wrap):
                if node not in visited:
                    visited.add(node)
                    queue.append((node, steps + 1))

    for wrap, delay, bandwidth in [(False, 35, 32), (True, 25, 64)]:
        hops = distance((0, 0), (3, 2), wrap)
        cut_links = sum(target[0] >= 2 for x in (0, 1) for y in range(4)
                        for target in adjacent((x, y), 4, wrap))
        assert (10 + hops * 5, cut_links * 8) == (delay, bandwidth)

    round_counts = [count // 2 for count in (8, 4, 2)]
    assert len(round_counts) * 4 == 12
    assert sum(round_counts) * 4 == 28 and len(round_counts) * 8 == 24
    direct = 7 - 1
    assert (min(direct, 8 - direct), direct) == (2, 6)


def check_device_pipeline_and_histograms():
    timing = workflow(4, (8, 12, 6))
    assert timing == [
        [(0, 8), (8, 20), (20, 26)],
        [(8, 16), (20, 32), (32, 38)],
        [(16, 24), (32, 44), (44, 50)],
        [(24, 32), (44, 56), (56, 62)],
    ]
    assert 4 * sum((8, 12, 6)) == 104
    assert workflow(3, (4, 9, 7))[-1][-1][-1] == 38

    buckets = [(43, 57), (42, 58), (45, 55), (40, 60)]
    assert tuple(map(sum, zip(*buckets))) == (170, 230)
    assert sum(map(sum, buckets)) == 400 and (len(buckets) - 1) * 2 == 6
    assert tuple(map(sum, zip((20, 80), (65, 35)))) == (85, 115)


def main():
    check_detailed_parallel_models()
    check_interconnect()
    check_device_pipeline_and_histograms()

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
