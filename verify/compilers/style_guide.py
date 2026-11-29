from collections import deque
from itertools import product


EMPTY_MOVES = {"S": {"A"}, "A": {"B", "C"}, "C": {"A"}}
CHARACTER_MOVES = {
    ("A", "a"): {"D"},
    ("D", "a"): {"A"},
    ("C", "a"): {"C"},
    ("C", "b"): {"C"},
    ("B", "b"): {"Z"},
}


def closure(states):
    reached = set(states)
    pending = deque(states)
    while pending:
        for state in EMPTY_MOVES.get(pending.popleft(), ()):
            if state not in reached:
                reached.add(state)
                pending.append(state)
    return frozenset(reached)


def move(states, character):
    return frozenset(
        target
        for state in states
        for target in CHARACTER_MOVES.get((state, character), ())
    )


i0 = closure("S")
i1 = closure(move(i0, "a"))
i2 = closure(move(i0, "b"))

assert closure("A") == set("ABC")  # Q1
assert closure("DZ") == set("DZ")  # Q2
assert i0 == set("SABC")  # Q3
assert move(i0, "a") == set("CD") and i1 == set("ABCD")  # Q4
assert i2 == set("ABCZ")

steps = [
    (i0, "a", "CD", i1),
    (i0, "b", "CZ", i2),
    (i1, "a", "ACD", i1),
    (i1, "b", "CZ", i2),  # Q5
    (i2, "a", "CD", i1),
    (i2, "b", "CZ", i2),
]
dfa = {}
for state, character, direct, successor in steps:
    actual = move(state, character)
    assert actual == set(direct)
    assert closure(actual) == successor
    dfa[state, character] = successor

assert {state for state in (i0, i1, i2) if "Z" in state} == {i2}  # Q7


def dfa_accepts(word):
    state = i0
    for character in word:
        state = dfa[state, character]
    return state == i2


def ndfa_accepts(word):
    visited = set()
    pending = [("S", 0)]
    while pending:
        state, index = pending.pop()
        if (state, index) in visited:
            continue
        if state == "Z" and index == len(word):
            return True
        visited.add((state, index))
        pending.extend((target, index) for target in EMPTY_MOVES.get(state, ()))
        if index < len(word):
            pending.extend(
                (target, index + 1)
                for target in CHARACTER_MOVES.get((state, word[index]), ())
            )
    return False


assert not dfa_accepts("bba") and dfa_accepts("bb")  # Q6
for length in range(6):
    for word in product("ab", repeat=length):
        assert dfa_accepts(word) == ndfa_accepts(word)

print("造表法样板验证通过（6 条转移，63 个输入串）")
