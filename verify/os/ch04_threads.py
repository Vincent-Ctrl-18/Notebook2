"""Verify equal-length timelines and joining workers before reading results."""
from heapq import heapify, heapreplace
from threading import Thread


def finish_time(tasks, kernel_threads, cores, duration):
    availability = [0] * min(kernel_threads, cores)
    heapify(availability)
    for _ in range(tasks):
        heapreplace(availability, availability[0] + duration)
    return max(availability)


def main():
    assert finish_time(4, 1, 2, 3) == 12
    assert finish_time(4, 4, 2, 3) == 6
    assert finish_time(4, 1, 8, 1) == 4
    assert finish_time(6, 6, 3, 4) == 8

    results = [None, None]

    def calculate(index, left, right):
        results[index] = left + right

    workers = [Thread(target=calculate, args=task) for task in [(0, 2, 3), (1, 8, 1)]]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()
    assert results == [5, 9]
    assert sum(results) == 14


if __name__ == "__main__":
    main()
