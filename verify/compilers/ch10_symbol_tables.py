"""Verify chapter 10 offsets, tree lookup, and lexical-scope traces."""


def variable_rows(level, displacement, names):
    return {
        name: (level, displacement + index)
        for index, name in enumerate(names)
    }


def lookup_tree(tree, name):
    node = "sum"
    visited = []
    while node:
        visited.append(node)
        if node == name:
            return visited
        # The larger labels sit on the left in the course figure.
        node = tree[node][0 if name > node else 1]
    raise KeyError(name)


class ScopeStack:
    def __init__(self):
        self.names = []
        self.scopes = []  # (scope, zero-based start of the subtable)

    def enter(self, scope, names):
        self.scopes.append((scope, len(self.names)))
        self.names.extend(names)

    def declare(self, name):
        self.names.append(name)

    def leave(self):
        _, start = self.scopes.pop()
        del self.names[start:]

    def lookup(self, name, *, with_row=False):
        end = len(self.names)
        for level, (scope, start) in reversed(list(enumerate(self.scopes))):
            for index in range(end - 1, start - 1, -1):
                if self.names[index].casefold() == name.casefold():
                    return (scope, level, index + 1) if with_row else (scope, level)
            end = start

    def snapshot(self):
        return tuple(start + 1 for _, start in self.scopes), len(self.names)


def check_offsets_and_structure():
    assert 2.5 + 1 == 3.5 and 35 + 1 == 36
    assert [base + 16 for base in (1200, 1400)] == [1216, 1416]
    assert [base + 3 for base in (100, 200)] == [103, 203]
    # Length-prefixed representation of i, max and weight in the note.
    buf, starts = [], []
    for word in ("i", "max", "weight"):
        starts.append(len(buf))
        buf.extend([str(len(word)), *word])
    assert starts == [0, 2, 6] and "".join(buf) == "1i3max6weight"
    assert ["".join(buf[k+1:k+1+int(buf[k])]) for k in starts] == ["i", "max", "weight"]
    # Example 10.1: level relative to LEV, displacement relative to each DX.
    assert variable_rows(0, 0, "CDE") == {"C": (0, 0), "D": (0, 1), "E": (0, 2)}
    assert variable_rows(1, 0, "G") == {"G": (1, 0)}
    # Q3.
    assert variable_rows(1, 3, "CDE") == {"C": (1, 3), "D": (1, 4), "E": (1, 5)}
    assert variable_rows(2, 3, "G") == {"G": (2, 3)}
    # p.10–12 and Q5.
    assert sorted("sum x y temp z a b".split()) == "a b sum temp x y z".split()
    tree = {
        "sum": ("x", "a"), "x": ("y", "temp"), "y": ("z", None),
        "a": ("b", None), "temp": (None, None), "z": (None, None),
        "b": (None, None),
    }
    assert lookup_tree(tree, "temp") == ["sum", "x", "temp"]
    assert lookup_tree(tree, "b") == ["sum", "a", "b"]
    names = "sum x y temp z a b".split()
    ordered = sorted(names)
    for query, counts, expected in [("temp", (4, 1, 3), ["temp"]), ("sum", (1, 3, 1), ["temp", "b", "sum"])]:
        lo, hi, checked = 0, len(ordered) - 1, []
        while lo <= hi:
            mid = (lo + hi) // 2
            checked.append(ordered[mid])
            if ordered[mid] == query:
                break
            if ordered[mid] < query:
                lo = mid + 1
            else:
                hi = mid - 1
        assert checked == expected
        assert (names.index(query) + 1, len(checked), len(lookup_tree(tree, query))) == counts
    shifted = sorted(names + ["c"])
    assert sum(ordered.index(x) != shifted.index(x) for x in names) == 5
    assert ordered[3] == "temp" and shifted[3] == "sum"
    buckets = [[] for _ in range(4)]
    for word in names:
        buckets[len(word) % 4].append(word)
    assert buckets == [["temp"], list("xyzab"), [], ["sum"]]
    assert buckets[1].index("z") == 2 and "c" not in buckets[1]

    descriptors = {17: ([(1, 2), (-1, 2)], 4, 600)}
    def name2(indices):
        dims, width, base = descriptors[17]
        if len(indices) != len(dims):
            return "arity"
        offset = 0
        for index, (low, high) in zip(indices, dims):
            if not low <= index <= high:
                return "range"
            offset = offset * (high - low + 1) + index - low
        return base + width * offset
    assert [name2(ix) for ix in [(2,), (2, 3), (2, 1)]] == ["arity", "range", 624]


def check_scope_traces():
    for name in ("x", "y"):
        scopes = ScopeStack()
        scopes.enter("outer", ["x"])
        scopes.enter("inner", [])
        assert name not in scopes.names[scopes.scopes[-1][1]:]
        scopes.declare(name)
        assert name in scopes.names[scopes.scopes[-1][1]:]
        assert scopes.lookup("x") == (("inner", 1) if name == "x" else ("outer", 0))
        scopes.leave()
        assert scopes.lookup("x") == ("outer", 0)
    pair = ScopeStack()
    pair.enter("main", "abxp")
    pair.enter("p", "uv")
    assert "x" not in pair.names[pair.scopes[-1][1]:]
    pair.declare("x")
    pair.declare("y")
    assert pair.snapshot() == ((1, 5), 8)
    assert pair.lookup("x", with_row=True) == ("p", 1, 7)
    assert pair.lookup("a", with_row=True) == ("main", 0, 1)
    pair.leave()
    assert pair.snapshot() == ((1,), 4)
    assert pair.lookup("x", with_row=True) == ("main", 0, 3)
    # Example 10.3 and Q8.
    scopes = ScopeStack()
    scopes.enter("main", ("a", "b", "c", "d", "e", "p"))
    assert scopes.snapshot() == ((1,), 6)
    scopes.enter("p", ("x", "f", "q"))
    assert scopes.snapshot() == ((1, 7), 9)
    scopes.enter("q", ("y", "g", "n"))
    assert scopes.snapshot() == ((1, 7, 10), 12)
    assert [scopes.lookup(name, with_row=True) for name in ("e", "P", "f")] == [
        ("main", 0, 5), ("main", 0, 6), ("p", 1, 8),
    ]
    scopes.leave()
    assert scopes.snapshot() == ((1, 7), 9)
    assert scopes.names[7] == "f"
    assert scopes.lookup("q", with_row=True) == ("p", 1, 9)
    assert scopes.lookup("e", with_row=True) == ("main", 0, 5)
    assert scopes.lookup("y") is None
    scopes.leave()
    assert scopes.snapshot() == ((1,), 6)
    scopes.declare("t")
    scopes.enter("t", ("j",))
    assert scopes.snapshot() == ((1, 8), 8)
    assert scopes.lookup("j", with_row=True) == ("t", 1, 8)
    assert [scopes.lookup(name) for name in ("p", "e", "q", "f")] == [
        ("main", 0), ("main", 0), None, None,
    ]
    scopes.leave()
    assert scopes.snapshot() == ((1,), 7)
    assert all(scopes.lookup(name) == ("main", 0) for name in ("c", "t", "p", "d"))

    # Q7: find and then unshadow the innermost visible declaration.
    scopes = ScopeStack()
    scopes.enter("main", ("x",))
    scopes.enter("p", ("x",))
    scopes.enter("q", ())
    assert scopes.lookup("x") == ("p", 1)
    scopes.leave()
    assert scopes.lookup("x") == ("p", 1)
    scopes.leave()
    assert scopes.lookup("x") == ("main", 0)


if __name__ == "__main__":
    check_offsets_and_structure()
    check_scope_traces()
    print("CMP-10 ch10: symbol rows, tree lookup, and lexical-scope traces passed")
