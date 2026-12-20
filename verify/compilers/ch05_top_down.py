"""Recompute and check the derivations, grammar rewrites, and parsers in chapter 5."""

from collections import defaultdict
from itertools import product

EPSILON = "ε"
END = "#"


def rules(**productions):
    """In this notation an empty tuple represents epsilon."""
    return {
        head: [tuple(branch.split()) for branch in branches.split("|")]
        for head, branches in productions.items()
    }


EXPRESSION_LEFT = rules(E="E + T|T", T="T * F|F", F="( E )|i")
EXPRESSION = rules(E="T E′", T="F T′", F="( E )|i")
EXPRESSION["E′"] = [("+", "T", "E′"), ()]
EXPRESSION["T′"] = [("*", "F", "T′"), ()]
RECURSIVE = rules(E="e B A", A="a|b A c", B="E d|a C", C="e|d C|")
INDIRECT = rules(S="Q c|c", Q="R b|b", R="S a|a")


def first_of(sequence, first):
    result = set()
    for symbol in sequence:
        candidates = first.get(symbol, {symbol})
        result.update(candidates - {EPSILON})
        if EPSILON not in candidates:
            return result
    return result | {EPSILON}


def first_and_follow(grammar, start):
    first = {head: set() for head in grammar}
    while True:
        before = sum(map(len, first.values()))
        for head, branches in grammar.items():
            for branch in branches:
                first[head].update(first_of(branch, first))
        if sum(map(len, first.values())) == before:
            break

    follow = {head: set() for head in grammar}
    follow[start].add(END)
    while True:
        before = sum(map(len, follow.values()))
        for head, branches in grammar.items():
            for branch in branches:
                for index, symbol in enumerate(branch):
                    if symbol in grammar:
                        suffix_first = first_of(branch[index + 1:], first)
                        follow[symbol].update(suffix_first - {EPSILON})
                        if EPSILON in suffix_first:
                            follow[symbol].update(follow[head])
        if sum(map(len, follow.values())) == before:
            return first, follow


def select_and_table(grammar, start):
    first, follow = first_and_follow(grammar, start)
    select = {}
    table = defaultdict(list)
    for head, branches in grammar.items():
        for branch in branches:
            initial = first_of(branch, first)
            selected = initial - {EPSILON}
            if EPSILON in initial:
                selected |= follow[head]
            select[head, branch] = selected
            for lookahead in selected:
                table[head, lookahead].append(branch)
    return select, dict(table)


def rule_text(head, branch):
    return f"{head}→{''.join(branch) or EPSILON}"


def predictive_trace(grammar, start, word):
    _, table = select_and_table(grammar, start)
    stack, rest = [start, END], [*word, END]
    trace = []
    while stack:
        head, lookahead = stack[0], rest[0]
        snapshot = ("".join(stack), "".join(rest))
        if head == lookahead == END:
            return trace + [(*snapshot, "accept")]
        if head in grammar:
            matches = table.get((head, lookahead), [])
            if len(matches) != 1:
                reason = "conflict" if matches else "error"
                return trace + [(*snapshot, f"{reason} M[{head},{lookahead}]")]
            branch = matches[0]
            trace.append((*snapshot, rule_text(head, branch)))
            stack[0:1] = branch
        elif head == lookahead:
            trace.append((*snapshot, f"match {head}"))
            stack.pop(0)
            rest.pop(0)
        else:
            return trace + [(*snapshot, f"error expected {head}")]
    raise AssertionError("stack sentinel was lost")


def eliminate_left_recursion(grammar):
    result = {head: branches[:] for head, branches in grammar.items()}
    order = list(result)
    for index, head in enumerate(order):
        for prior in order[:index]:
            result[head] = [
                replacement
                for branch in result[head]
                for replacement in (
                    [right + branch[1:] for right in result[prior]]
                    if branch[:1] == (prior,) else [branch]
                )
            ]
        suffixes = [branch[1:] for branch in result[head] if branch[:1] == (head,)]
        bases = [branch for branch in result[head] if branch[:1] != (head,)]
        if suffixes:
            assert bases and all(suffixes)
            helper = head + "′"
            result[head] = [branch + (helper,) for branch in bases]
            result[helper] = [suffix + (helper,) for suffix in suffixes] + [()]
    return result


def finite_language(grammar, start, limit):
    """All derivable terminal strings of length at most limit, via fixed point."""
    words = {head: set() for head in grammar}
    while True:
        previous_size = sum(map(len, words.values()))
        for head, branches in grammar.items():
            for branch in branches:
                components = [words.get(symbol, {(symbol,)}) for symbol in branch]
                for parts in product(*components):
                    word = sum(parts, ())
                    if len(word) <= limit:
                        words[head].add(word)
        if sum(map(len, words.values())) == previous_size:
            return {"".join(word) for word in words[start]}


def assert_leftmost(grammar, sequence):
    forms = list(sequence)
    for form, following in zip(forms, forms[1:]):
        index = next(i for i, symbol in enumerate(form) if symbol in grammar)
        head = form[index]
        assert following in [
            (*form[:index], *branch, *form[index + 1:]) for branch in grammar[head]
        ], (form, following)


def recursive_trace(word):
    """Direct implementation of the four p.48 recursive subprograms."""
    stream = [*word, END]
    position = 0
    trace = []

    def current():
        return stream[position]

    def match(symbol):
        nonlocal position
        if current() != symbol:
            raise ValueError(position + 1, current(), f"expected {symbol}")
        trace.append((position + 1, current(), f"match {symbol}"))
        position += 1

    def procedure_e():
        trace.append((position + 1, current(), "E→eBA"))
        match("e")
        procedure_b()
        procedure_a()

    def procedure_a():
        if current() == "a":
            trace.append((position + 1, current(), "A→a"))
            match("a")
        elif current() == "b":
            trace.append((position + 1, current(), "A→bAc"))
            match("b")
            procedure_a()
            match("c")
        else:
            raise ValueError(position + 1, current(), "invalid FIRST(A)")

    def procedure_b():
        if current() == "e":
            trace.append((position + 1, current(), "B→Ed"))
            procedure_e()
            match("d")
        elif current() == "a":
            trace.append((position + 1, current(), "B→aC"))
            match("a")
            procedure_c()
        else:
            raise ValueError(position + 1, current(), "invalid FIRST(B)")

    def procedure_c():
        if current() == "e":
            trace.append((position + 1, current(), "C→e"))
            match("e")
        elif current() == "d":
            trace.append((position + 1, current(), "C→dC"))
            match("d")
            procedure_c()
        elif current() in {"a", "b"}:
            trace.append((position + 1, current(), "C→ε"))
        else:
            raise ValueError(position + 1, current(), "invalid SELECT for C")

    procedure_e()
    if current() != END:
        raise ValueError(position + 1, current(), "expected #")
    return trace + [(position + 1, END, "accept")]


def check_derivations():
    # Examples 5.1–5.3 and Q1.
    g16 = rules(S="a A b c|a B", A="b a", B="b e B|d")
    assert_leftmost(g16, map(tuple, ["S", "aAbc", "ababc"]))
    first_mismatch = next(
        index for index, pair in enumerate(zip("ababc", "abed"), 1)
        if pair[0] != pair[1]
    )
    assert first_mismatch == 3
    assert_leftmost(g16, map(tuple, ["S", "aB", "abeB", "abed"]))

    g17 = rules(S="a B c|b C d", B="e B|f", C="d C|c")
    assert_leftmost(g17, map(tuple, ["S", "aBc", "aeBc", "aefc"]))
    assert_leftmost(g17, map(tuple, ["S", "bCd", "bdCd", "bdcd"]))
    for word in ("aefc", "bdcd"):
        assert predictive_trace(g17, "S", word)[-1] == ("#", "#", "accept")

    left_recursive = rules(S="A B", A="A a|b B", B="S b|a")
    assert_leftmost(left_recursive, map(tuple, ["S", "AB", "AaB", "AaaB", "AaaaB"]))
    assert_leftmost(left_recursive, map(tuple, ["S", "AB", "AaB", "bBaB", "baaB", "baaa"]))
    assert_leftmost(EXPRESSION, (
        ("E",), ("T", "E′"), ("F", "T′", "E′"), ("i", "T′", "E′"),
        ("i", "E′"), ("i", "+", "T", "E′"), ("i", "+", "F", "T′", "E′"),
        ("i", "+", "i", "T′", "E′"), ("i", "+", "i", "*", "F", "T′", "E′"),
        ("i", "+", "i", "*", "i", "T′", "E′"), ("i", "+", "i", "*", "i", "E′"),
        tuple("i+i*i"),
    ))


def check_rewrites():
    assert predictive_trace(EXPRESSION, "E", "ii")[-1] == ("T′E′#", "i#", "error M[T′,i]")
    subtract = rules(E="E - i|i")
    expanded = eliminate_left_recursion(subtract)
    assert finite_language(subtract, "E", 5) == finite_language(expanded, "E", 5)
    partial = [9]
    for value in (3, 2):
        partial.append(partial[-1] - value)
    assert partial == [9, 6, 4] and 9 - (3 - 2) == 8
    expected_indirect = rules(S="Q c|c", Q="R b|b", R="b c a R′|c a R′|a R′")
    expected_indirect["R′"] = [("b", "c", "a", "R′"), ()]
    q3 = rules(U="U x|U y|a|b")
    expected_q3 = {"U": [("a", "U′"), ("b", "U′")], "U′": [("x", "U′"), ("y", "U′"), ()]}
    q4 = rules(S="A a|b", A="S c|d")
    expected_q4 = rules(S="A a|b", A="b c A′|d A′")
    expected_q4["A′"] = [("a", "c", "A′"), ()]
    for grammar, expected, start in (
        (EXPRESSION_LEFT, EXPRESSION, "E"),
        (INDIRECT, expected_indirect, "S"),
        (q3, expected_q3, "U"),
        (q4, expected_q4, "S"),
    ):
        rewritten = eliminate_left_recursion(grammar)
        assert rewritten == expected
        assert finite_language(grammar, start, 7) == finite_language(rewritten, start, 7)
    assert_leftmost(expected_q3, (
        ("U",), ("b", "U′"), ("b", "x", "U′"), ("b", "x", "y", "U′"), tuple("bxy"),
    ))

    # Example 5.5.
    original = rules(U="a b|a c|a")
    factored = {"U": [("a", "U′")], "U′": [("b",), ("c",), ()]}
    assert finite_language(original, "U", 2) == finite_language(factored, "U", 2) == {
        "ab", "ac", "a",
    }
    select, table = select_and_table(factored, "U")
    assert select == {
        ("U", ("a", "U′")): {"a"}, ("U′", ("b",)): {"b"},
        ("U′", ("c",)): {"c"}, ("U′", ()): {"#"},
    }
    assert all(len(branches) == 1 for branches in table.values())

    # Example 5.7.
    original = rules(S="A c|B d", A="a A c|b", B="a B d|b")
    expanded = rules(S="a A c c|b c|a B d d|b d", A="a A c|b", B="a B d|b")
    factored = rules(S="a X|b Y", X="A c c|B d d", Y="c|d", A="a A c|b", B="a B d|b")
    words = {f"{'a' * n}b{suffix * (n + 1)}" for n in range(4) for suffix in ("c", "d")}
    for grammar in (original, expanded, factored):
        assert finite_language(grammar, "S", 8) == words
    select, table = select_and_table(factored, "S")
    assert select["X", ("A", "c", "c")] == select["X", ("B", "d", "d")] == {"a", "b"}
    assert len(table["X", "a"]) == len(table["X", "b"]) == 2


def check_sets_and_tables():
    tail = rules(S="A B c", A="a|", B="b|")
    _, follow = first_and_follow(tail, "S")
    assert follow["A"] == {"b", "c"} and follow["B"] == {"c"}
    assert predictive_trace(tail, "S", "") == [("S#", "#", "error M[S,#]")]
    assert [r[:2] for r in predictive_trace(tail, "S", "c")] == [
        ("S#", "c#"), ("ABc#", "c#"), ("Bc#", "c#"), ("c#", "c#"), ("#", "#")
    ]
    optional = rules(S="A B", A="a|", B="b|")
    assert finite_language(optional, "S", 4) == {"", "a", "b", "ab"}
    first, follow = first_and_follow(optional, "S")
    assert first == {"A": {"a", EPSILON}, "B": {"b", EPSILON}, "S": {"a", "b", EPSILON}}
    assert follow == {"A": {"b", END}, "B": {END}, "S": {END}}
    select, _ = select_and_table(optional, "S")
    assert select == {
        ("S", ("A", "B")): {"a", "b", END}, ("A", ("a",)): {"a"},
        ("A", ()): {"b", END}, ("B", ("b",)): {"b"}, ("B", ()): {END},
    }
    assert predictive_trace(optional, "S", "b") == [
        ("S#", "b#", "S→AB"), ("AB#", "b#", "A→ε"), ("B#", "b#", "B→b"),
        ("b#", "b#", "match b"), ("#", "#", "accept"),
    ]
    assert predictive_trace(optional, "S", "aa")[-1] == ("B#", "a#", "error M[B,a]")
    same_head = rules(S="A B", A="a|", B="a|")
    assert first_and_follow(same_head, "S")[1]["A"] == {"a", END}
    assert predictive_trace(same_head, "S", "a")[-1] == ("AB#", "a#", "conflict M[A,a]")
    repeated = rules(S="A B A", A="a|", B="b|")
    first, follow = first_and_follow(repeated, "S")
    assert first_of(("B", "A"), first) == {"a", "b", EPSILON}
    assert follow == {"S": {"#"}, "A": {"a", "b", "#"}, "B": {"a", "#"}}
    assert {"aba", "aa", "a"} <= finite_language(repeated, "S", 3)
    # Example 5.6 and the p.34/p.38 table.
    first, follow = first_and_follow(EXPRESSION, "E")
    assert first == {
        "E": {"(", "i"}, "E′": {"+", EPSILON}, "T": {"(", "i"},
        "T′": {"*", EPSILON}, "F": {"(", "i"},
    }
    assert first_of(("F", "T′"), first) == {"(", "i"}
    assert first_of(("T′", "+", "T"), first) == {"*", "+"}
    assert follow == {
        "E": {")", "#"}, "E′": {")", "#"}, "T": {"+", ")", "#"},
        "T′": {"+", ")", "#"}, "F": {"*", "+", ")", "#"},
    }
    select, table = select_and_table(EXPRESSION, "E")
    assert select == {
        ("E", ("T", "E′")): {"(", "i"},
        ("E′", ("+", "T", "E′")): {"+"}, ("E′", ()): {")", "#"},
        ("T", ("F", "T′")): {"(", "i"},
        ("T′", ("*", "F", "T′")): {"*"}, ("T′", ()): {"+", ")", "#"},
        ("F", ("(", "E", ")")): {"("}, ("F", ("i",)): {"i"},
    }
    assert all(len(branches) == 1 for branches in table.values())
    assert sum(map(len, table.values())) == 13

    # Example 5.8 and Q9. Verify both leftmost derivations of the same input.
    dangling = rules(S="if E then S S′|a", E="b")
    dangling["S′"] = [("else", "S"), ()]
    _, follow = first_and_follow(dangling, "S")
    assert follow["S"] == follow["S′"] == {"else", "#"}
    select, table = select_and_table(dangling, "S")
    assert select["S′", ("else", "S")] == {"else"}
    assert select["S′", ()] == {"else", "#"}
    assert table["S′", "else"] == [("else", "S"), ()]
    common = [
        "S", "if E then S S′", "if b then S S′", "if b then if E then S S′ S′",
        "if b then if b then S S′ S′", "if b then if b then a S′ S′",
    ]
    word = "if b then if b then a else a"
    inner = common + ["if b then if b then a else S S′", f"{word} S′", word]
    outer = common + ["if b then if b then a S′", "if b then if b then a else S", word]
    for forms in (inner, outer):
        assert_leftmost(dangling, (tuple(form.split()) for form in forms))

    # Q5–8.
    first, _ = first_and_follow(rules(S="A B C", A="a|", B="b|", C="c"), "S")
    assert first_of(("A", "B"), first) == {"a", "b", EPSILON}
    assert first_of(("A", "B", "C"), first) == {"a", "b", "c"}
    nullable = rules(S="A B", A="a A|", B="b B|")
    _, follow = first_and_follow(nullable, "S")
    assert follow == {"S": {"#"}, "A": {"b", "#"}, "B": {"#"}}
    select, table = select_and_table(nullable, "S")
    assert select == {
        ("S", ("A", "B")): {"a", "b", "#"},
        ("A", ("a", "A")): {"a"}, ("A", ()): {"b", "#"},
        ("B", ("b", "B")): {"b"}, ("B", ()): {"#"},
    }
    assert all(len(branches) == 1 for branches in table.values())
    conflict = rules(S="A c", A="c|")
    first, follow = first_and_follow(conflict, "S")
    assert first_of(("c",), first) == {"c"}
    assert first_of((), first) == {EPSILON}
    assert follow["A"] == {"c"}
    select, table = select_and_table(conflict, "S")
    assert select["A", ("c",)] == select["A", ()] == {"c"}
    assert table["A", "c"] == [("c",), ()]

    expected = [
        ("S#", "ab#", "S→AB"), ("AB#", "ab#", "A→aA"),
        ("aAB#", "ab#", "match a"), ("AB#", "b#", "A→ε"),
        ("B#", "b#", "B→bB"), ("bB#", "b#", "match b"),
        ("B#", "#", "B→ε"), ("#", "#", "accept"),
    ]
    assert predictive_trace(nullable, "S", "ab") == expected


def check_predictive_traces():
    assert [r[2] for r in predictive_trace(EXPRESSION, "E", "i*i+i") if r[0][0:2] in ("E′", "T′")] == [
        "T′→*FT′", "T′→ε", "E′→+TE′", "T′→ε", "E′→ε"
    ]
    paren = predictive_trace(EXPRESSION, "E", "(i)")
    assert paren[4] == ("E)T′E′#", "i)#", "E→TE′")
    assert paren[-6:] == [
        ("T′E′)T′E′#", ")#", "T′→ε"), ("E′)T′E′#", ")#", "E′→ε"),
        (")T′E′#", ")#", "match )"), ("T′E′#", "#", "T′→ε"),
        ("E′#", "#", "E′→ε"), ("#", "#", "accept")
    ]
    assert predictive_trace(EXPRESSION, "E", "(i")[-1] == (")T′E′#", "#", "error expected )")
    # Example 5.9 and Q10. Every tuple is (stack, remaining input, action).
    def opening(word):
        return [
            ("E#", word, "E→TE′"), ("TE′#", word, "T→FT′"),
            ("FT′E′#", word, "F→i"), ("iT′E′#", word, "match i"),
        ]

    assert predictive_trace(EXPRESSION, "E", "i*i") == opening("i*i#") + [
        ("T′E′#", "*i#", "T′→*FT′"), ("*FT′E′#", "*i#", "match *"),
        ("FT′E′#", "i#", "F→i"), ("iT′E′#", "i#", "match i"),
        ("T′E′#", "#", "T′→ε"), ("E′#", "#", "E′→ε"), ("#", "#", "accept"),
    ]
    assert predictive_trace(EXPRESSION, "E", "i*)") == opening("i*)#") + [
        ("T′E′#", "*)#", "T′→*FT′"), ("*FT′E′#", "*)#", "match *"),
        ("FT′E′#", ")#", "error M[F,)]"),
    ]
    assert predictive_trace(EXPRESSION, "E", "i+*i") == opening("i+*i#") + [
        ("T′E′#", "+*i#", "T′→ε"), ("E′#", "+*i#", "E′→+TE′"),
        ("+TE′#", "+*i#", "match +"), ("TE′#", "*i#", "error M[T,*]"),
    ]


def check_recursive_traces():
    # Example 5.10, Q11, and the loop in Q12.
    first, follow = first_and_follow(RECURSIVE, "E")
    assert first["A"] == {"a", "b"} and first["E"] == {"e"}
    assert first_of(("E", "d"), first) == {"e"}
    assert first_of(("a", "C"), first) == {"a"}
    assert follow["C"] == follow["B"] == {"a", "b"}
    assert recursive_trace("eeadadbac") == [
        (1, "e", "E→eBA"), (1, "e", "match e"), (2, "e", "B→Ed"),
        (2, "e", "E→eBA"), (2, "e", "match e"), (3, "a", "B→aC"),
        (3, "a", "match a"), (4, "d", "C→dC"), (4, "d", "match d"),
        (5, "a", "C→ε"), (5, "a", "A→a"), (5, "a", "match a"),
        (6, "d", "match d"), (7, "b", "A→bAc"), (7, "b", "match b"),
        (8, "a", "A→a"), (8, "a", "match a"), (9, "c", "match c"),
        (10, "#", "accept"),
    ]
    trace = recursive_trace("eaebac")
    assert (3, "e", "C→e") in trace
    assert [row[:2] for row in trace if row[2].startswith("match ")] == list(
        enumerate("eaebac", 1)
    )
    assert trace[-1] == (7, "#", "accept")
    try:
        recursive_trace("eaebaa")
    except ValueError as error:
        assert error.args == (6, "a", "expected c")
    else:
        raise AssertionError("eaebaa should fail at the last a")

    trace = predictive_trace(EXPRESSION, "E", "i+i+i")
    assert [
        rest for stack, rest, action in trace if stack == "T′E′#" and action == "T′→ε"
    ] == ["+i+i#", "+i#", "#"]
    assert sum(action == "E′→+TE′" for _, _, action in trace) == 2
    assert trace[-1] == ("#", "#", "accept")


def check_operator_position():
    # Dragon Book fig. 2.24, with the print action before or after the next rest.
    def emit(expr, delayed):
        if len(expr) == 1:
            return expr
        a, op, b, *tail = expr
        more = emit(b + "".join(tail), delayed)
        return a + more + op if delayed else a + b + op + more[1:]

    for delayed, expected, value in [(False, "95-2+", 6), (True, "952+-", 2)]:
        postfix = emit("9-5+2", delayed)
        assert postfix == expected
        values = []
        for symbol in postfix:
            if symbol.isdigit():
                values.append(int(symbol))
            else:
                right, left = values.pop(), values.pop()
                values.append(left - right if symbol == "-" else left + right)
        assert values == [value]


if __name__ == "__main__":
    check_operator_position()
    check_derivations()
    check_rewrites()
    check_sets_and_tables()
    check_predictive_traces()
    check_recursive_traces()
    print("CMP-05: derivations, grammar rewrites, sets, LL(1) tables and parsers passed")
