"""Verify the stack traces and tree-based answers from compilers chapter 6."""

from collections import defaultdict
from dataclasses import dataclass, field
from itertools import pairwise


@dataclass
class Node:
    symbol: str
    children: list = field(default_factory=list)

    def leaves(self):
        if not self.children:
            return [self]
        return [leaf for child in self.children for leaf in child.leaves()]


def derive_rightmost(rules, start, expected):
    root = Node(start)
    assert expected[0] == start
    for form in expected[1:]:
        children = root.leaves()
        index = max(i for i, child in enumerate(children) if child.symbol in rules)
        left = "".join(child.symbol for child in children[:index])
        right = "".join(child.symbol for child in children[index + 1:])
        assert form.startswith(left) and form.endswith(right)
        expansion = form[len(left):len(form) - len(right)]
        assert expansion in rules[children[index].symbol], (form, expansion)
        children[index].children = [Node(symbol) for symbol in expansion]
    assert "".join(leaf.symbol for leaf in root.leaves()) == expected[-1]
    return root


def phrase_intervals(node, first=1):
    if not node.children:
        return [], first + 1
    position = first
    subphrases = []
    for child in node.children:
        phrases, position = phrase_intervals(child, position)
        subphrases.extend(phrases)
    direct = all(not child.children for child in node.children)
    word = "".join(child.symbol for child in node.leaves())
    return [(node.symbol, first, position - 1, word, direct), *subphrases], position


def prime_intervals(tree, terminals):
    phrases, _ = phrase_intervals(tree)
    with_terminal = {
        (left, right, word)
        for _, left, right, word, _ in phrases
        if terminals.intersection(word)
    }
    return {
        (left, right, word)
        for left, right, word in with_terminal
        if not any(
            left <= inner_left and inner_right <= right and (left, right) != (inner_left, inner_right)
            for inner_left, inner_right, _ in with_terminal
        )
    }


def stack_trace(word, actions, productions):
    stack, rest = "#", word + "#"
    rows = []
    for action in actions:
        rows.append((stack, rest, stack[1:] + rest[:-1]))
        if action == "shift":
            assert rest[0] != "#"
            stack += rest[0]
            rest = rest[1:]
        else:
            parent, children = action
            assert children in productions[parent] and stack.endswith(children)
            stack = stack[:-len(children)] + parent
    return rows + [(stack, rest, stack[1:] + rest[:-1])]


def boundary_symbols(rules, *, left, skip_head_nonterminal=False):
    boundary = {symbol: set() for symbol in rules}
    while True:
        previous = {symbol: candidates.copy() for symbol, candidates in boundary.items()}
        for symbol, alternatives in rules.items():
            for alternative in alternatives:
                symbols = alternative if left else alternative[::-1]
                head = symbols[0]
                if skip_head_nonterminal and head in rules:
                    if len(symbols) >= 2 and symbols[1] not in rules:
                        boundary[symbol].add(symbols[1])
                else:
                    boundary[symbol].add(head)
                boundary[symbol].update(boundary.get(head, set()))
        if boundary == previous:
            return boundary


def simple_precedence(rules):
    leading = boundary_symbols(rules, left=True)
    trailing = boundary_symbols(rules, left=False)
    relations = defaultdict(set)
    for alternatives in rules.values():
        for rhs in alternatives:
            for first, last in pairwise(rhs):
                relations[first, last].add("=")
                for start in leading.get(last, ()):
                    relations[first, start].add("<")
                for end in trailing.get(first, ()):
                    relations[end, last].add(">")
                    for start in leading.get(last, ()):
                        relations[end, start].add(">")
    return relations


def operator_precedence(rules):
    leading = boundary_symbols(rules, left=True, skip_head_nonterminal=True)
    trailing = boundary_symbols(rules, left=False, skip_head_nonterminal=True)
    relations = defaultdict(set)
    for alternatives in rules.values():
        for rhs in alternatives:
            for first, last in pairwise(rhs):
                if first not in rules and last not in rules:
                    relations[first, last].add("=")
                elif first not in rules:
                    for start in leading[last]:
                        relations[first, start].add("<")
                elif last not in rules:
                    for end in trailing[first]:
                        relations[end, last].add(">")
            for first, middle, last in zip(rhs, rhs[1:], rhs[2:]):
                if first not in rules and middle in rules and last not in rules:
                    relations[first, last].add("=")
    return relations


def matrix(symbols, rows):
    return {
        (first, last): relation
        for first, values in zip(symbols, rows, strict=True)
        for last, relation in zip(symbols, values, strict=True)
        if relation != "."
    }


def precedence_trace(word, relations, productions, start, *, operator=False):
    stack, rest = "#", word + "#"
    steps = []
    while (stack, rest) != ("#" + start, "#"):
        compare = [i for i, symbol in enumerate(stack) if not (operator and symbol == "N")]
        top = stack[compare[-1]]
        next_symbol = rest[0]
        relation = relations.get((top, next_symbol), "?")
        state = (stack, rest, top + relation + next_symbol)
        if relation in ("<", "=") and next_symbol != "#":
            steps.append((*state, "shift", next_symbol))
            stack += next_symbol
            rest = rest[1:]
        elif relation == ">" and len(compare) >= 2:
            left = len(compare) - 1
            while left > 0 and relations.get((stack[compare[left - 1]], stack[compare[left]])) == "=":
                left -= 1
            assert left > 0
            boundary = compare[left - 1]
            assert relations.get((stack[boundary], stack[compare[left]])) == "<"
            handle = stack[boundary + 1:]
            parent = productions.get(handle)
            steps.append((*state, "reduce" if parent else "error", handle))
            if not parent:
                return steps
            stack = stack[:boundary + 1] + parent
        else:
            return steps + [(*state, "error", "")]
    return steps + [(stack, rest, "", "accept", "")]


# 6.1 and Q2–Q4. The current sentence form changes only on reductions.
basic = dict(S=("aAcBe",), A=("b", "Ab"), B=("d",))
derive_rightmost(basic, "S", "S aAcBe aAcde aAbcde abbcde".split())
basic_rows = stack_trace(
    "abbcde",
    ["shift", "shift", ("A", "b"), "shift", ("A", "Ab"), "shift", "shift", ("B", "d"), "shift", ("S", "aAcBe")],
    basic,
)
assert basic_rows == [
    ("#", "abbcde#", "abbcde"), ("#a", "bbcde#", "abbcde"),
    ("#ab", "bcde#", "abbcde"), ("#aA", "bcde#", "aAbcde"),
    ("#aAb", "cde#", "aAbcde"), ("#aA", "cde#", "aAcde"),
    ("#aAc", "de#", "aAcde"), ("#aAcd", "e#", "aAcde"),
    ("#aAcB", "e#", "aAcBe"), ("#aAcBe", "#", "aAcBe"), ("#S", "#", "S"),
]
assert basic_rows[3:6] == [
    ("#aA", "bcde#", "aAbcde"), ("#aAb", "cde#", "aAbcde"), ("#aA", "cde#", "aAcde"),
]
wrong_b = stack_trace(
    "abbcde",
    ["shift", "shift", ("A", "b"), "shift", ("A", "b"), "shift", "shift", ("B", "d"), "shift"],
    basic,
)
assert [s for s, _, _ in wrong_b[5:]] == ["#aAA", "#aAAc", "#aAAcd", "#aAAcB", "#aAAcBe"]
assert all(not wrong_b[-1][0].endswith(rhs) for rules in basic.values() for rhs in rules)
assert [right for alternatives in basic.values() for right in alternatives if "aAb".endswith(right)] == ["b", "Ab"]
one_b = stack_trace(
    "abcde", ["shift", "shift", ("A", "b"), "shift", "shift", ("B", "d"), "shift", ("S", "aAcBe")], basic
)
assert [(stack, rest) for stack, rest, _ in one_b] == [
    ("#", "abcde#"), ("#a", "bcde#"), ("#ab", "cde#"), ("#aA", "cde#"),
    ("#aAc", "de#"), ("#aAcd", "e#"), ("#aAcB", "e#"), ("#aAcBe", "#"), ("#S", "#"),
]
stalled = stack_trace("abce", ["shift", "shift", ("A", "b"), "shift", "shift"], basic)
assert stalled[-1] == ("#aAce", "#", "aAce")
assert all(not stalled[-1][0].endswith(right) for alternatives in basic.values() for right in alternatives)

# 6.2 and Q5–Q6. Identically spelled phrases are distinguished by positions.
phrases = dict(S=("AB",), A=("Aa", "bB"), B=("a", "Sb"))
forms = "S AB ASb AABb AAab AbBab Abaab Aabaab bBabaab baabaab".split()
tree = derive_rightmost(phrases, "S", forms)
result, end = phrase_intervals(tree)
assert end == 8
assert result == [
    ("S", 1, 7, "baabaab", False),
    ("A", 1, 3, "baa", False),
    ("A", 1, 2, "ba", False),
    ("B", 2, 2, "a", True),
    ("B", 4, 7, "baab", False),
    ("S", 4, 6, "baa", False),
    ("A", 4, 5, "ba", False),
    ("B", 5, 5, "a", True),
    ("B", 6, 6, "a", True),
]
direct = [entry for entry in result if entry[-1]]
assert min(direct, key=lambda entry: entry[1]) == ("B", 2, 2, "a", True)
short_tree = derive_rightmost(phrases, "S", "S AB Aa Aaa bBaa baaa".split())
assert phrase_intervals(short_tree)[0] == [
    ("S", 1, 4, "baaa", False), ("A", 1, 3, "baa", False),
    ("A", 1, 2, "ba", False), ("B", 2, 2, "a", True), ("B", 4, 4, "a", True),
]
partial_tree = derive_rightmost(phrases, "S", forms[:-1])
for reductions, handle in enumerate([("B", 2, 2, "a"), ("A", 1, 2, "bB"), ("A", 1, 2, "Aa"), ("B", 3, 3, "a")]):
    current = derive_rightmost(phrases, "S", forms[:len(forms)-reductions])
    direct = [entry for entry in phrase_intervals(current)[0] if entry[-1]]
    assert min(direct, key=lambda item: item[1])[:4] == handle
assert [entry for entry in phrase_intervals(partial_tree)[0] if entry[-1]] == [
    ("A", 1, 2, "bB", True), ("B", 5, 5, "a", True), ("B", 6, 6, "a", True),
]

# 6.3 and Q7–Q8. Derive the handout's entire simple precedence matrix.
list_rules = dict(S=("(R)", "a", "^"), R=("T",), T=("S,T", "S"))
list_matrix = matrix("RSTa^,()", (
    ".......=", ".....=.>", ".......>", ".....>.>",
    ".....>.>", ".<=<<.<.", "=<<<<.<.", ".....>.>",
))
assert simple_precedence(list_rules) == {pair: {value} for pair, value in list_matrix.items()}
list_augmented = simple_precedence({**list_rules, "Z": ("#S#",)})
assert all(len(values) == 1 for values in list_augmented.values())
list_relations = {pair: next(iter(values)) for pair, values in list_augmented.items()}
list_reverse = {rhs: lhs for lhs, alternatives in list_rules.items() for rhs in alternatives}
assert precedence_trace("(a)", list_relations, list_reverse, "S")[2:] == [
    ("#(a", ")#", "a>)", "reduce", "a"),
    ("#(S", ")#", "S>)", "reduce", "S"),
    ("#(T", ")#", "T>)", "reduce", "T"),
    ("#(R", ")#", "R=)", "shift", ")"),
    ("#(R)", "#", ")>#", "reduce", "(R)"),
    ("#S", "#", "", "accept", ""),
]
assert len(list_reverse) == sum(map(len, list_rules.values()))
assert precedence_trace("((a),a)", list_relations, list_reverse, "S") == [
    ("#", "((a),a)#", "#<(", "shift", "("),
    ("#(", "(a),a)#", "(<(", "shift", "("),
    ("#((", "a),a)#", "(<a", "shift", "a"),
    ("#((a", "),a)#", "a>)", "reduce", "a"),
    ("#((S", "),a)#", "S>)", "reduce", "S"),
    ("#((T", "),a)#", "T>)", "reduce", "T"),
    ("#((R", "),a)#", "R=)", "shift", ")"),
    ("#((R)", ",a)#", ")>,", "reduce", "(R)"),
    ("#(S", ",a)#", "S=,", "shift", ","),
    ("#(S,", "a)#", ",<a", "shift", "a"),
    ("#(S,a", ")#", "a>)", "reduce", "a"),
    ("#(S,S", ")#", "S>)", "reduce", "S"),
    ("#(S,T", ")#", "T>)", "reduce", "S,T"),
    ("#(T", ")#", "T>)", "reduce", "T"),
    ("#(R", ")#", "R=)", "shift", ")"),
    ("#(R)", "#", ")>#", "reduce", "(R)"),
    ("#S", "#", "", "accept", ""),
]
assert precedence_trace("(a,^)", list_relations, list_reverse, "S") == [
    ("#", "(a,^)#", "#<(", "shift", "("),
    ("#(", "a,^)#", "(<a", "shift", "a"),
    ("#(a", ",^)#", "a>,", "reduce", "a"),
    ("#(S", ",^)#", "S=,", "shift", ","),
    ("#(S,", "^)#", ",<^", "shift", "^"),
    ("#(S,^", ")#", "^>)", "reduce", "^"),
    ("#(S,S", ")#", "S>)", "reduce", "S"),
    ("#(S,T", ")#", "T>)", "reduce", "S,T"),
    ("#(T", ")#", "T>)", "reduce", "T"),
    ("#(R", ")#", "R=)", "shift", ")"),
    ("#(R)", "#", ")>#", "reduce", "(R)"),
    ("#S", "#", "", "accept", ""),
]
same_right = dict(S=("aA", "aB"), A=("b",), B=("b",))
assert sorted(left for left, alternatives in same_right.items() if "b" in alternatives) == ["A", "B"]

# 6.4–6.5 and Q9–Q12. Check prime phrases, both matrices' distinctions, and traces.
expressions = dict(E=("E+T", "T"), T=("T*F", "F"), F=("(E)", "i"))
times = "E T T*F T*i F*i i*i".split()
derive_rightmost(expressions, "E", times)
times_rows = stack_trace("i*i", [
    "shift", ("F", "i"), ("T", "F"), "shift", "shift", ("F", "i"), ("T", "T*F"), ("E", "T"),
], expressions)
assert list(dict.fromkeys(row[2] for row in times_rows)) == times[::-1]
conflicts = simple_precedence(expressions)
assert {pair: values for pair, values in conflicts.items() if len(values) > 1} == {
    ("+", "T"): {"<", "="}, ("(", "E"): {"<", "="},
}
assert all(not (first in expressions and last in expressions)
           for alternatives in expressions.values() for rhs in alternatives for first, last in pairwise(rhs))
assert any(all(element.isupper() for element in pair) for pair in pairwise("aAB"))
assert not any(all(element.isupper() for element in pair) for pair in pairwise("aA+bB"))
tree = derive_rightmost(expressions, "E", "E E+T E+F E+i T+i F+i i+i".split())
assert prime_intervals(tree, set("+*()i")) == {(1, 1, "i"), (3, 3, "i")}
assert min((entry for entry in phrase_intervals(tree)[0] if entry[-1]), key=lambda entry: entry[1]) == (
    "F", 1, 1, "i", True,
)
for forms, expected_prime in (
    ("E E+T", (1, 3, "E+T")),
    ("E E+T E+F", (1, 3, "E+F")),
    ("E T T*F T*i", (3, 3, "i")),
):
    tree = derive_rightmost(expressions, "E", forms.split())
    assert prime_intervals(tree, set("+*()i")) == {expected_prime}

op_matrix = matrix("+*i()", ("><<<>", ">><<>", ">>..>", "<<<<=", ">>..>"))
assert operator_precedence(expressions) == {pair: {value} for pair, value in op_matrix.items()}
op_augmented = operator_precedence({**expressions, "Z": ("#E#",)})
assert all(len(values) == 1 for values in op_augmented.values())
op_relations = {pair: next(iter(values)) for pair, values in op_augmented.items()}
op_reverse = {rhs: "N" for rhs in ("i", "(N)", "N+N", "N*N")}
for word, expected in [
    ("i+i*i", ("#N+N", "*i#", "+<*", "shift", "*")),
    ("i*i+i", ("#N*N", "+i#", "*>+", "reduce", "N*N")),
    ("i+i+i", ("#N+N", "+i#", "+>+", "reduce", "N+N")),
    ("(i)", ("#(N", ")#", "(=)", "shift", ")")),
    ("ii", ("#i", "i#", "i?i", "error", "")),
]:
    trace = precedence_trace(word, op_relations, op_reverse, "N", operator=True)
    assert expected in trace
assert precedence_trace("(i+i)*i", op_relations, op_reverse, "N", operator=True) == [
    ("#", "(i+i)*i#", "#<(", "shift", "("),
    ("#(", "i+i)*i#", "(<i", "shift", "i"),
    ("#(i", "+i)*i#", "i>+", "reduce", "i"),
    ("#(N", "+i)*i#", "(<+", "shift", "+"),
    ("#(N+", "i)*i#", "+<i", "shift", "i"),
    ("#(N+i", ")*i#", "i>)", "reduce", "i"),
    ("#(N+N", ")*i#", "+>)", "reduce", "N+N"),
    ("#(N", ")*i#", "(=)", "shift", ")"),
    ("#(N)", "*i#", ")>*", "reduce", "(N)"),
    ("#N", "*i#", "#<*", "shift", "*"),
    ("#N*", "i#", "*<i", "shift", "i"),
    ("#N*i", "#", "i>#", "reduce", "i"),
    ("#N*N", "#", "*>#", "reduce", "N*N"),
    ("#N", "#", "", "accept", ""),
]
derive_rightmost(expressions, "E", "E T T*F T*i F*i (E)*i (E+T)*i (E+F)*i (E+i)*i (T+i)*i (F+i)*i (i+i)*i".split())
assert precedence_trace("i+i*i", op_relations, op_reverse, "N", operator=True) == [
    ("#", "i+i*i#", "#<i", "shift", "i"),
    ("#i", "+i*i#", "i>+", "reduce", "i"),
    ("#N", "+i*i#", "#<+", "shift", "+"),
    ("#N+", "i*i#", "+<i", "shift", "i"),
    ("#N+i", "*i#", "i>*", "reduce", "i"),
    ("#N+N", "*i#", "+<*", "shift", "*"),
    ("#N+N*", "i#", "*<i", "shift", "i"),
    ("#N+N*i", "#", "i>#", "reduce", "i"),
    ("#N+N*N", "#", "*>#", "reduce", "N*N"),
    ("#N+N", "#", "+>#", "reduce", "N+N"),
    ("#N", "#", "", "accept", ""),
]
tree = derive_rightmost(expressions, "E", "E E+T E+T*F E+T*i E+F*i E+i*i T+i*i F+i*i i+i*i".split())
assert tree.children[1].symbol == "+" and tree.children[2].children[1].symbol == "*"
assert precedence_trace("i*+i", op_relations, op_reverse, "N", operator=True) == [
    ("#", "i*+i#", "#<i", "shift", "i"),
    ("#i", "*+i#", "i>*", "reduce", "i"),
    ("#N", "*+i#", "#<*", "shift", "*"),
    ("#N*", "+i#", "*>+", "error", "N*"),
]
assert precedence_trace("i+*i", op_relations, op_reverse, "N", operator=True) == [
    ("#", "i+*i#", "#<i", "shift", "i"),
    ("#i", "+*i#", "i>+", "reduce", "i"),
    ("#N", "+*i#", "#<+", "shift", "+"),
    ("#N+", "*i#", "+<*", "shift", "*"),
    ("#N+*", "i#", "*<i", "shift", "i"),
    ("#N+*i", "#", "i>#", "reduce", "i"),
    ("#N+*N", "#", "*>#", "error", "*N"),
]

# 6.6. Treat the multiword Pascal grammar categories as individual symbols.
def adjacent_nonterminals(rhs):
    return [(left, right) for left, right in pairwise(rhs) if left.startswith("<") and right.startswith("<")]


assert adjacent_nonterminals("<循环子句> <子句>".split()) == [("<循环子句>", "<子句>")]
assert not adjacent_nonterminals("for <变量> := <循环表> do <语句>".split())
assert not adjacent_nonterminals("<表达式> to <表达式>".split())
both = {"S": ("aA", "bB"), "A": ("c",), "B": ("c",)}
for forms, prime in [("E E+T E+F", (1, 3, "E+F")), ("E E+T E+F E+i", (3, 3, "i"))]:
    current_tree = derive_rightmost(expressions, "E", forms.split())
    assert prime_intervals(current_tree, set("+*()i")) == {prime}
    assert [(i, j) for _, i, j, _, direct in phrase_intervals(current_tree)[0] if direct] == [(3, 3)]
for first, head in [("a", "A"), ("b", "B")]:
    steps = ["shift", "shift", (head, "c"), ("S", first + head)]
    assert [r[0] for r in stack_trace(first + "c", steps, both)] == [
        "#", "#" + first, "#" + first + "c", "#" + first + head, "#S"
    ]
assert "bA" not in both["S"]
two = {"S": ("AB",), "A": ("a",), "B": ("b",)}
assert [r[2] for r in stack_trace("ab", ["shift", ("A", "a"), "shift", ("B", "b"), ("S", "AB")], two)] == [
    "ab", "ab", "Ab", "Ab", "AB", "S"
]
print("Chapter 6 bottom-up parsing: both matrices, complete traces, and phrase intervals passed.")
