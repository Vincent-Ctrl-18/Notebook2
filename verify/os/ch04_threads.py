"""Verify equal-length timelines and joining workers before reading results."""
from heapq import heapify, heapreplace
from threading import Thread


def finish_time(tasks, kernel_threads, cores, duration):
    availability = [0] * min(kernel_threads, cores)
    heapify(availability)
    for _ in range(tasks):
        heapreplace(availability, availability[0] + duration)
    return max(availability)


def verify_kernel_context_switch():
    """Trace Example 4.1a with separate stacks and all 13 saved registers."""
    old_values = (0x80201020, *range(12))
    new_values = (0x802040A8, *range(100, 112))
    offsets = range(0, 8 * len(old_values), 8)
    frame_size = (8 * len(old_values) + 15) // 16 * 16
    sp = 0x9000
    tcb_sp = {"B": 0x9F90}
    stack = {tcb_sp["B"] + offset: value for offset, value in zip(offsets, new_values)}

    sp -= frame_size
    stack.update({sp + offset: value for offset, value in zip(offsets, old_values)})
    tcb_sp["A"] = sp
    assert tcb_sp["A"] == 0x8F90 and stack[sp] == old_values[0]
    assert tcb_sp["A"] % 16 == tcb_sp["B"] % 16 == 0

    sp = tcb_sp["B"]
    restored = tuple(stack[sp + offset] for offset in offsets)
    sp += frame_size
    pc = restored[0] & ~1
    assert restored == new_values
    assert (sp, pc) == (0xA000, 0x802040A8)
    assert tuple(stack[tcb_sp["A"] + offset] for offset in offsets) == old_values


def main():
    verify_kernel_context_switch()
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


def verify_thread_ownership_and_pool():
    from fractions import Fraction
    from threading import Lock, local

    tls, lock = local(), Lock()
    total, reports = [10], {}

    def add_step(key, value):
        tls.amount = getattr(tls, "amount", 0) + value
        with lock:
            total[0] += value
            reports[key] = tls.amount

    for key, value in (("A", 2), ("B", 3)):
        worker = Thread(target=add_step, args=(key, value))
        worker.start()
        worker.join()
    assert reports == {"A": 2, "B": 3} and total == [15]

    def timeline(lengths):
        workers = [(0, 1), (0, 2)]
        heapify(workers)
        rows = []
        for length in lengths:
            start, worker = workers[0]
            finish = start + length
            heapreplace(workers, (finish, worker))
            rows.append((start, finish))
        return rows

    assert timeline([5, 2, 4, 1]) == [(0, 5), (0, 2), (2, 6), (5, 6)]
    assert max(finish for _, finish in timeline([5, 2, 4])) == 6
    for cores, time in [(2, 30), (4, 21), (8, Fraction(33, 2))]:
        cost = 12 + Fraction(36, cores)
        assert cost == time
    assert 48 / 30 == 1.6 and 48 // 12 == 4


if __name__ == "__main__":
    verify_thread_ownership_and_pool()
