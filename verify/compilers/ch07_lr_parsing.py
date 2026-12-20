"""复算第 7 章的项目集、ACTION/GOTO 和逐步分析，使用课件状态编号。"""

from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Grammar:
    productions: tuple[tuple[str, str], ...]
    terminals: str

    @property
    def nonterminals(self):
        return tuple(dict.fromkeys(lhs for lhs, _ in self.productions))

    def first_sets(self):
        first = {symbol: {symbol} for symbol in self.terminals}
        first.update({symbol: set() for symbol in self.nonterminals})
        while True:
            previous = {symbol: values.copy() for symbol, values in first.items()}
            for lhs, rhs in self.productions:
                first[lhs].update(first_of(rhs, first))
            if first == previous:
                return first

    def follow_sets(self):
        first = self.first_sets()
        follow = {symbol: set() for symbol in self.nonterminals}
        follow[self.productions[0][0]].add("#")
        while True:
            previous = {symbol: values.copy() for symbol, values in follow.items()}
            for lhs, rhs in self.productions:
                for i, symbol in enumerate(rhs):
                    if symbol in follow:
                        suffix_first = first_of(rhs[i + 1 :], first)
                        follow[symbol].update(suffix_first - {""})
                        if "" in suffix_first:
                            follow[symbol].update(follow[lhs])
            if follow == previous:
                return follow


def first_of(symbols, first):
    result = set()
    for symbol in symbols:
        result.update(first[symbol] - {""})
        if "" not in first[symbol]:
            return result
    return result | {""}


def closure(grammar, items, first=None):
    result = set(items)
    pending = list(items)
    while pending:
        number, dot, lookahead = pending.pop()
        _, rhs = grammar.productions[number]
        if dot == len(rhs) or rhs[dot] not in grammar.nonterminals:
            continue
        future = first_of(rhs[dot + 1 :] + lookahead, first) if lookahead else {""}
        for index, (lhs, _) in enumerate(grammar.productions):
            if lhs == rhs[dot]:
                for terminal in future:
                    item = (index, 0, terminal)
                    if item not in result:
                        pending.append(item)
                        result.add(item)
    return frozenset(result)


def collection(grammar, paths, lookahead=""):
    """发现全族，再按从 I0 到各状态的课件路径重新编号。"""
    first = grammar.first_sets() if lookahead else None
    start = closure(grammar, {(0, 0, lookahead)}, first)
    states = [start]
    edges = {}
    for state in states:
        kernels = defaultdict(set)
        for number, dot, terminal in state:
            _, rhs = grammar.productions[number]
            if dot < len(rhs):
                kernels[rhs[dot]].add((number, dot + 1, terminal))
        for symbol, kernel in kernels.items():
            target = closure(grammar, kernel, first)
            if target not in states:
                states.append(target)
            edges[state, symbol] = target

    labelled = {}
    for label, path in enumerate(paths):
        state = start
        for symbol in path:
            state = edges[state, symbol]
        assert state not in labelled
        labelled[state] = label
    assert len(labelled) == len(states)
    return (
        {label: state for state, label in labelled.items()},
        {(labelled[state], symbol): labelled[target] for (state, symbol), target in edges.items()},
    )


def merge_cores(states, edges, representatives):
    core_groups = defaultdict(list)
    for label, state in states.items():
        core_groups[frozenset((index, dot) for index, dot, _ in state)].append(label)
    merged = defaultdict(set)
    for labels in core_groups.values():
        representative = representatives.get(labels[0], labels[0])
        assert all(representatives.get(label, label) == representative for label in labels)
        for label in labels:
            merged[representative].update(states[label])
    redirected = {}
    for (source, symbol), target in edges.items():
        key = representatives.get(source, source), symbol
        destination = representatives.get(target, target)
        assert key not in redirected or redirected[key] == destination
        redirected[key] = destination
    return dict(merged), redirected


def make_table(grammar, states, edges, method):
    table = defaultdict(set)
    follow = grammar.follow_sets()
    for (source, symbol), destination in edges.items():
        action = f"S{destination}" if symbol in grammar.terminals else destination
        table[source, symbol].add(action)
    for state, items in states.items():
        for index, dot, lookahead in items:
            lhs, rhs = grammar.productions[index]
            if dot != len(rhs):
                continue
            if index == 0:
                table[state, "#"].add("acc")
            else:
                columns = {"LR0": grammar.terminals, "SLR": follow[lhs], "LR1": lookahead}
                for terminal in columns[method]:
                    table[state, terminal].add(f"r{index}")
    return dict(table)


def conflicts(table):
    return {cell: actions for cell, actions in table.items() if len(actions) > 1}


def parse(grammar, table, text):
    states, symbols, unread = [0], ["#"], text + "#"
    rows = []
    for _ in range(100):
        choices = table.get((states[-1], unread[0]), {"ERROR"})
        assert len(choices) == 1
        action = next(iter(choices))
        rows.append((tuple(states), "".join(symbols), unread, action))
        if action in {"acc", "ERROR"}:
            return rows
        if action.startswith("S"):
            symbols.append(unread[0])
            states.append(int(action[1:]))
            unread = unread[1:]
        else:
            lhs, rhs = grammar.productions[int(action[1:])]
            if rhs:
                assert symbols[-len(rhs) :] == list(rhs)
                del states[-len(rhs) :]
                del symbols[-len(rhs) :]
            states.append(next(iter(table[states[-1], lhs])))
            symbols.append(lhs)
    raise AssertionError("LR 分析未在预期步数内结束")


ARITHMETIC = Grammar((("Z", "E"), ("E", "E+T"), ("E", "T"), ("T", "T*F"),
                      ("T", "F"), ("F", "(E)"), ("F", "i")), "i*+()#")
ARITHMETIC_PATHS = ("", "E", "T", "F", "(", "i", "E+", "T*", "(E", "E+T", "T*F", "(E)")
SIMPLE = Grammar((("S", "E"), ("E", "aA"), ("E", "bB"), ("A", "cA"),
                  ("A", "d"), ("B", "cB"), ("B", "d")), "abcd#")
SIMPLE_PATHS = ("", "E", "a", "b", "aA", "ac", "ad", "bB", "bc", "bd", "acA", "bcB")
NFA = Grammar((("Z", "A"), ("A", "aA"), ("A", "b")), "ab#")
NFA_PATHS = ("", "A", "a", "b", "aA")
BRACKETS_A = Grammar((("Z", "S"), ("S", "S(S)"), ("S", "a")), "a()#")
BRACKETS_A_PATHS = ("", "S", "a", "S(", "S(S", "S(S)")
BRACKETS = Grammar((("Z", "S"), ("S", "S(S)"), ("S", "")), "()#")
BRACKETS_PATHS = ("", "S", "S(", "S(S", "S(S)")
BRACKETS_LR1_PATHS = ("", "S", "S(", "S(S", "S(S)", "S(S(", "S(S(S", "S(S(S)")
ASSIGNMENT = Grammar((("Z", "S"), ("S", "L=R"), ("S", "R"), ("R", "L"),
                      ("L", "*R"), ("L", "i")), "i*=#")
ASSIGNMENT_PATHS = ("", "S", "L", "R", "*", "i", "L=", "*R", "*L", "L=R")
ASSIGNMENT_LR1_PATHS = ASSIGNMENT_PATHS + ("L=L", "L=*", "L=i", "L=*R")
ASSIGNMENT_MERGE = {4: 411, 11: 411, 5: 512, 12: 512, 7: 713, 13: 713, 8: 810, 10: 810}
ELSE = Grammar((("Z", "S"), ("S", "iSeS"), ("S", "iS"), ("S", "a")), "iea#")
ELSE_PATHS = ("", "S", "i", "a", "iS", "iSe", "iSeS")
SWAP = Grammar((("Z", "S"), ("S", "aAd"), ("S", "bBd"), ("S", "aBe"),
                ("S", "bAe"), ("A", "c"), ("B", "c")), "abcde#")
SWAP_PATHS = ("", "S", "a", "b", "aA", "aB", "ac", "bA", "bB", "bc",
              "aAd", "aBe", "bAe", "bBd")
HANDLES = Grammar((("Z", "S"), ("S", "aAcBe"), ("A", "b"), ("A", "Ab"),
                   ("B", "d")), "abcde#")
HANDLES_PATHS = ("", "S", "a", "aA", "ab", "aAc", "aAb", "aAcB", "aAcd", "aAcBe")


def actions(grammar, table, word):
    return [row[-1] for row in parse(grammar, table, word)]


def verify():
    arithmetic_states, arithmetic_edges = collection(ARITHMETIC, ARITHMETIC_PATHS)
    arithmetic = make_table(ARITHMETIC, arithmetic_states, arithmetic_edges, "SLR")
    assert parse(ARITHMETIC, arithmetic, "(i)")[-5:] == [
        ((0, 4, 8), "#(E", ")#", "S11"), ((0, 4, 8, 11), "#(E)", "#", "r5"),
        ((0, 3), "#F", "#", "r4"), ((0, 2), "#T", "#", "r2"), ((0, 1), "#E", "#", "acc"),
    ]
    for extra, expected in [((("C", ""), ("D", "")), {"c", "d", "#"}),
                            ((("C", ""),), {"c", "d"}), ((("D", ""),), {"c"})]:
        extended = Grammar((("A", "xBCD"), ("B", "b"), ("C", "c"), ("D", "d")) + extra, "xbcd#")
        items = closure(extended, {(0, 1, "#")}, extended.first_sets())
        assert {look for n, dot, look in items if n == 1 and dot == 0} == expected
    for word, start, rest, after in [
        ("i*i+i", (0, 2, 7, 10), "+i#", (0, 2)),
        ("i+i*i", (0, 1, 6, 9, 7, 10), "#", (0, 1, 6, 9)),
    ]:
        trace = parse(ARITHMETIC, arithmetic, word)
        index = next(i for i, row in enumerate(trace) if row[-1] == "r3")
        assert trace[index][0] == start and trace[index][1].endswith("T*F")
        assert trace[index][2] == trace[index + 1][2] == rest
        assert trace[index + 1][0] == after
    states, edges = collection(NFA, NFA_PATHS)
    assert edges[2, "a"] == 2 and states[edges[2, "A"]] == {(1, 2, "")}
    for nullable in (True, False):
        rules = (("S", "AB"), ("A", "a"), ("B", "b"))
        gram = Grammar(rules + ((("B", ""),) if nullable else ()), "ab#")
        items = closure(gram, {(0, 0, "#")}, gram.first_sets())
        looks = {"b", "#"} if nullable else {"b"}
        assert {(n, dot + 1, look) for n, dot, look in items if n == 1} == {(1, 1, x) for x in looks}
    for store in (True, False):
        p, x, memory = 80, 3, {80: 7}
        if store:
            memory[p] = x
        else:
            x = memory[p]
        assert (memory[80], x) == ((3, 3) if store else (7, 7))
    assert conflicts(make_table(ARITHMETIC, arithmetic_states, arithmetic_edges, "LR0")) == {
        (2, "*"): {"r2", "S7"}, (9, "*"): {"r1", "S7"},
    }
    expected = (
        "S5 - - S4 - - 1 2 3", "- S6 - - - acc - - -", "- r2 S7 - r2 r2 - - -",
        "- r4 r4 - r4 r4 - - -", "S5 - - S4 - - 8 2 3", "- r6 r6 - r6 r6 - - -",
        "S5 - - S4 - - - 9 3", "S5 - - S4 - - - - 10", "- S6 - - S11 - - - -",
        "- r1 S7 - r1 r1 - - -", "- r3 r3 - r3 r3 - - -", "- r5 r5 - r5 r5 - - -",
    )
    for state, row in enumerate(expected):
        assert [str(next(iter(arithmetic.get((state, col), {"-"})))) for col in "i+*()#ETF"] == row.split()
    assert ARITHMETIC.follow_sets()["E"] == set("+)#")
    assert ARITHMETIC.follow_sets()["T"] == ARITHMETIC.follow_sets()["F"] == set("+*)#")
    assert actions(ARITHMETIC, arithmetic, "i*i+i") == [
        "S5", "r6", "r4", "S7", "S5", "r6", "r3", "r2", "S6", "S5", "r6", "r4", "r1", "acc",
    ]
    assert actions(ARITHMETIC, arithmetic, "i+") == ["S5", "r6", "r4", "r2", "S6", "ERROR"]
    assert actions(ARITHMETIC, arithmetic, "i") == ["S5", "r6", "r4", "r2", "acc"]
    for word, trace in (
        ("i+i*i", "S5 r6 r4 r2 S6 S5 r6 r4 S7 S5 r6 r3 r1 acc"),
        ("(i+i)*i", "S4 S5 r6 r4 r2 S6 S5 r6 r4 r1 S11 r5 r4 S7 S5 r6 r3 r2 acc"),
        ("i+*i", "S5 r6 r4 r2 S6 ERROR"),
        ("(i+i", "S4 S5 r6 r4 r2 S6 S5 r6 r4 r1 ERROR"),
    ):
        assert actions(ARITHMETIC, arithmetic, word) == trace.split()
    assert parse(ARITHMETIC, arithmetic, "i*i+i")[5:10] == [
        ((0, 2, 7, 5), "#T*i", "+i#", "r6"), ((0, 2, 7, 10), "#T*F", "+i#", "r3"),
        ((0, 2), "#T", "+i#", "r2"), ((0, 1), "#E", "+i#", "S6"),
        ((0, 1, 6), "#E+", "i#", "S5"),
    ]
    assert parse(ARITHMETIC, arithmetic, "i+*i")[-1] == ((0, 1, 6), "#E+", "*i#", "ERROR")
    assert {c for c in "i+*()#" if (6, c) in arithmetic} == set("i(")

    nfa_states, nfa_edges = collection(NFA, NFA_PATHS)
    nd_state = {(0, 0): 1, (0, 1): 2, (1, 0): 3, (1, 1): 4, (1, 2): 5, (2, 0): 6, (2, 1): 7}
    assert [set(nd_state[p, d] for p, d, _ in state) for state in nfa_states.values()] == [
        {1, 3, 6}, {2}, {3, 4, 6}, {7}, {5},
    ]
    assert nfa_edges == {(0, "A"): 1, (0, "a"): 2, (0, "b"): 3,
                         (2, "a"): 2, (2, "A"): 4, (2, "b"): 3}
    nfa_table = make_table(NFA, nfa_states, nfa_edges, "LR0")
    for i, expected in enumerate(["S2 S3 - 1", "- - acc -", "S2 S3 - 4", "r2 r2 r2 -", "r1 r1 r1 -"]):
        assert [str(next(iter(nfa_table.get((i, c), {"-"})))) for c in "ab#A"] == expected.split()
    assert parse(NFA, nfa_table, "aab") == [
        ((0,), "#", "aab#", "S2"), ((0, 2), "#a", "ab#", "S2"), ((0, 2, 2), "#aa", "b#", "S3"),
        ((0, 2, 2, 3), "#aab", "#", "r2"), ((0, 2, 2, 4), "#aaA", "#", "r1"),
        ((0, 2, 4), "#aA", "#", "r1"), ((0, 1), "#A", "#", "acc"),
    ]
    simple = make_table(SIMPLE, *collection(SIMPLE, SIMPLE_PATHS), "LR0")
    assert not conflicts(simple)
    assert actions(SIMPLE, simple, "ad") == ["S2", "S6", "r4", "r1", "acc"]
    assert actions(SIMPLE, simple, "bcd") == ["S3", "S8", "S9", "r6", "r5", "r2", "acc"]
    assert actions(SIMPLE, simple, "ac") == ["S2", "S5", "ERROR"]
    for word, tops, moves in [
        ("accd", [0, 2, 5, 5, 6, 10, 10, 4, 1], "S2 S5 S5 S6 r4 r3 r3 r1 acc"),
        ("bccd", [0, 3, 8, 8, 9, 11, 11, 7, 1], "S3 S8 S8 S9 r6 r5 r5 r2 acc"),
    ]:
        trace = parse(SIMPLE, simple, word)
        assert [row[0][-1] for row in trace] == tops
        assert trace[4][0] == tuple(tops[:5])
        assert [row[-1] for row in trace] == moves.split()
    handles = make_table(HANDLES, *collection(HANDLES, HANDLES_PATHS), "LR0")
    assert [stack[-1] for _, stack, _, act in parse(HANDLES, handles, "abbcde") if act.startswith("r")] == [
        "b", "b", "d", "e",
    ]
    assert [act for act in actions(HANDLES, handles, "abbcde") if act.startswith("r")] == ["r2", "r3", "r4", "r1"]
    competing = Grammar(HANDLES.productions + (("A", "d"),), HANDLES.terminals)
    assert conflicts(make_table(competing, *collection(competing, HANDLES_PATHS + ("ad",)), "LR0")) == {}
    assert ARITHMETIC.productions[4] == ("T", "F")

    bracket_a = collection(BRACKETS_A, BRACKETS_A_PATHS)
    a_lr0 = make_table(BRACKETS_A, *bracket_a, "LR0")
    a_slr = make_table(BRACKETS_A, *bracket_a, "SLR")
    assert actions(BRACKETS_A, a_lr0, "aa") == ["S2", "r2", "ERROR"]
    assert actions(BRACKETS_A, a_slr, "aa") == ["S2", "ERROR"]
    assert actions(BRACKETS_A, a_lr0, "a(a)") == ["S2", "r2", "S3", "S2", "r2", "S5", "r1", "acc"]

    bracket = collection(BRACKETS, BRACKETS_PATHS)
    bracket_lr0 = make_table(BRACKETS, *bracket, "LR0")
    assert bracket_lr0 == make_table(BRACKETS, *bracket, "SLR")
    bracket_lr1_data = collection(BRACKETS, BRACKETS_LR1_PATHS, "#")
    bracket_lr1 = make_table(BRACKETS, *bracket_lr1_data, "LR1")
    bracket_lalr = make_table(BRACKETS, *merge_cores(*bracket_lr1_data, {5: 2, 6: 3, 7: 4}), "LR1")
    assert actions(BRACKETS, bracket_lr0, "") == ["r2", "acc"]
    assert actions(BRACKETS, bracket_lr0, "()") == ["r2", "S2", "r2", "S4", "r1", "acc"]
    assert parse(BRACKETS, bracket_lr0, "()") == [
        ((0,), "#", "()#", "r2"), ((0, 1), "#S", "()#", "S2"),
        ((0, 1, 2), "#S(", ")#", "r2"), ((0, 1, 2, 3), "#S(S", ")#", "S4"),
        ((0, 1, 2, 3, 4), "#S(S)", "#", "r1"), ((0, 1), "#S", "#", "acc"),
    ]
    assert actions(BRACKETS, bracket_lr1, "())") == ["r2", "S2", "r2", "S4", "ERROR"]
    assert actions(BRACKETS, bracket_lalr, "())") == ["r2", "S2", "r2", "S4", "r1", "ERROR"]
    assert actions(BRACKETS, bracket_lr1, "(()") == ["r2", "S2", "r2", "S5", "r2", "S7", "ERROR"]
    assert actions(BRACKETS, bracket_lalr, "(()") == ["r2", "S2", "r2", "S2", "r2", "S4", "r1", "ERROR"]
    for invalid, canon_state, merged_state, left in [("())", 4, 1, ")#"), ("(()", 7, 3, "#")]:
        canon = parse(BRACKETS, bracket_lr1, invalid)
        merged = parse(BRACKETS, bracket_lalr, invalid)
        assert canon[-1][0][-1] == canon_state
        assert [step[0][-1] for step in merged[-2:]] == [4, merged_state]
        assert canon[-1][2] == merged[-2][2] == merged[-1][2] == left
    assert actions(BRACKETS, bracket_lr0, ")") == ["r2", "ERROR"]
    assert actions(BRACKETS, bracket_lalr, ")") == actions(BRACKETS, bracket_lr1, ")") == ["ERROR"]

    lr0_assignment = collection(ASSIGNMENT, ASSIGNMENT_PATHS)
    slr_assignment = make_table(ASSIGNMENT, *lr0_assignment, "SLR")
    assert ASSIGNMENT.follow_sets()["L"] == ASSIGNMENT.follow_sets()["R"] == set("=#")
    assert conflicts(slr_assignment) == {(2, "="): {"S6", "r3"}}
    wrong_branch = slr_assignment | {(2, "="): {"r3"}}
    wrong_trace = parse(ASSIGNMENT, wrong_branch, "i=i")
    assert [row[-1] for row in wrong_trace] == ["S5", "r5", "r3", "ERROR"]
    assert wrong_trace[-1] == ((0, 3), "#R", "=i#", "ERROR")

    lr1_assignment = collection(ASSIGNMENT, ASSIGNMENT_LR1_PATHS, "#")
    assignment_states, _ = lr1_assignment
    assert assignment_states[2] == {(1, 1, "#"), (3, 1, "#")}
    # The dereference point of L → *·R can keep "=" in the closure of R → ·L.
    assert {(4, 1, "="), (3, 0, "=")} <= assignment_states[4]
    assert assignment_states[8] == {(3, 1, "="), (3, 1, "#")}
    assert assignment_states[10] == {(3, 1, "#")}
    assignment = make_table(ASSIGNMENT, *lr1_assignment, "LR1")
    merged_assignment = merge_cores(*lr1_assignment, ASSIGNMENT_MERGE)
    lalr_assignment = make_table(ASSIGNMENT, *merged_assignment, "LR1")
    assert len(merged_assignment[0]) == 10
    assert not conflicts(assignment) and not conflicts(lalr_assignment)
    assert assignment[2, "="] == {"S6"} and assignment[2, "#"] == {"r3"}
    assert assignment[4, "L"] == {8} and assignment[6, "L"] == {10}
    assert assignment[8, "="] == {"r3"} and (10, "=") not in assignment
    assert actions(ASSIGNMENT, assignment, "i=i") == ["S5", "r5", "S6", "S12", "r5", "r3", "r1", "acc"]
    assert parse(ASSIGNMENT, assignment, "i=*i") == [
        ((0,), "#", "i=*i#", "S5"), ((0, 5), "#i", "=*i#", "r5"),
        ((0, 2), "#L", "=*i#", "S6"), ((0, 2, 6), "#L=", "*i#", "S11"),
        ((0, 2, 6, 11), "#L=*", "i#", "S12"), ((0, 2, 6, 11, 12), "#L=*i", "#", "r5"),
        ((0, 2, 6, 11, 10), "#L=*L", "#", "r3"), ((0, 2, 6, 11, 13), "#L=*R", "#", "r4"),
        ((0, 2, 6, 10), "#L=L", "#", "r3"), ((0, 2, 6, 9), "#L=R", "#", "r1"),
        ((0, 1), "#S", "#", "acc"),
    ]
    assert parse(ASSIGNMENT, assignment, "i=*i=")[-1] == ((0, 2, 6, 11, 12), "#L=*i", "=#", "ERROR")
    assert actions(ASSIGNMENT, assignment, "i") == ["S5", "r5", "r3", "r2", "acc"]
    assert [(r[0], r[1], r[2]) for r in parse(ASSIGNMENT, assignment, "*i=i")] == [
        ((0,), "#", "*i=i#"), ((0, 4), "#*", "i=i#"), ((0, 4, 5), "#*i", "=i#"),
        ((0, 4, 8), "#*L", "=i#"), ((0, 4, 7), "#*R", "=i#"), ((0, 2), "#L", "=i#"),
        ((0, 2, 6), "#L=", "i#"), ((0, 2, 6, 12), "#L=i", "#"),
        ((0, 2, 6, 10), "#L=L", "#"), ((0, 2, 6, 9), "#L=R", "#"), ((0, 1), "#S", "#"),
    ]
    for source in (0, 6, 411):
        assert lalr_assignment[source, "i"] == {"S512"}
        assert lalr_assignment[source, "*"] == {"S411"}
    for source, target in [(512, "r5"), (713, "r4"), (810, "r3")]:
        assert lalr_assignment[source, "="] == {target}
    assert actions(ASSIGNMENT, assignment, "*i=i") == [
        "S4", "S5", "r5", "r3", "r4", "S6", "S12", "r5", "r3", "r1", "acc",
    ]
    assert actions(ASSIGNMENT, assignment, "i=i=") == ["S5", "r5", "S6", "S12", "ERROR"]
    assert actions(ASSIGNMENT, lalr_assignment, "i=i=") == ["S512", "r5", "S6", "S512", "r5", "r3", "ERROR"]
    assert first_of("B#", {"B": {"b", ""}, "#": {"#"}}) == {"b", "#"}

    swap_lr1 = collection(SWAP, SWAP_PATHS, "#")
    swap_states, _ = swap_lr1
    assert {(5, 0, "d"), (6, 0, "e")} <= swap_states[2]
    assert {(5, 0, "e"), (6, 0, "d")} <= swap_states[3]
    assert swap_states[6] == {(5, 1, "d"), (6, 1, "e")}
    assert swap_states[9] == {(5, 1, "e"), (6, 1, "d")}
    swap_table = make_table(SWAP, *swap_lr1, "LR1")
    assert not conflicts(swap_table)
    merged_swap = merge_cores(*swap_lr1, {6: 69, 9: 69})
    merged_swap_states, merged_swap_edges = merged_swap
    assert merged_swap_states[69] == swap_states[6] | swap_states[9]
    assert not any(source == 69 for source, _ in merged_swap_edges)
    swap_lalr = make_table(SWAP, *merged_swap, "LR1")
    assert conflicts(swap_lalr) == {(69, "d"): {"r5", "r6"}, (69, "e"): {"r5", "r6"}}
    assert swap_table[6, "d"] == swap_table[9, "e"] == {"r5"}
    assert swap_table[6, "e"] == swap_table[9, "d"] == {"r6"}
    for word, reduction in [("acd", "r5"), ("bcd", "r6"), ("ace", "r6"), ("bce", "r5")]:
        moves = actions(SWAP, swap_table, word)
        assert moves[2] == reduction and moves[-1] == "acc"

    else_table = make_table(ELSE, *collection(ELSE, ELSE_PATHS), "SLR")
    assert conflicts(else_table) == {(4, "e"): {"S5", "r2"}}
    assert actions(ELSE, else_table | {(4, "e"): {"S5"}}, "iiaea") == [
        "S2", "S2", "S3", "r3", "S5", "S3", "r3", "r1", "r2", "acc",
    ]
    assert actions(ELSE, else_table | {(4, "e"): {"r2"}}, "iiaea") == [
        "S2", "S2", "S3", "r3", "r2", "r2", "ERROR",
    ]


if __name__ == "__main__":
    verify()
    print("CMP-07 checks passed: LR(0), SLR(1), LR(1), LALR(1), tables and traces")
