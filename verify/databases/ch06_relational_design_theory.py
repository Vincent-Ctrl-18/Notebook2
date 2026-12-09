"""Recompute the chapter's closures, keys, covers, and decompositions."""

from collections import defaultdict
from itertools import combinations
from pathlib import Path
import re


def subsets(attributes):
    ordered = sorted(attributes)
    return (frozenset(group) for size in range(len(ordered) + 1) for group in combinations(ordered, size))


def fds(*rules):
    return [(frozenset(left), frozenset(right)) for left, right in (rule.split(">") for rule in rules)]


def singleton(dependencies):
    return list(dict.fromkeys((left, frozenset({attribute}))
                              for left, right in dependencies for attribute in sorted(right)
                              if attribute not in left))


def closure_steps(seed, dependencies):
    result = frozenset(seed)
    history = [(None, result)]
    while True:
        previous = result
        for left, right in dependencies:
            if left <= result and not right <= result:
                result = result | right
                history.append(((left, right), result))
        if previous == result:
            return history


def closure(seed, dependencies):
    return closure_steps(seed, dependencies)[-1][1]


def keys(universe, dependencies):
    universe = frozenset(universe)
    dependencies = singleton(dependencies)
    left = frozenset().union(*(lhs for lhs, _ in dependencies))
    right = frozenset().union(*(rhs for _, rhs in dependencies))
    mandatory = universe - right
    answers = set()
    for extra in subsets(left & right):
        candidate = mandatory | extra
        if not any(key <= candidate for key in answers) and closure(candidate, dependencies) == universe:
            answers.add(candidate)
    return answers


def project(universe, dependencies):
    universe = frozenset(universe)
    return [(left, frozenset({attribute})) for left in subsets(universe)
            for attribute in sorted((closure(left, dependencies) & universe) - left)]


def highest_nf(universe, dependencies):
    universe = frozenset(universe)
    candidates = keys(universe, dependencies)
    prime = frozenset().union(*candidates)
    nonprime = universe - prime
    if any(closure(group, dependencies) & nonprime
           for key in candidates for group in subsets(key) if group < key):
        return "1NF"

    violations = [(left, right) for left, right in project(universe, dependencies)
                  if (closure(left, dependencies) & universe) != universe]
    if any(right <= nonprime for left, right in violations):
        return "2NF"
    return "3NF" if violations else "BCNF"


def implies(source, target):
    return all(right <= closure(left, source) for left, right in target)


def equivalent(first, second):
    return implies(first, second) and implies(second, first)


def minimal_cover(dependencies):
    current = singleton(dependencies)
    for index, (left, right) in enumerate(current):
        for attribute in sorted(left, reverse=True):
            shorter = left - {attribute}
            if right <= closure(shorter, current):
                left = shorter
                current[index] = (left, right)
    for dependency in list(current):
        remaining = current.copy()
        remaining.remove(dependency)
        if implies(remaining, [dependency]):
            current = remaining
    return current


def is_minimal(dependencies):
    return all(
        len(right) == 1
        and not right <= closure(left, dependencies[:index] + dependencies[index + 1 :])
        and all(not right <= closure(left - {attribute}, dependencies) for attribute in left)
        for index, (left, right) in enumerate(dependencies)
    )


def chase(universe, decomposition, dependencies):
    """Use 0 for a_j and i for b_ij in column j."""
    attributes = tuple(universe)
    table = [[0 if attribute in part else row for attribute in attributes]
             for row, part in enumerate(decomposition, 1)]
    history = [(None, tuple(map(tuple, table)))]
    while True:
        previous = tuple(map(tuple, table))
        for left, right in dependencies:
            left_columns = [attributes.index(attribute) for attribute in sorted(left)]
            groups = defaultdict(list)
            for row, cells in enumerate(table):
                groups[tuple(cells[column] for column in left_columns)].append(row)
            for rows in groups.values():
                for attribute in sorted(right):
                    column = attributes.index(attribute)
                    symbols = {table[row][column] for row in rows}
                    best = min(symbols)
                    for cells in table:
                        if cells[column] in symbols:
                            cells[column] = best
            snapshot = tuple(map(tuple, table))
            if snapshot != history[-1][1]:
                history.append(((left, right), snapshot))
        if previous == tuple(map(tuple, table)):
            return history


def lossless(universe, decomposition, dependencies):
    assert set().union(*map(set, decomposition)) == set(universe)
    return any(not any(row) for row in chase(universe, decomposition, dependencies)[-1][1])


def preserves(decomposition, dependencies):
    return implies([dep for part in decomposition for dep in project(part, dependencies)], dependencies)


def synthesize(universe, dependencies, chosen_key):
    universe = frozenset(universe)
    cover = minimal_cover(dependencies)
    if any(left | right == universe for left, right in cover):
        return {universe}
    grouped = defaultdict(set)
    for left, right in cover:
        grouped[left].update(right)
    decomposition = {left | right for left, right in grouped.items()}
    assert chosen_key in keys(universe, cover)
    if not any(chosen_key <= part for part in decomposition):
        decomposition.add(chosen_key)
    return {part for part in decomposition if not any(part < other for other in decomposition)}


def bcnf_steps(universe, dependencies, splits):
    decomposition = {frozenset(universe)}
    for schema, rule in splits:
        schema = frozenset(schema)
        (left, right), = fds(rule)
        assert schema in decomposition and len(right) == 1
        assert right <= closure(left, dependencies) and not right <= left
        assert not schema <= closure(left, dependencies)
        pair = left | right, schema - right
        assert lossless(sorted(schema), pair, project(schema, dependencies))
        decomposition.remove(schema)
        decomposition.update(pair)
    assert all(highest_nf(part, project(part, dependencies)) == "BCNF" for part in decomposition)
    return decomposition


def fd_holds(rows, left, right):
    return all(
        any(first[column] != second[column] for column in left)
        or all(first[column] == second[column] for column in right)
        for first, second in combinations(rows, 2)
    )


def test_examples():
    # p.9 excerpt, columns SNO, CNO, TNO, ADDRESS.
    grades = [
        ("S1", "C1", "T1", "A1"),
        ("S2", "C3", "T3", "A2"),
        ("S3", "C3", "T3", "A2"),
        ("S4", "C3", "T3", "A1"),
        ("S4", "C4", "T1", "A1"),
    ]
    assert fd_holds(grades, [1], [2])
    assert not fd_holds(grades, [2], [3])
    assert {row[3] for row in grades if row[2] == "T3"} == {"A1", "A2"}

    # p.13 / p.17, columns A, B, C, D.
    records = [(1, 1, 1, d) for d in (1, 2, 3, 4)] + [
        (2, 2, 5, 1), (2, 2, 5, 2), (3, 3, 4, 2), (4, 4, 2, 2), (5, 4, 2, 4), (6, 5, 2, 5),
    ]
    assert fd_holds(records, [0], [1, 2]) and not fd_holds(records, [0], [3])
    assert fd_holds(records, [1], [2]) and not fd_holds(records, [1], [0])
    assert fd_holds(records, [1, 3], [0]) and not fd_holds(records, [3], [0])

    # SNO=S, SNAME=N, CLASS=L, CNO=C, TNO=T, TNAME=M, TAGE=G, ADDRESS=A, GRADE=D.
    students = fds("S>NL", "C>T", "T>MGA", "SC>D")
    assert keys("SNLCTMGAD", students) == {frozenset("SC")}
    assert closure("C", students) == set("CTMGA")
    assert "D" not in closure("S", students) and "D" not in closure("C", students)
    assert highest_nf("SNLCTMGAD", students) == "1NF"
    for part in ("SNL", "SCD", "CT", "TMGA"):
        assert highest_nf(part, project(part, students)) == "BCNF"
    assert highest_nf("CTMGA", project("CTMGA", students)) == "2NF"
    assert keys("SCD", project("SCD", students)) == {frozenset("SC")}

    # p.21, minimal identifiers in the displayed instance and keys when guaranteed.
    records = [("a1", "d1", "e2"), ("a2", "d6", "e2"), ("a3", "d4", "e3"), ("a4", "d4", "e4")]
    identifiers = []
    for columns in subsets(range(3)):
        if not any(existing <= columns for existing in identifiers) and fd_holds(records, columns, range(3)):
            identifiers.append(columns)
    assert identifiers == [frozenset({0}), frozenset({1, 2})]
    assert keys("ADE", fds("A>DE", "DE>A")) == {frozenset("A"), frozenset("DE")}

    teacher = fds("T>C", "SC>T")
    assert keys("SCT", teacher) == set(map(frozenset, ("SC", "ST")))
    assert highest_nf("SCT", teacher) == "3NF"
    assert not lossless("SCT", ("SC", "CT"), teacher)
    assert lossless("SCT", ("ST", "TC"), teacher)
    assert not preserves(("ST", "TC"), teacher)
    rows = {("s1", "c", "t1"), ("s2", "c", "t2")}
    spurious_join = {(s, c, t) for s, c in {(s, c) for s, c, _ in rows}
                     for cc, t in {(c, t) for _, c, t in rows} if c == cc}
    assert spurious_join - rows == {("s1", "c", "t2"), ("s2", "c", "t1")}

    departments = fds("SC>G", "C>T", "T>D")
    assert keys("SCGTD", departments) == {frozenset("SC")}
    assert highest_nf("SCGTD", departments) == "1NF"
    assert closure("C", departments) == set("CTD") and closure("T", departments) == set("TD")
    assert "G" not in closure("S", departments) | closure("C", departments)
    assert lossless("SCGTD", ("SCG", "CT", "TD"), departments)
    assert preserves(("SCG", "CT", "TD"), departments)

    original = fds("A>B", "B>C")
    assert [closure(x, original) for x in "ABC"] == list(map(set, ("ABC", "BC", "C")))
    assert equivalent(original, fds("A>BC", "B>C"))
    assert closure("AD", original) == set("ABCD")
    example = fds("A>D", "AB>E", "BI>E", "CD>I", "E>C")
    ae_order = fds("A>D", "E>C", "CD>I", "AB>E", "BI>E")
    assert closure("AE", example) == set("ACDEI")
    assert [current for _, current in closure_steps("AE", ae_order)] == list(map(set, ("AE", "AED", "AEDC", "AEDCI")))
    proof = fds("AB>C", "C>A", "BC>D", "ACD>B", "D>EG", "BE>C", "CG>BD", "CE>AG")
    assert [closure(seed, proof) for seed in ("D", "BD", "B")] == list(map(set, ("DEG", "ABCDEG", "B")))
    assert closure("BD", fds("D>EG", "BE>C", "C>A")) == set("ABCDEG")
    assert "A" not in closure("D", proof)

    # Exercise 6.8a: classification, displayed closure traces, and exhaustive minimality.
    universe = frozenset("ABCDEF")
    original_key_rules = fds("AB>CD", "CD>B", "BD>E", "B>B")
    key_rules = singleton(original_key_rules)
    assert key_rules == fds("AB>C", "AB>D", "CD>B", "BD>E")
    left = frozenset().union(*(lhs for lhs, _ in key_rules))
    right = frozenset().union(*(rhs for _, rhs in key_rules))
    assert (left - right, right - left, left & right, universe - (left | right)) == (
        set("A"), set("E"), set("BCD"), set("F"),
    )
    assert [closure(seed, key_rules) for seed in ("AF", "ACF", "ADF")] == list(map(set, ("AF", "ACF", "ADF")))
    assert [current for _, current in closure_steps("ABF", key_rules)] == list(
        map(set, ("ABF", "ABCF", "ABCDF", "ABCDEF"))
    )
    assert [current for _, current in closure_steps("ACDF", key_rules)] == list(
        map(set, ("ACDF", "ABCDF", "ABCDEF"))
    )
    first_key, second_key = map(frozenset, ("ABF", "ACDF"))
    expected_keys = {first_key, second_key}
    assert all(first_key < frozenset(seed) for seed in ("ABCF", "ABDF", "ABCDF"))
    assert second_key < frozenset("ABCDF")
    assert keys(universe, original_key_rules) == expected_keys
    exhaustive = set()
    for subset in subsets(universe):
        result = closure(subset, original_key_rules)
        assert result == closure(subset, key_rules)
        if result == universe and all(closure(subset - {a}, original_key_rules) != universe for a in subset):
            exhaustive.add(subset)
    assert exhaustive == expected_keys

    examples = (
        ("ABCD", fds("A>B", "AC>D"), ("AC",), "1NF"),
        ("ABCD", fds("AB>C", "AC>D", "C>B"), ("AB", "AC"), "3NF"),
        ("ABCD", fds("AB>C", "C>D", "BD>A"), ("AB", "BC", "BD"), "3NF"),
        ("ABC", original, ("A",), "2NF"),
        ("ABCD", fds("AB>CD", "C>A", "D>B"), ("BC", "CD", "AD", "AB"), "3NF"),
        ("ABCD", fds("AB>CD", "C>AB"), ("AB", "C"), "BCNF"),
        ("ABCDE", fds("B>D", "DE>C", "EC>B"), ("ABE", "ACE", "ADE"), "3NF"),
    )
    for universe, dependencies, expected_keys, expected_nf in examples:
        assert keys(universe, dependencies) == set(map(frozenset, expected_keys))
        exhaustive = {subset for subset in subsets(universe)
                      if closure(subset, dependencies) == set(universe)
                      and all(closure(subset - {a}, dependencies) != set(universe) for a in subset)}
        assert exhaustive == keys(universe, dependencies)
        assert highest_nf(universe, dependencies) == expected_nf

    checks = (fds("A>D", "BD>C", "C>AD"), fds("AB>C", "B>A", "B>C"), fds("BC>D", "D>A", "A>D"))
    assert [is_minimal(group) for group in checks] == [False, False, True]
    covers = (
        (fds("B>C", "C>AB", "A>BC", "BC>A"), fds("C>B", "A>C", "B>A")),
        (fds("AB>D", "A>B", "D>BC", "C>B"), fds("A>D", "C>B", "D>C")),
        (fds("A>B", "B>C", "A>C", "B>A"), fds("A>B", "A>C", "B>A")),
        (fds("A>C", "C>A", "B>AC", "D>AC"), fds("A>C", "C>A", "B>A", "D>A")),
    )
    for source, reduced in covers:
        assert equivalent(source, reduced) and is_minimal(reduced)
        result = minimal_cover(source)
        assert equivalent(source, result) and is_minimal(result)
    assert equivalent(covers[2][0], fds("A>B", "B>C", "B>A"))
    assert set(minimal_cover(covers[0][0])) == set(covers[0][1])

    # p.89: student, class, department, society, and membership.
    for universe, dependencies, expected_keys in (
        ("SNBC", fds("S>NBC"), ("S",)),
        ("CMDHY", fds("C>MDHY", "DMY>C"), ("C", "DMY")),
        ("DNOHS", fds("D>NOHS"), ("D",)),
        ("NFTH", fds("N>FTH"), ("N",)),
        ("SNY", fds("SN>Y"), ("SN",)),
    ):
        assert keys(universe, dependencies) == set(map(frozenset, expected_keys))
        assert is_minimal(singleton(dependencies))
        assert highest_nf(universe, dependencies) == "BCNF"


def test_decompositions():
    # SNO=S, SD=D, MN=M.
    dependencies = fds("S>D", "D>M")
    for decomposition, expected in ((("S", "D", "M"), (False, False)),
                                    (("SD", "SM"), (True, False)),
                                    (("SD", "DM"), (True, True))):
        assert (lossless("SDM", decomposition, dependencies), preserves(decomposition, dependencies)) == expected
    assert lossless("ABC", ("AB", "AC"), fds("A>B", "A>C"))
    assert preserves(("AB", "AC"), fds("A>B", "A>C"))

    dependency = fds("A>B", "C>B")
    assert lossless("ABC", ("AB", "AC"), dependency) and not preserves(("AB", "AC"), dependency)
    assert not lossless("ABC", ("AB", "BC"), dependency) and preserves(("AB", "BC"), dependency)
    assert closure("B", dependency) == {"B"}

    # Example 6.14: the two projections preserve dependencies but join to extra rows.
    original = {("甲", 1, "红"), ("乙", 1, "蓝")}
    left = {(a, b) for a, b, _ in original}
    right = {(b, c) for _, b, c in original}
    joined = {(a, b, c) for a, b in left for shared, c in right if b == shared}
    assert fd_holds(original, (0,), (1,)) and fd_holds(original, (2,), (1,))
    assert original <= joined and joined - original == {("甲", 1, "蓝"), ("乙", 1, "红")}

    five = fds("A>C", "B>C", "C>D", "DE>C", "CE>A")
    history = chase("ABCDE", ("AD", "AB", "BE", "CDE", "AE"), five)
    chapter = (Path(__file__).resolve().parents[2] / "docs/databases/ch06-relational-design-theory.md").read_text(encoding="utf-8")
    figure = chapter.split('id="chase-tableau"', 1)[1].split("</figure>", 1)[0]
    subscript = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    expected_cells = [(f"a{col}" if row_number == 0 else f"b{row_number}{col}").translate(subscript)
                      for row in history[0][1] for col, row_number in enumerate(row, 1)]
    assert re.findall(r"<td>([^<]+)</td>", figure) == expected_cells
    ui_rules = re.findall(r"<option>([A-E]+) → ([A-E])</option>", figure)
    assert [(frozenset(left), frozenset(right)) for left, right in ui_rules] == five
    assert [state[2] for _, state in history[:6]] == [
        (3, 0, 3, 3, 0), (3, 0, 3, 3, 0), (3, 0, 1, 3, 0),
        (3, 0, 1, 0, 0), (3, 0, 0, 0, 0), (0, 0, 0, 0, 0),
    ]
    # After merging b_13 with a_3, its earlier occurrences change as well.
    assert [row[2] for row in history[4][1]] == [0, 0, 0, 0, 0]
    assert lossless("ABCDE", ("AD", "AB", "BE", "CDE", "AE"), five)

    functions = fds("E>I", "J>I", "I>G", "GH>I", "IH>E")
    mixed = fds("AB>C", "C>D", "CA>E", "E>A", "BD>A", "B>C")
    homework = fds("A>C", "C>A", "B>AC", "D>AC")
    for universe, F, key, expected in (
        ("EGHIJ", functions, "HJ", ("IJ", "GHI", "EHI", "HJ")),
        ("ABCDEG", mixed, "BG", ("CD", "ACE", "ABC", "BG")),
        ("ABCD", homework, "BD", ("AC", "BC", "CD", "BD")),
    ):
        ans = synthesize(universe, F, frozenset(key))
        assert ans == set(map(frozenset, expected))
        assert lossless(universe, ans, F) and preserves(ans, F)
        assert all(highest_nf(part, project(part, F)) in {"3NF", "BCNF"} for part in ans)
    assert synthesize("ABC", fds("AB>C"), frozenset("AB")) == {frozenset("ABC")}
    assert preserves(("AB", "AC"), fds("A>B", "B>A", "A>C"))

    case = fds("CS>G", "C>T", "TH>R", "HR>C", "HS>R")
    for universe, F, splits, expected in (
        ("CTHRSG", case, (("CTHRSG", "CS>G"), ("CTHRS", "C>T"), ("CHRS", "HR>C")),
         ("CSG", "CT", "HRC", "HRS")),
        ("ABCDEG", mixed, (("ABCDEG", "C>D"), ("ABCEG", "AC>E"), ("ACE", "E>A"),
                          ("ABCG", "B>A"), ("BCG", "B>C")), ("CD", "EA", "CE", "BA", "BC", "BG")),
        ("ABCD", homework, (("ABCD", "A>C"), ("ABD", "B>A")), ("AC", "AB", "BD")),
    ):
        ans = bcnf_steps(universe, F, splits)
        assert ans == set(map(frozenset, expected))
        assert lossless(universe, ans, F)
    assert not preserves(("AC", "AB", "BD"), homework)
    assert not preserves(("CSG", "CT", "HRC", "HRS"), case)
    assert not preserves(("CD", "EA", "CE", "BA", "BC", "BG"), mixed)
    assert "R" in closure("HC", case)
    alternate = bcnf_steps("ABCDEG", mixed, (
        ("ABCDEG", "E>A"), ("BCDEG", "C>D"), ("BCEG", "B>C"), ("BEG", "B>E"),
    ))
    assert alternate == set(map(frozenset, ("EA", "CD", "BC", "BE", "BG")))
    assert lossless("ABCDEG", alternate, mixed)


if __name__ == "__main__":
    test_examples()
    test_decompositions()
    print("DB-06 checks passed: closures, keys, normal forms, covers, chase, and decomposition")
