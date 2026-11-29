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
        self.scopes = []

    def enter(self, scope, names):
        self.scopes.append((scope, set(names)))

    def declare(self, name):
        self.scopes[-1][1].add(name)

    def leave(self):
        self.scopes.pop()

    def lookup(self, name):
        for level in reversed(range(len(self.scopes))):
            scope, names = self.scopes[level]
            if name in names:
                return scope, level
        return None

    def display(self):
        return tuple(scope for scope, _ in self.scopes)


def check_offsets_and_structure():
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


def check_scope_traces():
    # Example 10.3 and Q8.
    scopes = ScopeStack()
    scopes.enter("main", ("a", "b", "c", "d", "e", "p"))
    assert scopes.display() == ("main",)
    scopes.enter("p", ("x", "f", "q"))
    assert scopes.display() == ("main", "p")
    scopes.enter("q", ("y", "g", "n"))
    assert scopes.display() == ("main", "p", "q")
    assert [scopes.lookup(name) for name in ("e", "p", "f")] == [
        ("main", 0), ("main", 0), ("p", 1),
    ]
    scopes.leave()
    assert scopes.display() == ("main", "p")
    assert scopes.lookup("q") == ("p", 1)
    assert scopes.lookup("e") == ("main", 0)
    scopes.leave()
    scopes.declare("t")
    scopes.enter("t", ("j",))
    assert scopes.display() == ("main", "t")
    assert scopes.lookup("j") == ("t", 1)
    assert [scopes.lookup(name) for name in ("p", "e", "q", "f")] == [
        ("main", 0), ("main", 0), None, None,
    ]
    scopes.leave()
    assert scopes.display() == ("main",)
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
