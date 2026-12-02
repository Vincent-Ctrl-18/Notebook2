"""Recompute the interleaving, semaphore, Peterson and CAS examples."""
from collections import deque
from itertools import combinations


def interleaving(plus_slots):
    shared = 5
    local = [None, None]
    steps = [0, 0]
    trace = []
    for position in range(6):
        thread = 0 if position in plus_slots else 1
        step = steps[thread]
        if step == 0:
            local[thread] = shared
        elif step == 1:
            local[thread] += (1, -1)[thread]
        else:
            shared = local[thread]
        steps[thread] += 1
        trace.append((*local, shared))
    return trace


def waiting(thread, flags, turn):
    other = 1 - thread
    return flags[other] and turn == other


def semaphore_trace(initial, events):
    queue = deque()
    value = initial
    held = set()
    trace = []
    for operation, name in events:
        if operation == "P":
            value -= 1
            if value < 0:
                queue.append(name)
            else:
                held.add(name)
        else:
            held.remove(name)
            value += 1
            if value <= 0:
                held.add(queue.popleft())
        trace.append((value, tuple(queue), frozenset(held)))
    return trace


def cas(value, expected, replacement):
    if value == expected:
        return True, replacement
    return False, value


assert interleaving((0, 2, 4)) == [
    (5, None, 5), (5, 5, 5), (6, 5, 5), (6, 4, 5), (6, 4, 6), (6, 4, 4),
]
assert interleaving((0, 2, 5))[-1][-1] == 6
assert {interleaving(slots)[-1][-1] for slots in combinations(range(6), 3)} == {4, 5, 6}

assert [waiting(i, (True, True), 0) for i in range(2)] == [False, True]
assert [waiting(i, (True, True), 1) for i in range(2)] == [True, False]
assert not waiting(1, (False, True), 0)

ABC_REQUESTS = [("P", name) for name in "ABC"]
ABC_RELEASES = [("V", name) for name in "ABC"]
assert semaphore_trace(1, ABC_REQUESTS + ABC_RELEASES) == [
    (0, (), {"A"}), (-1, ("B",), {"A"}), (-2, ("B", "C"), {"A"}),
    (-1, ("C",), {"B"}), (0, (), {"C"}), (1, (), set()),
]
assert semaphore_trace(2, ABC_REQUESTS) == [
    (1, (), {"A"}), (0, (), {"A", "B"}), (-1, ("C",), {"A", "B"}),
]

ok, state = cas(4, 4, 5)
assert ok and state == 5
ok, state = cas(state, 4, 5)
assert not ok and state == 5
assert cas(state, 5, 6) == (True, 6)
print("ch06 同步工具复算通过")


def verify_cas_predicate_and_inheritance():
    for first, second in ((2, 5), (5, 2)):
        _, state = cas(12, 12, 12 + first)
        ok, untouched = cas(state, 12, 12 + second)
        assert not ok and untouched == state
        assert cas(untouched, untouched, untouched + second) == (True, 19)

    product = deque(["item"])
    consumed = product.popleft() if product else None
    b_can_proceed = bool(product)
    assert consumed == "item" and not b_can_proceed

    def lock_wait(middle, inherited):
        release = 1 + 2 + (0 if inherited else middle)
        return release, release - 1

    assert lock_wait(3, False) == (6, 5)
    assert lock_wait(3, True) == (3, 2)
    assert lock_wait(6, False)[1] == 8 and lock_wait(6, True)[1] == 2


if __name__ == "__main__":
    verify_cas_predicate_and_inheritance()
