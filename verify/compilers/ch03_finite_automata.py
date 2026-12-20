"""Reconstruct the chapter's automata, conversions, and practice answers."""

from collections import defaultdict, deque
from itertools import combinations, product
import re


EPSILON = ""


def epsilon_closure(edges, starts):
    visited = set(starts)
    pending = list(visited)
    while pending:
        current = pending.pop()
        for target in edges.get((current, EPSILON), ()):
            if target not in visited:
                visited.add(target)
                pending.append(target)
    return frozenset(visited)


def step(edges, states, symbol):
    return frozenset(target for state in states for target in edges.get((state, symbol), ()))


def ndfa_trace(edges, start, word):
    state = epsilon_closure(edges, start)
    trace = [state]
    for symbol in word:
        state = epsilon_closure(edges, step(edges, state, symbol))
        trace.append(state)
    return trace


def dfa_trace(edges, start, word):
    trace = [start]
    for symbol in word:
        trace.append(edges.get((trace[-1], symbol)))
    return trace


def determinize(edges, start, alphabet):
    initial = epsilon_closure(edges, start)
    pending = deque([initial])
    known = {initial}
    table = {}
    while pending:
        current = pending.popleft()
        for symbol in alphabet:
            successor = epsilon_closure(edges, step(edges, current, symbol))
            table[current, symbol] = successor
            if successor not in known:
                pending.append(successor)
                known.add(successor)
    return initial, table


def remove_epsilon(edges, states, start, final, alphabet):
    closures = {state: epsilon_closure(edges, [state]) for state in states}
    table = {(state, symbol): step(edges, closures[state], symbol)
             for state in states for symbol in alphabet}
    new_final = {state for state in states if closures[state] & final}
    return table, epsilon_closure(edges, start), new_final


def refine_dfa(edges, states, final, alphabet):
    groups = {frozenset(group) for group in (states - final, final) if group}
    history = [groups]
    while True:
        owner = {state: group for group in groups for state in group}
        refined = set()
        for group in groups:
            by_signature = defaultdict(set)
            for state in group:
                signature = tuple(owner[edges[state, symbol]] for symbol in alphabet)
                by_signature[signature].add(state)
            refined.update(frozenset(block) for block in by_signature.values())
        if refined == groups:
            return history
        groups = refined
        history.append(groups)


def grammar_to_ndfa(rules, fresh_final):
    """Rule right sides are pairs (terminal, next variable); use None on stopping."""
    edges = defaultdict(set)
    accepting = {fresh_final}
    for left, right_sides in rules.items():
        for terminal, variable in right_sides:
            if terminal == EPSILON and variable is None:
                accepting.add(left)
            else:
                edges[left, terminal].add(fresh_final if variable is None else variable)
    return dict(edges), accepting


def ndfa_to_grammar(edges, start, final, use_empty_productions):
    rules = defaultdict(set)
    for (source, letter), targets in edges.items():
        for target in targets:
            rules[source].add((letter, target))
            if not use_empty_productions and target in final:
                rules[source].add((letter, None))
    empty_sources = final if use_empty_productions else {start} & final
    for state in empty_sources:
        rules[state].add((EPSILON, None))
    return rules


def words(alphabet, limit):
    return ("".join(characters) for size in range(limit + 1) for characters in product(alphabet, repeat=size))


def assert_regex_language(edges, start, final, pattern, alphabet, limit):
    for word in words(alphabet, limit):
        observed = bool(ndfa_trace(edges, start, word)[-1] & final)
        assert observed == bool(re.fullmatch(pattern, word)), (pattern, word)


def eliminate_state(edges, removed):
    """Compose paths through one state in a regex-labelled transition graph."""
    retained = {(left, right): label for (left, right), label in edges.items()
                if removed not in (left, right)}
    entering = [(left, label) for (left, right), label in edges.items()
                if right == removed and left != removed]
    leaving = [(right, label) for (left, right), label in edges.items()
               if left == removed and right != removed]
    loop_label = edges.get((removed, removed))
    repeated = f"(?:{loop_label})*" if loop_label else ""
    for source, prefix in entering:
        for destination, suffix in leaving:
            via = prefix + repeated + suffix
            old = retained.get((source, destination))
            retained[source, destination] = via if old is None else f"(?:{via}|{old})"
    return retained


def verify_formal_models():
    assert len(list(product(range(3), "01"))) == 6
    assert len([s for n in range(3) for s in combinations("pq", n)]) == 4
    last_digit = {(s, digit): digit for s, digit in product("01", repeat=2)}
    assert dfa_trace(last_digit, "0", "10") == ["0", "1", "0"]
    edges = {("s", EPSILON): {"p"}, ("p", "a"): {"q"}, ("q", EPSILON): {"f"}}
    assert step(edges, {"s", "p"}, "a") == {"q"}
    assert ndfa_trace(edges, {"s"}, "aa") == [{"s", "p"}, {"q", "f"}, set()]
    # Example 3.1 and Q1: the exact p.9 DFA.
    binary = {(1, "0"): 1, (1, "1"): 2, (2, "0"): 1, (2, "1"): 3,
              (3, "0"): 4, (3, "1"): 3, (4, "0"): 4, (4, "1"): 3}
    expected = {"0011": [1, 1, 1, 2, 3], "1010": [1, 2, 1, 2, 1],
                "1100": [1, 2, 3, 4, 4], "10101": [1, 2, 1, 2, 1, 2]}
    for word, trace in expected.items():
        assert dfa_trace(binary, 1, word) == trace
    compact = {(1, "0"): 1, (1, "1"): 2, (2, "0"): 1, (2, "1"): 3,
               (3, "0"): 3, (3, "1"): 3}
    assert dfa_trace(binary, 1, "110") == [1, 2, 3, 4]
    assert [dfa_trace(compact, 1, word)[-1] for word in ("11", "101")] == [3, 2]
    for word in words("01", 6):
        assert (dfa_trace(binary, 1, word)[-1] in {3, 4}) == ("11" in word)
        assert (dfa_trace(compact, 1, word)[-1] == 3) == ("11" in word)

    # Q2: p.13 equivalence includes the empty word accepted by both initial states.
    first = {(0, "a"): 1, (1, "b"): 0}
    second = {(0, "a"): 1, (1, "b"): 2, (2, "a"): 1}
    for word in words("ab", 7):
        accepts_first = dfa_trace(first, 0, word)[-1] == 0
        accepts_second = dfa_trace(second, 0, word)[-1] in {0, 2}
        assert accepts_first == accepts_second == bool(re.fullmatch("(ab)*", word))
    assert [dfa_trace(second, 0, word)[-1] in {0, 2} for word in ("", "abba", "abab")] == [True, False, True]

    # Example 3.2 and Q3: direct use of NDFA mappings rather than a guessed path.
    nondeterministic = {(0, "x"): {1, 2}, (0, "y"): {0}, (1, "x"): {0}, (1, "y"): {1, 2},
                        (2, "x"): {3}, (2, "y"): {3}, (3, "x"): {1, 3}, (3, "y"): {3}}
    assert ndfa_trace(nondeterministic, [0], "xyx") == [{0}, {1, 2}, {1, 2, 3}, {0, 1, 3}]
    assert ndfa_trace(nondeterministic, [0], "yx") == [{0}, {0}, {1, 2}]
    assert ndfa_trace(nondeterministic, [0], "xx") == [{0}, {1, 2}, {0, 3}]

    # Example 3.4: all 15 nonempty rows and only six accessible ones.
    data = [
        ("0", "12", "0"), ("1", "0", "12"), ("2", "3", "3"), ("3", "13", "3"),
        ("01", "012", "012"), ("02", "123", "03"), ("03", "123", "03"),
        ("12", "03", "123"), ("13", "013", "123"), ("23", "13", "3"),
        ("012", "0123", "0123"), ("013", "0123", "0123"), ("023", "123", "03"),
        ("123", "013", "123"), ("0123", "0123", "0123"),
    ]
    covered = {frozenset(group) for count in range(1, 5) for group in combinations(range(4), count)}
    assert len(covered | {frozenset()}) == 2 ** 4 == 16
    assert {frozenset(map(int, row)) for row, _, _ in data} == covered
    for current, x, y in data:
        subset = {int(state) for state in current}
        assert step(nondeterministic, subset, "x") == {int(state) for state in x}
        assert step(nondeterministic, subset, "y") == {int(state) for state in y}
    _, reachable_table = determinize(nondeterministic, [0], "xy")
    reachable = {subset for subset, _ in reachable_table}
    assert reachable == {frozenset(map(int, row)) for row in ("0", "12", "03", "123", "013", "0123")}
    assert sum(1 in subset for subset in reachable) == 4


def verify_epsilon_and_minimization():
    # Example 3.3: first collapse the exact epsilon cycle; then remove p.26's arc.
    cycle = {("q0", EPSILON): {"q1"}, ("q1", EPSILON): {"q4"}, ("q4", EPSILON): {"q0"},
             ("q1", "a"): {"q2", "q4"}, ("q4", "b"): {"q3"},
             ("q2", "b"): {"q3"}, ("q3", "b"): {"q2"}}
    component = {"q0", "q1", "q4"}
    assert all(epsilon_closure(cycle, [state]) == component for state in component)
    mapped = {state: "R" if state in component else state for state in ("q0", "q1", "q2", "q3", "q4")}
    rewritten = defaultdict(set)
    for (source, symbol), targets in cycle.items():
        if symbol != EPSILON:
            rewritten[mapped[source], symbol].update(mapped[target] for target in targets)
    assert rewritten == {("R", "a"): {"q2", "R"}, ("R", "b"): {"q3"},
                         ("q2", "b"): {"q3"}, ("q3", "b"): {"q2"}}
    for word in words("ab", 6):
        assert ("q3" in ndfa_trace(cycle, ["q0"], word)[-1]) == (
            "q3" in ndfa_trace(rewritten, ["R"], word)[-1]
        )

    arcs = {(0, "a"): {1}, (1, EPSILON): {2}, (1, "c"): {3},
            (2, "c"): {2}, (2, "d"): {1}, (2, "b"): {4}, (3, "d"): {3, 4}}
    normalized, start, final = remove_epsilon(arcs, range(5), [0], {4}, "abcd")
    assert start == {0} and final == {4}
    assert [normalized[1, letter] for letter in "bcd"] == [{4}, {2, 3}, {1}]
    assert ndfa_trace(normalized, start, "acd") == [{0}, {1}, {2, 3}, {1, 3, 4}]
    assert ndfa_trace(normalized, start, "ab")[-1] == {4}
    for word in words("abcd", 5):
        assert (4 in ndfa_trace(arcs, [0], word)[-1]) == (4 in ndfa_trace(normalized, start, word)[-1])

    # Q4: transitive inheritance is required; Q6: lost paths become a sink.
    chain = {("S", EPSILON): {"A"}, ("A", EPSILON): {"B"}, ("B", "b"): {"F"}}
    eliminated, start, final = remove_epsilon(chain, "SABF", ["S"], {"F"}, "ab")
    assert start == set("SAB") and final == {"F"}
    assert all(eliminated[state, "b"] == {"F"} for state in "SAB")
    assert_regex_language(eliminated, start, final, "b", "ab", 4)
    initial, full = determinize({("S", "a"): {"F"}}, ["S"], "ab")
    s, f, empty = initial, frozenset("F"), frozenset()
    assert full == {(s, "a"): f, (s, "b"): empty, (f, "a"): empty, (f, "b"): empty,
                    (empty, "a"): empty, (empty, "b"): empty}

    # Example 3.5 and Q5: actual slide p.40 includes both loops at C.
    slide = {("S", EPSILON): {"A"}, ("A", EPSILON): {"B", "C"}, ("C", EPSILON): {"A"},
             ("A", "a"): {"D"}, ("D", "a"): {"A"}, ("C", "a"): {"C"},
             ("C", "b"): {"C"}, ("B", "b"): {"Z"}}
    initial, dfa = determinize(slide, ["S"], "ab")
    active = {"S"}
    for expected in (set("SA"), set("SABC"), set("SABC")):
        active |= step(slide, active, EPSILON)
        assert active == expected
    a, b = map(frozenset, ("ABCD", "ABCZ"))
    assert initial == set("SABC")
    assert [step(slide, subset, letter) for subset in (initial, a, b) for letter in "ab"] == [
        set("CD"), set("CZ"), set("ACD"), set("CZ"), set("CD"), set("CZ")
    ]
    assert dfa == {(subset, "a"): a for subset in (initial, a, b)} | {
        (subset, "b"): b for subset in (initial, a, b)
    }
    assert [dfa_trace(dfa, initial, word)[-1] == b for word in ("bba", "bb", "bab", "")] == [
        False, True, True, False
    ]
    assert_regex_language(slide, ["S"], {"Z"}, "[ab]*b", "ab", 7)
    incomplete = {key: targets for key, targets in slide.items() if key != ("C", "b")}
    assert step(incomplete, initial, "b") == {"Z"}
    assert not ndfa_trace(incomplete, ["S"], "bab")[-1]

    # Example 3.6 and Q7: inaccessible vs dead, and a genuine refinement round.
    slides_46 = {("S", "a"): {"C"}, ("S", "b"): {"B"}, ("A", "a"): {"Z"},
                 ("B", "a"): {"Z"}, ("C", "a"): {"C"}}
    _, subset = determinize(slides_46, ["S"], "ab")
    assert {next(iter(q)) for q, _ in subset if q} == set("SBCZ")
    assert_regex_language(slides_46, ["S"], {"Z"}, "ba", "ab", 5)
    assert all("Z" not in ndfa_trace(slides_46, ["C"], word)[-1] for word in words("ab", 4))

    slides_47 = {(state, symbol): target for state, pair in zip("FGHIJ", ("GH", "IH", "GJ", "IJ", "IJ"))
                 for symbol, target in zip("01", pair)}
    result = refine_dfa(slides_47, set("FGHIJ"), set("IJ"), "01")
    assert result == [
        {frozenset("FGH"), frozenset("IJ")},
        {frozenset("F"), frozenset("G"), frozenset("H"), frozenset("IJ")},
    ]
    minimized = {(state, symbol): target for state, pair in zip("FGHK", ("GH", "KH", "GK", "KK"))
                 for symbol, target in zip("01", pair)}
    for word in words("01", 7):
        assert (dfa_trace(slides_47, "F", word)[-1] in "IJ") == (dfa_trace(minimized, "F", word)[-1] == "K")
    assert dfa_trace(slides_47, "G", "0")[-1] == "I" and dfa_trace(slides_47, "H", "0")[-1] == "G"
    assert [slides_47[q, "0"] for q in "FGH"] == list("GIG")
    assert [slides_47[q, "1"] for q in "FH"] == list("HJ")
    assert all(slides_47["I", x] == slides_47["J", x] for x in "01")


def verify_regular_conversions():
    cycle = {("S", "a"): "A", ("S", "d"): "B", ("A", "b"): "B", ("B", "c"): "A"}
    for word in words("abcd", 3):
        correct = bool(re.fullmatch(r"(ab|d)(cb)*", word))
        assert correct == (dfa_trace(cycle, "S", word)[-1] == "B")
        if len(word) <= 1:
            assert correct == bool(re.fullmatch(r"(ab|d)c*b*", word))
    assert re.fullmatch(r"(ab|d)c*b*", "dc") and dfa_trace(cycle, "S", "dc") == ["S", "B", "A"]
    # Figure cmp03-thompson.svg: substitute one-character fragments into each block.
    concatenation = {
        ("A", EPSILON): {"e1-in"}, ("e1-in", "a"): {"e1-out"},
        ("e1-out", EPSILON): {"e2-in"}, ("e2-in", "b"): {"e2-out"},
        ("e2-out", EPSILON): {"B"},
    }
    alternation = {
        ("A", EPSILON): {"e1-in", "e2-in"}, ("e1-in", "a"): {"e1-out"},
        ("e2-in", "b"): {"e2-out"}, ("e1-out", EPSILON): {"B"},
        ("e2-out", EPSILON): {"B"},
    }
    closure = {
        ("A", EPSILON): {"P", "B"}, ("P", "a"): {"Q"}, ("Q", EPSILON): {"P", "B"},
    }
    for diagram, pattern in ((concatenation, "ab"), (alternation, "[ab]"), (closure, "a*")):
        assert_regex_language(diagram, ["A"], {"B"}, pattern, "ab", 6)

    # Examples 3.7, 3.11, 3.12 and Q8, Q13–Q14: regular grammar to automaton and RE.
    cases = [
        ({"Z": [("0", "U"), ("1", "V")], "U": [("1", "Z"), ("1", None)],
          "V": [("0", "Z"), ("0", None)]}, "Z", "(01|10)+", "01", 7),
        ({"S": [("a", "S"), ("a", "B")], "B": [("b", "B"), ("b", "A")],
          "A": [("c", "A"), ("c", None)]}, "S", "a*ab*bc*c", "abc", 6),
        ({"S": [("d", "A"), ("e", "B")], "A": [("a", "A"), ("b", None)],
          "B": [("b", "B"), ("c", None)]}, "S", "da*b|eb*c", "abcde", 5),
        ({"S": [("a", "A")], "A": [("a", "A"), ("b", "A"), ("d", None)]},
         "S", "a(a|b)*d", "abd", 6),
        ({"S": [("a", "S"), ("b", "S"), ("a", None)]}, "S", "[ab]*a", "ab", 7),
        ({"S": [("a", "A"), ("b", "S")], "A": [("a", None)]}, "S", "b*aa", "ab", 6),
        ({"S": [("a", "S"), ("b", "T")], "T": [("c", "T"), ("d", None)]},
         "S", "a*bc*d", "abcd", 5),
        ({"S": [("x", "S"), ("y", "S"), ("y", None)]}, "S", "[xy]*y", "xy", 6),
    ]
    for rules, start, regex, alphabet, limit in cases:
        edges, final = grammar_to_ndfa(rules, "fresh")
        assert_regex_language(edges, [start], final, regex, alphabet, limit)
    edges, accepts = grammar_to_ndfa(cases[0][0], "Zf")
    assert edges["U", "1"] == {"Z", "Zf"} and accepts == {"Zf"}
    assert ndfa_trace(edges, ["Z"], "0110")[-1] & accepts
    assert not ndfa_trace(edges, ["Z"], "0")[-1] & accepts
    # Every explicitly listed boundary string is checked against its case.
    by_case = [(1, ("abc",), ("abb",)), (2, ("db", "ebbc"), ()),
               (3, ("ad", "ababd"), ("a",)), (4, ("bba",), ("abb",)),
               (5, ("bbaa",), ("ba",)), (6, ("bd", "aabccd"), ("acd",)),
               (7, ("xxy",), ("", "yyx"))]
    for index, accepted, rejected in by_case:
        rules, start, _, _, _ = cases[index]
        automaton, final = grammar_to_ndfa(rules, "fresh")
        assert all(ndfa_trace(automaton, [start], word)[-1] & final for word in accepted)
        assert not any(ndfa_trace(automaton, [start], word)[-1] & final for word in rejected)

    # Example 3.8 and Q9: accepting reached states and epsilon alternatives.
    recurring = {("S", "a"): {"S", "A"}, ("S", "b"): {"S", "B"},
                 ("A", "a"): {"C"}, ("B", "b"): {"D"},
                 ("C", "a"): {"C"}, ("C", "b"): {"C"},
                 ("D", "a"): {"D"}, ("D", "b"): {"D"}}
    for epsilon_form in (False, True):
        rules = ndfa_to_grammar(recurring, "S", {"C", "D"}, epsilon_form)
        for q, x, dest in zip("SSAC", "baab", "SACC"):
            assert dest in recurring[q, x]
        edges, final = grammar_to_ndfa(rules, "fresh")
        assert_regex_language(edges, ["S"], final, "[ab]*(aa|bb)[ab]*", "ab", 7)
        assert ndfa_trace(edges, ["S"], "baab")[-1] & final
        assert not ndfa_trace(edges, ["S"], "aba")[-1] & final
        variants = ndfa_to_grammar({("S", "a"): {"A"}, ("A", "b"): {"A"}}, "S", {"A"}, epsilon_form)
        edges, final = grammar_to_ndfa(variants, "fresh")
        assert_regex_language(edges, ["S"], final, "ab*", "ab", 6)
        assert ndfa_trace(edges, ["S"], "a")[-1] & final
        assert ndfa_trace(edges, ["S"], "abb")[-1] & final
        assert not ndfa_trace(edges, ["S"], "")[-1] & final

    # p.59/p.60 and Q10: boundary strings and equality of the two regular expressions.
    ending = {(0, "a"): {0, 1}, (0, "b"): {0}, (1, "b"): {2}, (2, "b"): {3}}
    assert ndfa_trace(ending, [0], "aabbb") == [{0}, {0, 1}, {0, 1}, {0, 2}, {0, 3}, {0}]
    assert_regex_language(ending, [0], {3}, "[ab]*abb", "ab", 8)
    with_tail = ending | {(3, "a"): {3}, (3, "b"): {3}}
    assert_regex_language(with_tail, [0], {3}, "[ab]*abb[ab]*", "ab", 8)
    current = {"b"}
    for suffixes in ({"b", "ab"}, {"b", "ab", "aab"}):
        current = {"b"} | {"a" + word for word in current}
        assert current == suffixes
    assert re.fullmatch("a*b", "ab") and not re.fullmatch("ba*", "ab")
    tail = r"0[01]*0|1[01]*1|0|1"
    assert [bool(re.fullmatch(tail, word)) for word in ("", "0", "01", "0110")] == [False, True, False, True]
    for word in words("ab", 8):
        assert bool(re.fullmatch("b(ab)*", word)) == bool(re.fullmatch("(ba)*b", word))

    # Example 3.9 / p.66–67 and Q11: construction from a regular expression.
    ex = {("S", "x"): {"P", "R"}, ("S", "y"): {"Q"},
          ("P", "y"): {"P"}, ("P", EPSILON): {"Z"},
          ("Q", "x"): {"Q"}, ("Q", "y"): {"Z"}, ("R", "y"): {"T"}, ("T", "x"): {"Z"}}
    assert_regex_language(ex, ["S"], {"Z"}, "xy*|yx*y|xyx", "xy", 8)
    _, determinized = determinize(ex, ["S"], "xy")
    table = [("S", "PRZ", "Q"), ("PRZ", "", "PTZ"), ("Q", "Q", "Z"),
             ("PTZ", "Z", "PZ"), ("Z", "", ""), ("PZ", "", "PZ"), ("", "", "")]
    assert determinized == {(frozenset(current), symbol): frozenset(target)
                            for current, x, y in table for symbol, target in zip("xy", (x, y))}
    assert "Z" in ndfa_trace(ex, ["S"], "x")[-1] and "Z" not in ndfa_trace(ex, ["S"], "yxx")[-1]
    assert_regex_language(recurring, ["S"], {"C", "D"}, "[ab]*(aa|bb)[ab]*", "ab", 7)
    assert_regex_language({("S", EPSILON): {"Z"}}, ["S"], {"Z"}, "", "ab", 4)
    q11 = {("S", "a"): {"S", "P"}, ("S", "b"): {"S"}, ("P", "b"): {"Z"}}
    assert_regex_language(q11, ["S"], {"Z"}, "[ab]*ab", "ab", 7)
    assert "Z" in ndfa_trace(q11, ["S"], "abab")[-1]
    assert "Z" not in ndfa_trace(q11, ["S"], "abba")[-1]

    # Example 3.10 and Q12: compute generated transitions even with existing parallel arcs.
    graph = {("S0", "S"): "", ("S", "A"): "a", ("S", "B"): "d",
             ("A", "B"): "b", ("B", "A"): "c", ("B", "Z"): ""}
    reduced = eliminate_state(graph, "A")
    assert reduced["S", "B"] == "(?:ab|d)" and reduced["B", "B"] == "cb"
    reduced = eliminate_state(eliminate_state(reduced, "S"), "B")
    assert reduced == {("S0", "Z"): "(?:ab|d)(?:cb)*"}
    p69 = {("S", "a"): {"A"}, ("S", "d"): {"B"}, ("A", "b"): {"B"}, ("B", "c"): {"A"}}
    assert_regex_language(p69, ["S"], {"B"}, reduced["S0", "Z"], "abcd", 6)
    assert ndfa_trace(p69, ["S"], "dcbcb") == [{"S"}, {"B"}, {"A"}, {"B"}, {"A"}, {"B"}]
    assert ndfa_trace(p69, ["S"], "dc")[-1] == {"A"}
    assert re.fullmatch(reduced["S0", "Z"], "d") and not re.fullmatch("(ab|d)cb*", "d")
    assert "B" in ndfa_trace(p69, ["S"], "dcb")[-1] and "B" not in ndfa_trace(p69, ["S"], "dbc")[-1]
    q12 = eliminate_state({("S", "M"): "a", ("M", "M"): "b", ("M", "Z"): "c", ("S", "Z"): "d"}, "M")
    assert q12 == {("S", "Z"): "(?:a(?:b)*c|d)"}
    assert [bool(re.fullmatch(q12["S", "Z"], text)) for text in ("ac", "abbc", "d", "ad")] == [
        True, True, True, False
    ]


if __name__ == "__main__":
    verify_formal_models()
    verify_epsilon_and_minimization()
    verify_regular_conversions()
    print("ch03: automaton traces, subset construction, minimization, and RG/RE conversions passed")
