"""Replay the single-core time slices in chapter 1."""
from collections import Counter, deque


def trace(tasks, quantum, slices):
    queue = deque(tasks)
    for i in range(slices):
        current = queue.popleft()
        queue.append(current)
        yield i * quantum, (i + 1) * quantum, current, tuple(queue)


def main():
    rows = list(trace("ABC", 2, 5))
    assert rows[:4] == [
        (0, 2, "A", ("B", "C", "A")),
        (2, 4, "B", ("C", "A", "B")),
        (4, 6, "C", ("A", "B", "C")),
        (6, 8, "A", ("B", "C", "A")),
    ]
    duration = Counter()
    for start, end, task, _ in rows:
        duration[task] += end - start
    assert duration["B"] == 4


if __name__ == "__main__":
    main()


def verify_i_o_overlap():
    before, device, after = 2, 5, 1
    finish_a = before + device + after

    def compare(burst_b):
        finish_b = before + burst_b
        idle_with_overlap = max(0, before + device - finish_b)
        total_with_overlap = max(finish_b, before + device) + after
        return finish_b, idle_with_overlap, total_with_overlap

    assert compare(4) == (6, 1, 8)
    assert finish_a + 4 == 12
    assert before + after + 4 == 7
    assert compare(2) == (4, 3, 8)


if __name__ == "__main__":
    verify_i_o_overlap()
