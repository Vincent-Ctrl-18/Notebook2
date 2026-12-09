"""Validate the compiler mock exam's scoring, transformations and traces."""

from itertools import product
from pathlib import Path
import re

from ch03_finite_automata import determinize, dfa_trace, refine_dfa
from ch05_top_down import first_and_follow, predictive_trace, rules, select_and_table
from ch06_bottom_up_parsing import boundary_symbols, operator_precedence
from ch07_lr_parsing import Grammar, collection, conflicts, make_table, parse
from ch09_runtime_storage import array_details
from ch10_symbol_tables import ScopeStack


def check_scoring():
    root = Path(__file__).resolve().parents[2]
    path = root / "docs/compilers/mock-exam.md"
    if not path.exists():
        path = root / "work/drafts/compilers/mock-exam.md"
    text = path.read_text(encoding="utf-8")
    questions = list(re.finditer(r"^### (\d+)\..*?（(\d+) 分）$", text, re.M))
    assert [int(q[1]) for q in questions] == list(range(1, 18))
    totals = [int(q[2]) for q in questions]
    sections = (sum(totals[:8]), sum(totals[8:12]), sum(totals[12:]))
    section_headings = re.findall(r"^## [一二三]、.*?（(\d+) 分）$", text, re.M)
    section_table = re.findall(r"^\| [^|\n]+ \| (\d+–\d+) \| (\d+) \|$", text, re.M)
    assert tuple(map(int, section_headings)) == sections == (16, 20, 64)
    assert section_table == [("1–8", "16"), ("9–12", "20"), ("13–17", "64"), ("1–17", "100")]
    assert sum(totals) == 100 and "**满分 100 分，共 17 题。**" in text
    ends = [question.start() for question in questions[1:]] + [len(text)]
    for question, end in zip(questions, ends, strict=True):
        body = text[question.end() : end]
        assert body.count('??? success "解答与评分"') == 1
        points = re.findall(r"^    - (\d+) 分 · ", body, re.M)
        assert sum(map(int, points)) == int(question[2]), question[1]


def check_short_questions():
    for text, expected in (("dog", ("ID", "dog")), ("do", ("DO", "do"))):
        matches = [(name, re.match(pattern, text)) for name, pattern in (("DO", "do"), ("ID", "[a-z]+"))]
        name, match = max(matches, key=lambda pair: len(pair[1][0]))
        assert (name, match[0]) == expected

    left = ("S", "SS", "Sa", "SSa", "Saa", "aaa")
    right = ("S", "SS", "SSS", "SSa", "Saa", "aaa")
    for derivation in (left, right):
        for current, following in zip(derivation, derivation[1:]):
            index = current.rindex("S")
            assert following in {current[:index] + rhs + current[index + 1 :] for rhs in ("SS", "a")}
    assert left[0] == right[0] == "S" and left[-1] == right[-1] == "aaa" and left != right

    arithmetic = rules(E="E + T|T", T="i")
    for left in (True, False):
        assert boundary_symbols(arithmetic, left=left, skip_head_nonterminal=True) == {
            "E": {"+", "i"}, "T": {"i"},
        }
    assert operator_precedence(arithmetic) == {("+", "i"): {"<"}, ("i", "+"): {">"}, ("+", "+"): {">"}}

    dimensions = ((-1, 1), (2, 5))
    lengths, offsets, _, _, row = array_details(dimensions, (1, 4), 256, 4)
    assert lengths == (3, 4) and sum(offsets) == 10 and row == 296
    lengths, offsets, _, _, column = array_details(dimensions[::-1], (4, 1), 256, 4)
    assert lengths == (4, 3) and sum(offsets) == 8 and column == 288

    scopes = ScopeStack()
    scopes.enter("outer", ("x",))
    scopes.enter("inner", ("x", "y"))
    assert scopes.snapshot() == ((1, 2), 3)
    assert scopes.lookup("x", with_row=True) == ("inner", 1, 2)
    scopes.leave()
    assert scopes.snapshot() == ((1,), 1)
    assert scopes.lookup("x", with_row=True) == ("outer", 0, 1)
    assert scopes.lookup("y") is None


def check_automata_and_tables():
    ndfa = {(0, ""): {1, 2}, (1, "a"): {1}, (1, "b"): {3},
            (2, "a"): {3}, (3, "a"): {1}, (3, "b"): {3}}
    start, dfa = determinize(ndfa, {0}, "ab")
    u, v, w, x = map(frozenset, ({0, 1, 2}, {1, 3}, {3}, {1}))
    assert start == u
    assert dfa == {(u, "a"): v, (u, "b"): w, (v, "a"): x, (v, "b"): w,
                   (w, "a"): x, (w, "b"): w, (x, "a"): x, (x, "b"): w}
    partitions = refine_dfa(dfa, {u, v, w, x}, {v, w}, "ab")
    assert partitions == [
        {frozenset({u, x}), frozenset({v, w})},
        {frozenset({u}), frozenset({x}), frozenset({v, w})},
    ]
    minimized = {("U", "a"): "Y", ("U", "b"): "Y", ("Y", "a"): "X",
                 ("Y", "b"): "Y", ("X", "a"): "X", ("X", "b"): "Y"}
    for symbols in product("ab", repeat=5):
        word = "".join(symbols)
        assert (dfa_trace(dfa, start, word)[-1] in {v, w}) == (dfa_trace(minimized, "U", word)[-1] == "Y")
    assert dfa_trace(minimized, "U", "aab") == ["U", "Y", "X", "Y"]
    assert dfa_trace(minimized, "U", "aba") == ["U", "Y", "Y", "X"]

    ll = rules(S="a S b|B", B="c B|")
    assert first_and_follow(ll, "S") == (
        {"S": {"a", "c", "ε"}, "B": {"c", "ε"}}, {"S": {"b", "#"}, "B": {"b", "#"}},
    )
    selected, table = select_and_table(ll, "S")
    assert selected == {
        ("S", ("a", "S", "b")): {"a"}, ("S", ("B",)): {"c", "b", "#"},
        ("B", ("c", "B")): {"c"}, ("B", ()): {"b", "#"},
    }
    assert table == {("S", "a"): [("a", "S", "b")], ("S", "c"): [("B",)],
                     ("S", "b"): [("B",)], ("S", "#"): [("B",)],
                     ("B", "c"): [("c", "B")], ("B", "b"): [()], ("B", "#"): [()]}
    assert predictive_trace(ll, "S", "aacbb") == [
        ("S#", "aacbb#", "S→aSb"), ("aSb#", "aacbb#", "match a"),
        ("Sb#", "acbb#", "S→aSb"), ("aSbb#", "acbb#", "match a"),
        ("Sbb#", "cbb#", "S→B"), ("Bbb#", "cbb#", "B→cB"), ("cBbb#", "cbb#", "match c"),
        ("Bbb#", "bb#", "B→ε"), ("bb#", "bb#", "match b"), ("b#", "b#", "match b"),
        ("#", "#", "accept"),
    ]

    lr = Grammar((("Z", "S"), ("S", "Aa"), ("S", "b"), ("A", "b")), "ab#")
    states, edges = collection(lr, ("", "S", "A", "b", "Aa"))
    assert states == {
        0: {(0, 0, ""), (1, 0, ""), (2, 0, ""), (3, 0, "")},
        1: {(0, 1, "")}, 2: {(1, 1, "")}, 3: {(2, 1, ""), (3, 1, "")}, 4: {(1, 2, "")},
    }
    assert edges == {(0, "S"): 1, (0, "A"): 2, (0, "b"): 3, (2, "a"): 4}
    assert conflicts(make_table(lr, states, edges, "LR0")) == {(3, symbol): {"r2", "r3"} for symbol in "ab#"}
    assert lr.follow_sets() == {"Z": {"#"}, "S": {"#"}, "A": {"a"}}
    slr = make_table(lr, states, edges, "SLR")
    assert slr == {(0, "b"): {"S3"}, (0, "S"): {1}, (0, "A"): {2}, (1, "#"): {"acc"},
                   (2, "a"): {"S4"}, (3, "a"): {"r3"}, (3, "#"): {"r2"}, (4, "#"): {"r1"}}
    assert parse(lr, slr, "ba") == [
        ((0,), "#", "ba#", "S3"), ((0, 3), "#b", "a#", "r3"), ((0, 2), "#A", "a#", "S4"),
        ((0, 2, 4), "#Aa", "#", "r1"), ((0, 1), "#S", "#", "acc"),
    ]
    lr1_states, lr1_edges = collection(lr, ("", "S", "A", "b", "Aa"), lookahead="#")
    assert lr1_states[0] == {(0, 0, "#"), (1, 0, "#"), (2, 0, "#"), (3, 0, "a")}
    b_state = lr1_edges[0, "b"]
    assert lr1_states[b_state] == {(2, 1, "#"), (3, 1, "a")}
    assert make_table(lr, lr1_states, lr1_edges, "LR1") == slr


def execute_quadruples(code, start, memory):
    memory = memory.copy()
    trace = []
    current = start
    while current in code:
        trace.append(current)
        op, arg1, arg2, result = code[current]
        if op == "j" or (op == "j<" and memory[arg1] < memory[arg2]):
            current = result
            continue
        if op == ":=":
            memory[result] = memory[arg1]
        elif op == "+":
            memory[result] = memory[arg1] + memory[arg2]
        elif op == "*":
            memory[result] = memory[arg1] * memory[arg2]
        current += 1
    return memory, trace


def check_backpatch():
    draft = [
        ("j<", "a", "b", 0), ("j", None, None, 0),
        ("j<", "c", "d", 0), ("j", None, None, 0),
        ("*", "v", "w", "T1"), ("+", "u", "T1", "T2"), (":=", "T2", None, "x"),
        ("j", None, None, 0), (":=", "m", None, "x"),
    ]
    code = dict(enumerate(draft, start=100))
    left_true, left_false = [100], [101]
    right_true, right_false = [102], [103]
    then_end = [107]
    for chain, destination in ((left_false, 102), (left_true + right_true, 104),
                               (right_false, 108), (then_end, 109)):
        for index in chain:
            assert code[index][-1] == 0
            code[index] = (*code[index][:-1], destination)
    assert {i: row[-1] for i, row in code.items() if row[0].startswith("j")} == {
        100: 104, 101: 102, 102: 104, 103: 108, 107: 109,
    }
    for left, right in product((False, True), repeat=2):
        memory = dict(a=0, b=int(left), c=0, d=int(right), u=7, v=3, w=4, m=-5)
        result, trace = execute_quadruples(code, 100, memory)
        assert result["x"] == (19 if left or right else -5)
        assert (102 in trace) is not left
        assert trace[-1] == (107 if left or right else 108)
        if not left and not right:
            assert trace == [100, 101, 102, 103, 108]


def check_backend():
    original = dict(enumerate([
        ("+", "a", "b", "T1"), ("+", "a", "b", "T2"), ("+", "T1", "T2", "x"),
        ("j<", "x", "c", 6), (":=", "c", None, "x"), (":=", "x", None, "y"),
    ], start=1))
    leaders = {1} | {target for op, _, _, target in original.values() if op.startswith("j")} | {
        index + 1 for index, (op, *_) in original.items() if op.startswith("j")
    }
    assert leaders == {1, 5, 6}
    owner = {index: max(leader for leader in leaders if leader <= index) for index in original}
    assert [owner[index] for index in original] == [1, 1, 1, 1, 5, 6]
    exits = {(owner[index], owner[index + 1]) for index in original if index + 1 in leaders}
    exits |= {(owner[index], owner[target]) for index, (op, _, _, target) in original.items() if op.startswith("j")}
    assert exits == {(1, 5), (1, 6), (5, 6)}

    assert original[1][:3] == original[2][:3]
    optimized = dict(enumerate([original[1], ("+", "T1", "T1", "x"), ("j<", "x", "c", 5),
                                original[5], original[6]], start=1))
    acc_code = (("LD", "a"), ("ADD", "b"), ("ST", "T1"), ("ADD", "T1"), ("ST", "x"))
    for a, b, c in product(range(-2, 3), repeat=3):
        memory = dict(a=a, b=b, c=c)
        result, _ = execute_quadruples(original, 1, memory)
        changed, _ = execute_quadruples(optimized, 1, memory)
        assert result["x"] == result["y"] == changed["x"] == changed["y"]
        acc = 0
        for op, arg in acc_code:
            if op == "LD":
                acc = memory[arg]
            elif op == "ADD":
                acc += memory[arg]
            else:
                memory[arg] = acc
        assert memory["x"] == 2 * (a + b)
        after_branch, _ = execute_quadruples(original, 4, memory)
        assert (after_branch["x"], after_branch["y"]) == (result["x"], result["y"])


if __name__ == "__main__":
    check_scoring()
    check_short_questions()
    check_automata_and_tables()
    check_backpatch()
    check_backend()
    print("CMP mock checks passed: 17 questions, 100 points, scored analyses and code paths")
