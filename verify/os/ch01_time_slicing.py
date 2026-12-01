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
