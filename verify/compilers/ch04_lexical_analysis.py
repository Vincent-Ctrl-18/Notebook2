"""Verify lexical traces, token attributes and the finite automata in Chapter 4."""

from fractions import Fraction
from itertools import product
import re


BINARY_DFA = {
    1: {"0": 1, "1": 2},
    2: {"0": 1, "1": 3},
    3: {"0": 4, "1": 3},
    4: {"0": 4, "1": 3},
}

LEX_DFA = {
    "S137": {"a": "247", "b": "8"},
    "247": {"a": "7", "b": "58"},
    "7": {"a": "7", "b": "8"},
    "58": {"b": "68"},
    "68": {"b": "8"},
    "8": {"b": "8"},
}
LEX_ACTION = {"247": "A1", "58": "A3", "68": "A2", "8": "A3"}
LEX_PATTERNS = [("A1", r"a"), ("A2", r"abb"), ("A3", r"a*bb*")]

IDENTIFIER = r"[a-zA-Z][a-zA-Z0-9]*"
UNSIGNED = r"[0-9]+"
NORMAL_RULES = [
    ("space", r"[ \t\r\n]+"),
    ("id", IDENTIFIER),
    ("number", UNSIGNED),
    ("punct", r":=|[+:*(),]"),
]
LOOKAHEAD_RULES = [
    ("num", r"[0-9]+\.E[0-9]+"),
    ("cmp", r"\.EQ\.|<=|<>|<"),
    ("id", IDENTIFIER),
    ("num", UNSIGNED),
]
MINI_SPECIAL = {"IF": 2, "(": 30, ")": 31, "<=": 32, "+": 34, ":=": 44, ":": 25}


def longest_by_rules(source, rules):
    """Select full matches in decreasing prefix length and written rule order."""
    for length in range(len(source), 0, -1):
        spelling = source[:length]
        for action, pattern in rules:
            if re.fullmatch(pattern, spelling):
                return length, action
    return 0, None


def token_pairs(source, rules):
    while source:
        length, kind = longest_by_rules(source, rules)
        if not length:
            raise ValueError(f"Unexpected character {source[0]!r}")
        spelling, source = source[:length], source[length:]
        if kind != "space":
            yield kind, spelling


def process_dfa(start, transitions, text):
    state = start
    trace = [start]
    for char in text:
        state = transitions[state].get(char)
        trace.append(state)
        if state is None:
            break
    return trace


def longest_by_dfa(text):
    trace = process_dfa("S137", LEX_DFA, text)
    last = (0, None)
    for length, state in enumerate(trace):
        if state in LEX_ACTION:
            last = length, LEX_ACTION[state]
    return last, trace


def read_numeral(text):
    value = 0
    intermediates = [value]
    for digit in text:
        value = 10 * value + int(digit)
        intermediates.append(value)
    return intermediates, format(value, "b")


def mini_tokenize(source):
    """Generate the exercise's tokens, addresses, and lexical errors before #."""
    patterns = [("special", re.escape(spelling)) for spelling in MINI_SPECIAL]
    rules = [*patterns, *NORMAL_RULES[:3]]
    symbols, constants, errors, tokens = {}, {}, [], []
    position = 0
    while position < len(source) and source[position] != "#":
        length, kind = longest_by_rules(source[position:], rules)
        if not length:
            errors.append((position, source[position]))
            position += 1
            continue
        spelling = source[position:position + length]
        if kind == "special":
            tokens.append((MINI_SPECIAL[spelling], None))
        elif kind == "id":
            address = symbols.setdefault(spelling, 10 + 4 * len(symbols))
            tokens.append((21, address))
        elif kind == "number":
            address = constants.setdefault(int(spelling), 100 + 4 * len(constants))
            tokens.append((22, address))
        else:
            assert kind == "space"
        position += length
    return tokens, symbols, constants, errors


def main():
    numbers = [("number", r"[0-9]+(e[+-]?[0-9]+)?"), ("id", "[a-z][a-z0-9]*"), ("plus", r"\+")]
    assert [longest_by_rules(s, numbers)[0] for s in ("7", "7e", "7e+", "7e+2", "7e+x")] == [1, 1, 1, 4, 1]
    assert [s for _, s in token_pairs("7e+x", numbers)] == ["7", "e", "+", "x"]
    priority = [("keyword", "if"), ("name", "[a-z][a-z0-9]*")]
    assert [longest_by_rules("if", order) for order in (priority, priority[::-1])] == [
        (2, "keyword"), (2, "name")
    ]
    for order in (priority, priority[::-1]):
        assert longest_by_rules("if2", order) == (3, "name")
    basic = priority + [("space", " +"), ("op", r"\*|:="), ("num", r"\d+")]
    assert list(token_pairs("position:=rate*60", basic)) == list(token_pairs("position := rate * 60", basic))
    assert list(token_pairs("rate2*60", basic)) == [("name", "rate2"), ("op", "*"), ("num", "60")]
    assert [s for _, s in token_pairs("rate 2*60", basic)] == ["rate", "2", "*", "60"]
    assert longest_by_rules("@2*60", basic) == (0, None)
    # Examples 4.1 and 4.2, Q1–Q2: preserve p.5 vs p.12 address conventions.
    source = "position := initial + rate * 60"
    table = {}
    encoded = []
    for kind, spelling in token_pairs(source, NORMAL_RULES):
        if kind == "punct":
            encoded.append((spelling,))
        else:
            address = table.setdefault(spelling, len(table) + 1)
            encoded.append((kind, address))
    assert encoded == [("id", 1), (":=",), ("id", 2), ("+",), ("id", 3), ("*",), ("number", 4)]
    assert table == {"position": 1, "initial": 2, "rate": 3, "60": 4}
    assert len("initial") == 7 and len("rate") == 4
    identifiers = {name: 10 + i * 4 for i, name in enumerate(("position", "initial", "rate"))}
    reals = {number: 100 + i * 4 for i, number in enumerate((Fraction("3.14"), Fraction("0.005")))}
    assert (21, identifiers["position"]) == (21, 10)
    assert (21, identifiers["initial"]) == (21, 14)
    assert (21, identifiers["rate"]) == (21, 18)
    assert (22, reals[Fraction("0.314") * 10]) == (22, 100)
    assert (22, reals[Fraction("0.5") / 100]) == (22, 104)

    # Example 4.3: p.16 prefix cases have independent family rules.
    assert list(token_pairs("x<=y", LOOKAHEAD_RULES)) == [("id", "x"), ("cmp", "<="), ("id", "y")]
    assert list(token_pairs("x<y", LOOKAHEAD_RULES)) == [("id", "x"), ("cmp", "<"), ("id", "y")]
    assert list(token_pairs("5.EQ.M", LOOKAHEAD_RULES)) == [("num", "5"), ("cmp", ".EQ."), ("id", "M")]
    assert list(token_pairs("5.E08", LOOKAHEAD_RULES)) == [("num", "5.E08")]
    # Figure 3.13. States 4 and 8 keep the lookahead character for the next token.
    relop = {0: {"<": 1, "=": 5, ">": 6}, 1: {"=": 2, ">": 3}, 6: {"=": 7}}
    accepts = {2: "LE", 3: "NE", 4: "LT", 5: "EQ", 7: "GE", 8: "GT"}
    for spelling, code in [("<", "LT"), ("<=", "LE"), ("<>", "NE"), ("=", "EQ"), (">=", "GE"), (">", "GT")]:
        text = spelling + "y"
        state = 0
        for cursor, ch in enumerate(text, 1):
            state = relop[state].get(ch, {1: 4, 6: 8}.get(state))
            if state in accepts:
                break
        end = cursor - int(state in (4, 8))
        assert (text[:end], accepts[state], text[end:]) == (spelling, code, "y")

    # Example 4.4 and Q6: p.17 traces and the language recognized by the given graph.
    assert process_dfa(1, BINARY_DFA, "0110") == [1, 1, 2, 3, 4]
    assert process_dfa(1, BINARY_DFA, "1010") == [1, 2, 1, 2, 1]
    assert process_dfa(1, BINARY_DFA, "10110") == [1, 2, 1, 2, 3, 4]
    assert process_dfa(1, BINARY_DFA, "10101") == [1, 2, 1, 2, 1, 2]
    for length in range(8):
        for letters in product("01", repeat=length):
            text = "".join(letters)
            assert (process_dfa(1, BINARY_DFA, text)[-1] in {3, 4}) == ("11" in text)

    # Examples 4.5–4.6, Q5/Q7/Q11: boundary retention, symbol reuse, numeric conversion.
    tokens, symbols, _, errors = mini_tokenize("x9+x9#")
    assert tokens == [(21, 10), (34, None), (21, 10)]
    assert symbols == {"x9": 10} and not errors
    assert list(token_pairs("a:=b:c", NORMAL_RULES)) == [
        ("id", "a"), ("punct", ":="), ("id", "b"), ("punct", ":"), ("id", "c")
    ]
    assert re.fullmatch(IDENTIFIER, "9ab") is None
    assert list(token_pairs("9ab", NORMAL_RULES)) == [("number", "9"), ("id", "ab")]
    tokens = list(token_pairs("x9:=60+1", NORMAL_RULES))
    assert tokens == [("id", "x9"), ("punct", ":="), ("number", "60"), ("punct", "+"), ("number", "1")]
    assert ["".join(s for _, s in tokens[i:]) for i in range(1, len(tokens)+1)] == [
        ":=60+1", "60+1", "+1", "1", "",
    ]
    assert read_numeral("60") == ([0, 6, 60], "111100")
    assert read_numeral("37") == ([0, 3, 37], "100101")

    # Example 4.7 and Q8–Q9: compare the slide DFA against rule-based prefix matching.
    edges = {(1, "a"): 2, (3, "a"): 4, (4, "b"): 5, (5, "b"): 6,
             (7, "a"): 7, (7, "b"): 8, (8, "b"): 8}
    states = {1, 3, 7}
    for ch, subset in zip("abbb", ("247", "58", "68", "8")):
        states = {edges[s, ch] for s in states if (s, ch) in edges}
        assert states == set(map(int, subset))
    assert longest_by_dfa("abbb") == ((4, "A3"), ["S137", "247", "58", "68", "8"])
    text = "aaabbaac"
    pos = 0
    for start, expected, action, route in [
        (1, "aaabb", "A3", ["247", "7", "7", "8", "8"]),
        (6, "a", "A1", ["247", "7"]), (7, "a", "A1", ["247"]), (8, "", None, []),
    ]:
        (length, found), trace = longest_by_dfa(text[pos:])
        assert pos + 1 == start and text[pos:pos+length] == expected and found == action
        assert trace == ["S137", *route, None]
        pos += length
    cases = {
        "abbc": ((3, "A2"), ["S137", "247", "58", "68", None]),
        "aac": ((1, "A1"), ["S137", "247", "7", None]),
        "abbbc": ((4, "A3"), ["S137", "247", "58", "68", "8", None]),
        "aabbc": ((4, "A3"), ["S137", "247", "7", "8", "8", None]),
    }
    for text, expected in cases.items():
        assert longest_by_dfa(text) == expected
        assert longest_by_rules(text, LEX_PATTERNS) == expected[0]
    for length in range(7):
        for chars in product("abc", repeat=length):
            text = "".join(chars)
            assert longest_by_dfa(text)[0] == longest_by_rules(text, LEX_PATTERNS)
    keyword_rules = [("keyword", r"begin"), ("id", IDENTIFIER)]
    assert longest_by_rules("begin", keyword_rules) == (5, "keyword")
    assert longest_by_rules("begin3", keyword_rules) == (6, "id")

    # Example 4.8: all token attributes and both Mini tables, plus a toy illegal symbol.
    result = mini_tokenize("IF(x9<=60) x9:=x9+1#")
    assert result == (
        [(2, None), (30, None), (21, 10), (32, None), (22, 100), (31, None),
         (21, 10), (44, None), (21, 10), (34, None), (22, 104)],
        {"x9": 10}, {60: 100, 1: 104}, [],
    )
    assert mini_tokenize("x9@1#")[3] == [(2, "@")]
    assert mini_tokenize("x9#2")[0] == [(21, 10)]
    print("CMP-04 verified: attributes, lookahead, p.17 and p.27 automata, Mini token stream")


if __name__ == "__main__":
    main()
