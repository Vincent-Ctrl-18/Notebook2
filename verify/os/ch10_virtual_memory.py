"""Trace replacement algorithms, the weighted fault cost and working sets."""

from fractions import Fraction


def trace(refs, capacity, policy):
    frames = [None] * capacity
    history = {}
    rows = []
    for step, page in enumerate(refs):
        if page in frames:
            if policy == "LRU":
                history[page] = step
            action = "hit"
        elif None in frames:
            frames[frames.index(None)] = page
            history[page] = step
            action = "fill"
        else:
            if policy == "OPT":
                future = refs[step + 1 :]
                victim = max(
                    frames,
                    key=lambda candidate: future.index(candidate) if candidate in future else len(future),
                )
            else:
                victim = min(frames, key=history.__getitem__)
            frames[frames.index(victim)] = page
            del history[victim]
            history[page] = step
            action = victim
        rows.append((tuple(frames), action))
    return rows


def make_rows(frame_codes, actions):
    return [
        (tuple(None if c == "-" else int(c) for c in frame_code), action)
        for frame_code, action in zip(frame_codes.split(), actions, strict=True)
    ]


def misses(rows):
    return [step for step, (_, action) in enumerate(rows, 1) if action != "hit"]


def clock_replace(bits, hand):
    while bits[hand]:
        bits[hand] = 0
        hand = (hand + 1) % len(bits)
    victim = hand
    bits[victim] = 1
    return victim, (victim + 1) % len(bits), bits


def fault_transfers(*, dirty_victim, readable_backing):
    transfers = []
    if dirty_victim:
        transfers.append("write")
    if readable_backing:
        transfers.append("read")
    return transfers


# Worked examples 10.1, 10.2 and the exact rows in 10.3.
assert fault_transfers(dirty_victim=True, readable_backing=True) == ["write", "read"]
fault_probability = Fraction(1, 1000)
avg_ns = (1 - fault_probability) * 100 + fault_probability * 8 * 10**6
assert avg_ns == Fraction(80999, 10)
sequence = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
fifo = trace(sequence, 3, "FIFO")
lru = trace(sequence, 3, "LRU")
opt = trace(sequence, 3, "OPT")
assert fifo == make_rows(
    "1-- 12- 123 423 413 412 512 512 512 532 534 534",
    ["fill", "fill", "fill", 1, 2, 3, 4, "hit", "hit", 1, 2, "hit"],
)
assert lru == make_rows(
    "1-- 12- 123 423 413 412 512 512 512 312 342 345",
    ["fill", "fill", "fill", 1, 2, 3, 4, "hit", "hit", 5, 1, 2],
)
assert opt == make_rows(
    "1-- 12- 123 124 124 124 125 125 125 325 425 425",
    ["fill", "fill", "fill", 3, "hit", "hit", 4, "hit", "hit", 1, 3, "hit"],
)
assert [len(misses(rows)) for rows in (fifo, lru, opt, trace(sequence, 4, "FIFO"))] == [9, 10, 7, 10]
assert len(set([1, 2, 1, 3, 1, 4][-4:])) == 3

# Quantitative self-tests 2, 4–7.
assert fault_transfers(dirty_victim=False, readable_backing=True) == ["read"]
short_sequence = [1, 2, 1, 3, 1]
assert misses(trace(short_sequence, 2, "FIFO")) == [1, 2, 4, 5]
assert misses(trace(short_sequence, 2, "LRU")) == [1, 2, 4]
assert clock_replace([1, 1, 0], 0) == (2, 0, [0, 0, 1])
assert set([2, 3, 2, 5, 3, 5][-4:]) == {2, 3, 5}
assert sum([4, 5]) - 7 == 2

# Added COW trace and policy examples.
def private_write(contents, owners, who, index, value, spare):
    old_frame = owners[who]
    shared = sum(frame == old_frame for frame in owners.values()) > 1
    if shared:
        owners[who] = spare
        contents[spare] = contents[old_frame].copy()
    contents[owners[who]][index] = value
    return int(shared)


contents = {5: [7, 9]}
owners = {"A": 5, "B": 5}
assert contents[owners["A"]][0] == 7
assert private_write(contents, owners, "B", 0, 11, 8) == 1
assert owners == {"A": 5, "B": 8} and contents == {5: [7, 9], 8: [11, 9]}
assert private_write(contents, owners, "A", 1, 20, 9) == 0
assert owners == {"A": 5, "B": 8} and contents == {5: [7, 20], 8: [11, 9]}

refs_a, refs_b = [1, 2, 1, 3, 1, 4], [5, 6, 5, 7, 6, 7]
first_window = set(refs_a[-4:])
next_window = set((refs_a + [8])[-4:])
window_b = set(refs_b[-4:])
assert (first_window, next_window, window_b) == ({1, 3, 4}, {1, 3, 4, 8}, {5, 6, 7})
assert [len(group | window_b) - 5 for group in (first_window, next_window)] == [1, 2]
assert misses(trace([0, 0, 1, 1, 2, 2, 3, 3], 2, "LRU")) == [1, 3, 5, 7]
assert misses(trace([0, 1, 2, 3] * 2, 2, "LRU")) == list(range(1, 9))
assert clock_replace([1, 1, 1], 0) == (0, 1, [1, 0, 0])
p = Fraction(1, 10000)
assert (1 - p) * 80 + p * 2 * 10**6 == Fraction(34999, 125)

print("ch10 | exact replacement traces, fault cost, Clock and working sets")
