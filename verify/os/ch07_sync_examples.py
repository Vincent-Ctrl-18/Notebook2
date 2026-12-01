"""Recompute bounded-buffer, readers-writers and ordering examples."""
from dataclasses import dataclass
from itertools import permutations


@dataclass
class Buffer:
    empty: int
    full: int = 0
    owner: str = ""
    items: int = 0

    def event(self, name, operation):
        if operation == "reserve":
            attr = "empty" if name == "P" else "full"
            assert getattr(self, attr) > 0
            setattr(self, attr, getattr(self, attr) - 1)
        elif operation == "enter":
            assert not self.owner
            self.owner = name
        elif operation == "edit":
            assert self.owner == name
            self.items += 1 if name == "P" else -1
        elif operation == "exit":
            assert self.owner == name
            self.owner = ""
        elif operation == "publish":
            if name == "P":
                self.full += 1
            else:
                self.empty += 1
        return self.empty, self.full, self.owner, self.items


queue = Buffer(1)
steps = "reserve", "enter", "edit", "exit", "publish"
assert [queue.event(name, op) for name in "PC" for op in steps] == [
    (0, 0, "", 0), (0, 0, "P", 0), (0, 0, "P", 1), (0, 0, "", 1), (0, 1, "", 1),
    (0, 0, "", 1), (0, 0, "C", 1), (0, 0, "C", 0), (0, 0, "", 0), (1, 0, "", 0),
]
queue = Buffer(2)
for _ in range(2):
    result = queue.event("P", "reserve")
assert result == (0, 0, "", 0)


@dataclass
class ReadersAndWriter:
    count: int = 0
    access_owner: str = ""
    writer_waits: bool = False

    def join_reader(self):
        if self.count == 0:
            assert not self.access_owner
            self.access_owner = "readers"
        self.count += 1

    def leave_reader(self):
        assert self.access_owner == "readers"
        self.count -= 1
        if self.count == 0:
            self.access_owner = "writer" if self.writer_waits else ""
            self.writer_waits = False

    def request_writer(self):
        if self.access_owner:
            self.writer_waits = True
        else:
            self.access_owner = "writer"


protocol = ReadersAndWriter()
expected = [
    (protocol.join_reader, (1, "readers", False)),
    (protocol.request_writer, (1, "readers", True)),
    (protocol.join_reader, (2, "readers", True)),
    (protocol.leave_reader, (1, "readers", True)),
    (protocol.leave_reader, (0, "writer", False)),
]
for operation, state in expected:
    operation()
    assert (protocol.count, protocol.access_owner, protocol.writer_waits) == state

holders = {i: i for i in range(5)}
wait_for = {i: holders[(i+1) % len(holders)] for i in holders}
assert list(wait_for.items()) == [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]
walk = [0]
for _ in range(5):
    walk.append(wait_for[walk[-1]])
assert walk[0] == walk[-1] and len(set(walk)) == 5
assert sorted((4, (4+1) % len(holders))) == [0, 4]

orders = {''.join(order) for order in permutations("ABC")
          if max(order.index("A"), order.index("B")) < order.index("C")}
assert orders == {"ABC", "BAC"}
print("ch07 同步实例复算通过")
