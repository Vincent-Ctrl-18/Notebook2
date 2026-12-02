"""Recompute the slide's banker tables and the actual-request reductions."""
from itertools import permutations


def fits(need, work):
    return all(x <= y for x, y in zip(need, work, strict=True))


def plus(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def minus(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def trace(order, available, allocation, requests):
    work = available
    changes = []
    for row in order:
        if not fits(requests[row], work):
            return None
        work = plus(work, allocation[row])
        changes.append(work)
    return changes


def deadlocked(available, allocation, requests):
    remaining = {i for i, allocated in enumerate(allocation) if any(allocated)}
    work = available
    while remaining:
        releasable = {i for i in remaining if fits(requests[i], work)}
        if not releasable:
            break
        for i in releasable:
            work = plus(work, allocation[i])
        remaining -= releasable
    return remaining


def test_request(row, request, available, allocation, need):
    if not fits(request, need[row]):
        return "exceeds need", available, allocation, need
    if not fits(request, available):
        return "must wait", available, allocation, need

    tentative_available = minus(available, request)
    tentative_allocation = list(allocation)
    tentative_need = list(need)
    tentative_allocation[row] = plus(allocation[row], request)
    tentative_need[row] = minus(need[row], request)
    if any(trace(order, tentative_available, tentative_allocation, tentative_need) is not None
           for order in permutations(range(len(need)))):
        return "granted", tentative_available, tentative_allocation, tentative_need
    return "unsafe", available, allocation, need


assert deadlocked((0, 0), [(1, 0), (0, 1)], [(0, 1), (1, 0)]) == {0, 1}
assert not deadlocked((0, 0), [(1, 0), (0, 1), (1, 0)], [(0, 1), (1, 0), (0, 0)])

available = (3, 3, 2)
allocation = [(1, 1, 0), (2, 0, 1), (3, 0, 3), (2, 1, 1), (1, 0, 2)]
maxima = [(8, 5, 3), (3, 2, 3), (9, 0, 3), (2, 2, 2), (5, 3, 3)]
need = [minus(maximum, allocated) for maximum, allocated in zip(maxima, allocation, strict=True)]
assert need == [(7, 4, 3), (1, 2, 2), (6, 0, 0), (0, 1, 1), (4, 3, 1)]

sequence = [1, 3, 4, 2, 0]
outcomes = [(5, 3, 3), (7, 4, 4), (8, 4, 6), (11, 4, 9), (12, 5, 9)]
assert trace(sequence, available, allocation, need) == outcomes
assert trace([3], available, allocation, need) == [(5, 4, 3)]
assert [fits(needed, (2, 3)) for needed in [(3, 1), (2, 3)]] == [False, True]

status, current, held, outstanding = test_request(1, (1, 0, 2), available, allocation, need)
assert status == "granted"
assert current == (2, 3, 0) and outstanding[1] == (0, 2, 0)
assert trace(sequence, current, held, outstanding) == outcomes
assert test_request(4, (3, 3, 0), current, held, outstanding) == (
    "must wait", current, held, outstanding,
)
assert test_request(0, (0, 2, 0), current, held, outstanding) == (
    "unsafe", (2, 3, 0), held, outstanding,
)
tentative_available = minus(current, (0, 2, 0))
tentative_outstanding = [minus(outstanding[0], (0, 2, 0)), *outstanding[1:]]
assert tentative_available == (2, 1, 0)
assert not any(fits(row, tentative_available) for row in tentative_outstanding)
assert deadlocked((0,), [(1,), (1,)], [(1,), (1,)]) == {0, 1}
print("ch08 死锁复算通过")


def verify_unsafe_vs_waiting_and_recovery():
    held = [(1,), (1,)]
    max_needed = [(2,), (2,)]
    assert all(trace(order, (1,), held, max_needed) is None for order in permutations(range(2)))
    assert trace([0, 1], (1,), held, [(0,), (0,)]) == [(2,), (3,)]
    assert deadlocked((1,), held, [(0,), (0,)]) == set()
    assert trace([0, 1], (2,), held, max_needed) == [(3,), (4,)]

    held = [(1, 0), (0, 1), (0, 0)]
    waiting = [(0, 1), (1, 0), (1, 0)]
    assert deadlocked((0, 0), held, waiting) == {0, 1}
    assert deadlocked(plus((0, 0), held[2]), held[:2], waiting[:2]) == {0, 1}
    assert trace([0, 2], plus((0, 0), held[1]), held, waiting) == [(1, 1), (1, 1)]

    costs = [5, 4]
    def scores(penalty):
        return [cost + prior * penalty for cost, prior in zip(costs, [0, 2], strict=True)]

    assert scores(0) == [5, 4]
    assert scores(2) == [5, 8]
    assert scores(0.5) == [5, 5]


if __name__ == "__main__":
    verify_unsafe_vs_waiting_and_recovery()
