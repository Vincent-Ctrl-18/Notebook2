"""Recompute the examples and practice answers from compilers chapter 2."""

from functools import cache
from itertools import pairwise, product
from string import ascii_uppercase, digits


def concatenate(left, right):
    return {first + last for first in left for last in right}


def language(rules, start, limit):
    """Compute the exact terminal language up to the given length for a CFG."""
    words = {left: set() for left in rules}
    while True:
        old = {left: values.copy() for left, values in words.items()}
        for left, right_sides in rules.items():
            for right in right_sides:
                candidates = {""}
                for symbol in right:
                    candidates = {
                        word
                        for word in concatenate(candidates, words.get(symbol, {symbol}))
                        if len(word) <= limit
                    }
                words[left].update(candidates)
        if old == words:
            return words[start]


def flatten(rules):
    return tuple((left, right) for left, alternatives in rules.items() for right in alternatives)


def derivation(rules, forms, direction=None):
    for current, following in pairwise(forms):
        positions = [
            index
            for index, symbol in enumerate(current)
            if symbol in rules
        ]
        if direction == "left":
            positions = positions[:1]
        elif direction == "right":
            positions = positions[-1:]
        assert any(
            current[:index] + right + current[index + 1:] == following
            for index in positions
            for right in rules[current[index]]
        ), (current, following, direction)


def grammar_type(rules):
    for left, _ in rules:
        assert any(symbol in ascii_uppercase for symbol in left)
    if any(len(left) > 1 for left, _ in rules):
        return 0 if any(len(left) > len(right) for left, right in rules) else 1
    orientations = set()
    for _, right in rules:
        indices = [index for index, symbol in enumerate(right) if symbol in ascii_uppercase]
        if len(indices) > 1:
            return 2
        if indices and len(right) > 1:
            if indices[0] == 0:
                orientations.add("left")
            elif indices[0] == len(right) - 1:
                orientations.add("right")
            else:
                return 2
    return 3 if len(orientations) <= 1 else 2


def parse_trees(rules, start, tokens):
    """Enumerate trees for the nonempty, single-symbol-left examples."""
    @cache
    def match(symbol, left, right):
        if symbol not in rules:
            return ((symbol, ()),) if right - left == 1 and tokens[left] == symbol else ()
        return tuple(
            (symbol, children)
            for rule in rules[symbol]
            for children in match_sequence(tuple(rule), left, right)
        )

    @cache
    def match_sequence(symbols, left, right):
        if len(symbols) == 1:
            return tuple((tree,) for tree in match(symbols[0], left, right))
        return tuple(
            (head,) + tail
            for split in range(left + 1, right - len(symbols) + 2)
            for head in match(symbols[0], left, split)
            for tail in match_sequence(symbols[1:], split, right)
        )

    return match(start, 0, len(tokens))


def prefix_shape(tree):
    symbol, children = tree
    if symbol == "E" and children[0][0] == "-":
        return "-[" + ",".join(prefix_shape(child) for child in children[1:]) + "]"
    return children[0][0]


def expression_shape(tree):
    symbol, children = tree
    if not children:
        return symbol
    if len(children) == 1:
        return expression_shape(children[0])
    if children[0][0] == "(":
        return expression_shape(children[1])
    left, operator, right = map(expression_shape, children)
    return f"({left}{operator}{right})"


def eliminate_unit(rules):
    result = {}
    for left in rules:
        reachable = {left}
        while True:
            extended = reachable | {
                right for member in reachable for right in rules[member] if right in rules
            }
            if extended == reachable:
                break
            reachable = extended
        result[left] = {
            right for member in reachable for right in rules[member] if right not in rules
        }
    return result


def eliminate_empty(rules):
    nullable = set()
    while True:
        extended = nullable | {
            left for left, right in flatten(rules) if set(right) <= nullable
        }
        if extended == nullable:
            break
        nullable = extended

    def alternatives(right):
        pieces = [(symbol, "") if symbol in nullable else (symbol,) for symbol in right]
        return {"".join(choice) for choice in product(*pieces)} - {""}

    return {
        left: set().union(*(alternatives(right) for right in right_sides))
        for left, right_sides in rules.items()
    }


# Examples 2.1–2.3 and questions 1–4.
a = {"a", "ab"}
b = {"", "b"}
assert a | b == {"", "a", "b", "ab"}
assert concatenate(a, b) == {"a", "ab", "abb"}
assert concatenate(b, a) == {"a", "ab", "ba", "bab"}
square = concatenate(a, a)
assert square == {"aa", "aab", "aba", "abab"}
assert {word for word in {""} | a | square if len(word) <= 2} == {"", "a", "ab", "aa"}
tokens = ("BEGIN", "END", "FOR")
assert len(tokens) == 3 and "".join(reversed(tokens)) == "FORENDBEGIN"
assert concatenate({""}, {"", "a"}) == {"", "a"}
assert concatenate({"", "a"}, {"", "a"}) == {"", "a", "aa"}
assert language({"A": ("A", "")}, "A", 4) == {""}
assert language({"A": ("aA", "")}, "A", 4) == {"", "a", "aa", "aaa", "aaaa"}
assert concatenate(set(), {""}) == set()
assert {"abc"[i:j] for i in range(4) for j in range(i, 4)} == {
    "", "a", "b", "c", "ab", "bc", "abc",
}
assert not "abc".startswith("b") and not "abc".endswith("b")
assert "a1b"[1:] == "1b" and "a1b"[2:] == "b" and "a1b"[3:] == ""
derivation({"S": ("aSb", "ab")}, ["S", "aSb", "aabb"])
assert language(dict(S=("aA",), A=("bB",), B=("c",)), "S", 6) == {"abc"}
assert grammar_type([("S", "abc")]) == 3

g0 = (("S", "ACaB"), ("Ca", "aaC"), ("CB", "DB"), ("CB", "E"),
      ("aD", "Da"), ("AD", "AC"), ("aE", "Ea"), ("AE", ""))
g1 = (("S", "aSBC"), ("S", "aBC"), ("CB", "CD"), ("CD", "BD"),
      ("BD", "BC"), ("aB", "ab"), ("bB", "bb"), ("bC", "bc"), ("cC", "cc"))
g2 = dict(Z=("SC",), S=("aAc",), A=("aAc", "bBb"), B=("bB", ""), C=("aCb", ""))
g3 = dict(Z=("U0", "V1"), U=("Z1", "1"), V=("Z0", "0"))
assert [grammar_type(rules) for rules in (g0, g1, flatten(g2), flatten(g3))] == [0, 1, 2, 3]
assert grammar_type((("S", "aSb"), ("S", "ab"))) == 2
assert grammar_type((("S", "aB"), ("B", "Sa"), ("B", "b"))) == 2
assert grammar_type((("S", "aB"), ("aB", "ab"))) == 1
assert grammar_type((("S", "AB"), ("AB", "a"))) == 0

numbers_nd = dict(N=("ND", "D"), D=tuple(digits))
derivation(numbers_nd, "N ND DD 2D 23".split(), "left")
identifier = dict(S=("L", "SL", "SD"), L=tuple(ascii_uppercase), D=tuple(digits))
derivation(identifier, "S SD LD AD A1".split(), "left")
arith = dict(E=("E+T", "T"), T=("T*F", "F"), F=("(E)", "i"))
derivation(arith, ["*TF", "*T*FF"])
derivation(arith, ["E", "E+T", "T+T", "F+T", "i+T", "i+F", "i+i"], "left")
derivation({"S": ("aS", "")}, ("S", "aS", "aaS", "aaaS", "aaa"))
assert all(form.endswith("S") or set(form) <= {"a"} for form in ("S", "aS", "aaa", ""))
assert "Sa" not in {("a" * length) + "S" for length in range(4)}

# Examples 2.4–2.6 and questions 5–7.
limit = 9
goals = [
    ({"S": ("aSb", "ab")}, {"a" * n + "b" * n for n in range(1, 5)}),
    ({"S": ("aSb", "")}, {"a" * n + "b" * n for n in range(5)}),
    (dict(S=("aS", "B"), B=("bB", "b")),
     {"a" * n + "b" * m for n in range(limit) for m in range(1, limit + 1) if n + m <= limit}),
    (dict(S=("aS", "aB"), B=("bbB", "b")),
     {"a" * n + "b" * (2 * m - 1) for n in range(1, limit) for m in range(1, 6) if n + 2*m - 1 <= limit}),
    ({"S": ("aSbb", "ab")}, {"a" * n + "b" * (2 * n - 1) for n in range(1, 4)}),
    ({"S": ("aSbb", "")}, {"a" * n + "b" * (2 * n) for n in range(4)}),
]
for rules, expected in goals:
    assert language(rules, "S", limit) == expected
derivation(goals[4][0], "S aSbb aaSbbbb aaabbbbb".split())
derivation(goals[5][0], "S aSbb aaSbbbb aabbbb".split())

alternating = [
    dict(S=("0A",), A=("10A", "")), dict(S=("S10", "0")),
    dict(S=("0A", "0"), A=("1S",)), dict(S=("A0",), A=("A01", "")),
    dict(S=("01S", "0")), dict(S=("A0", "0"), A=("S1",)),
]
assert [grammar_type(flatten(rules)) for rules in alternating] == [3] * 6
for rules in alternating:
    assert language(rules, "S", limit) == {"0" + "10" * n for n in range(5)}
derivation(alternating[0], "S 0A 010A 01010A 01010".split())
derivation(alternating[2], "S 0A 01S 010A 0101S 01010".split())
derivation(alternating[5], "S A0 S10 A010 S1010 01010".split())
equivalent = {"".join(items) for n in range(1, 5) for items in product("abc", repeat=n)}
for candidate in ("SA", "AS"):
    assert language(dict(S=("A", candidate), A=tuple("abc")), "S", 4) == equivalent

numbers_sa = dict(S=("SA", "A"), A=tuple(digits))
derivation(numbers_sa, "S SA SAA AAA 3AA 36A 365".split(), "left")
rightmost = "S SA S5 SA5 S65 A65 365".split()
derivation(numbers_sa, rightmost, "right")
assert tuple(reversed(rightmost)) == ("365", "A65", "S65", "SA5", "S5", "SA", "S")
assert all("S" + right != "SAA" for right in numbers_sa["A"])
derivation(numbers_sa, "S SA AA 4A 42".split(), "left")
derivation(numbers_sa, "S SA S2 A2 42".split(), "right")
derivation(dict(S=("Aa", "c"), A=("Bc", "a"), B=("Sb", "b")), "S Aa Bca Sbca".split())
derivation(dict(S=("aA", "b"), A=("bB", "a"), B=("cS", "c")), "S aA abB abcS".split())

# Examples 2.7–2.10 and questions 8–10.
prefix = {"E": ("-EE", "-E", "a", "b", "c")}
def prefix_shapes(word):
    return {prefix_shape(tree) for tree in parse_trees(prefix, "E", word)}

assert prefix_shapes("--a-bc") == {
    "-[-[a,-[b,c]]]", "-[-[a],-[b,c]]", "-[-[a,-[b]],c]",
}
assert prefix_shapes("-ab") == {"-[a,b]"}
for unary in (0, 1, 3):
    pending = 1
    need = []
    for pos, symbol in enumerate("--a-bc"):
        pending -= 1
        if symbol == "-":
            pending += 1 if pos == unary else 2
        need.append(pending)
    assert all(x > 0 for x in need[:-1]) and need[-1] == 0
    if unary == 1:
        assert need == [2, 2, 1, 2, 1, 0]
two_trees = parse_trees({"S": ("S+S", "S-S", "9", "5", "2")}, "S", "9-5+2")
assert {expression_shape(t) for t in two_trees} == {"((9-5)+2)", "(9-(5+2))"}
assert (9-5, 5+2, (9-5)+2, 9-(5+2)) == (4, 7, 6, 2)
assert prefix_shapes("---abc") == {"-[-[-[a,b],c]]", "-[-[-[a,b]],c]", "-[-[-[a],b],c]"}
ambiguous = {"S": ("SaS", "SbS", "cSd", "eS", "f")}
left_nested = "S SaS Saf SaSaf Safaf fafaf".split()
right_nested = "S SaS SaSaS SaSaf Safaf fafaf".split()
derivation(ambiguous, left_nested, "right")
derivation(ambiguous, right_nested, "right")
assert len(parse_trees(ambiguous, "S", "fafaf")) == 2
dangling = {
    "S": (("If",), ("i:=E",)),
    "If": (
        ("if", "B", "then", "S"),
        ("if", "B", "then", "S", "else", "S"),
    ),
    "B": (("0",), ("1",)),
}
fixed_if = {
    "stmt": (("matched_stmt",), ("unmatched_stmt",)),
    "matched_stmt": (
        ("if", "expr", "then", "matched_stmt", "else", "matched_stmt"),
        ("i:=E",),
    ),
    "unmatched_stmt": (
        ("if", "expr", "then", "stmt"),
        ("if", "expr", "then", "matched_stmt", "else", "unmatched_stmt"),
    ),
    "expr": (("0",), ("1",)),
}
tokens = "if 0 then if 1 then i:=E else i:=E".split()
assert len(parse_trees(dangling, "S", tokens)) == 2
tree, = parse_trees(fixed_if, "stmt", tokens)
outer, = tree[1]
inner, = outer[1][-1][1]
assert (outer[0], inner[0]) == ("unmatched_stmt", "matched_stmt")
for x, y, expected_left, expected_right in [
    (-1, 7, (-1, 0), (-1, 7)),
    (1, -7, (1, -7), (1, 0)),
    (1, 7, (0, 7), (0, 7)),
]:
    left = ((0, y) if y > 0 else (x, y)) if x > 0 else (x, 0)
    right = ((0, y) if y > 0 else (x, 0)) if x > 0 else (x, y)
    assert (left, right) == (expected_left, expected_right)
ambiguous_expr = {"E": ("E+E", "E-E", "E*E", "E/E", "(E)", "i")}
fixed_expr = dict(E=("E+T", "E-T", "T"), T=("T*F", "T/F", "F"), F=("(E)", "i"))
assert {expression_shape(tree) for tree in parse_trees(ambiguous_expr, "E", "i+i*i")} == {
    "(i+(i*i))", "((i+i)*i)",
}
for word, expected in (
    ("i+i*i", "(i+(i*i))"),
    ("i-i-i", "((i-i)-i)"),
    ("i-i-i*i", "((i-i)-(i*i))"),
    ("(i-i-i)*i", "(((i-i)-i)*i)"),
):
    tree, = parse_trees(fixed_expr, "E", word)
    assert expression_shape(tree) == expected

# Examples 2.11–2.15 and questions 11–14.
uncompressed = dict(S=("Aa", "cc"), A=("Ae", "Ca", "a", "A"), C=("Cb",), D=("b", "Db"))
compressed = dict(S=("Aa", "cc"), A=("Ae", "a"))
assert not language(uncompressed, "C", 8)
assert language(uncompressed, "D", 8) == {"b" * n for n in range(1, 9)}
assert language(uncompressed, "S", 8) == language(compressed, "S", 8)
unit_free = {"E": {"E+T", "T*F", "(E)", "i"}, "T": {"T*F", "(E)", "i"}, "F": {"(E)", "i"}}
assert eliminate_unit(arith) == unit_free
assert language(arith, "E", 7) == language(unit_free, "E", 7)
nullable = dict(A=("aBbD",), B=("DD",), D=("b", ""))
empty_free = {"A": {"aBbD", "aBb", "abD", "ab"}, "B": {"DD", "D"}, "D": {"b"}}
assert eliminate_empty(nullable) == empty_free
assert language(nullable, "A", 8) == language(empty_free, "A", 8)
derivation(nullable, "A aBbD aDDbD aDbD abD ab".split(), "left")
assert language(nullable, "A", 8) == {"ab", "abb", "abbb", "abbbb"}
for start_rule, words in [
    ("ab", {"ab"}), ("abD", {"abb"}), ("aBb", {"abb", "abbb"}), ("aBbD", {"abbb", "abbbb"}),
]:
    assert language(empty_free | {"A": {start_rule}}, "A", 8) == words
assert language(empty_free | {"B": {"DD", "b"}}, "A", 8) == language(nullable, "A", 8)
assert language(nullable | {"D": ("b",)}, "A", 8) == {"abbbb"}

left_s = {"S": ("Sa", "b", "c")}
right_s = dict(S=("bX", "cX"), X=("aX", ""))
assert language(left_s, "S", 8) == language(right_s, "S", 8)
derivation(right_s, "S bX baX baaX baa".split())
right_expr = dict(E=("TX",), X=("+TX", ""), T=("FY",), Y=("*FY", ""), F=("(E)", "i"))
assert language(arith, "E", 7) == language(right_expr, "E", 7)
assert eliminate_unit(dict(S=("A",), A=("B", "a"), B=("b",))) == {
    "S": {"a", "b"}, "A": {"a", "b"}, "B": {"b"},
}

extra_nullable = dict(S=("ABA",), A=("a", ""), B=("b",))
extra_empty_free = {"S": {"ABA", "AB", "BA", "B"}, "A": {"a"}, "B": {"b"}}
assert eliminate_empty(extra_nullable) == extra_empty_free
assert language(extra_empty_free, "S", 4) == {"aba", "ab", "ba", "b"}
assert language({"A": ("ab", "ac", "d")}, "A", 4) == language(dict(A=("aX", "d"), X=("b", "c")), "A", 4)
new_v = dict(U=("vX",), X=("xX", "yX", ""))
assert language({"U": ("Ux", "Uy", "v")}, "U", 8) == language(new_v, "U", 8)
derivation(new_v, "U vX vxX vxyX vxy".split())

backtracking = dict(S=("aAbc", "aB"), A=("ba",), B=("beB", "d"))
derivation(backtracking, "S aAbc ababc".split(), "left")
assert not "abed".startswith("aba")
derivation(backtracking, "S aB abeB abed".split(), "left")
direct = dict(S=("aBc", "bCd"), B=("eB", "f"), C=("dC", "c"))
derivation(direct, "S aBc aeBc aefc".split(), "left")
assert len(parse_trees(direct, "S", "aefc")) == 1
derivation(dict(S=("aB",), B=("b",)), "S aB ab".split(), "left")
assert len("rate*60") == 7 and len(["rate", "*", "60"]) == 3
subtraction = {"E": ("E-E", "i")}
for chain in ("E E-E E-i E-E-i E-i-i i-i-i", "E E-E E-E-E E-E-i E-i-i i-i-i"):
    derivation(subtraction, chain.split(), "right")
assert len(parse_trees(subtraction, "E", "i-i-i")) == 2
assert (9-3)-2 == 4 and 9-(3-2) == 8
for grammar, steps, expected in (
    (dict(S=("AB",), A=("a",), B=("b",)), "S AB aB ab", 2),
    (dict(S=("aB",), B=("b",)), "S aB ab", 3),
):
    derivation(grammar, steps.split(), "left")
    assert language(grammar, "S", 4) == {"ab"}
    assert grammar_type(flatten(grammar)) == expected
print("Chapter 2 formal languages: all derivations, classifications, parse counts and grammar rewrites passed.")
