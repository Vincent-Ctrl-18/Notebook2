"""Recompute chapter 6 split scores, pruning decisions and regression fits."""

from collections import Counter

import numpy as np
from numpy.testing import assert_allclose


# Shopping columns: frequency, exact age, age band, income, student, credit, buy.
SHOP = np.array([
    [64, 18, 1, 3, 0, 1, 0], [64, 19, 1, 3, 0, 2, 0],
    [128, 25, 2, 3, 0, 1, 1], [60, 45, 3, 2, 0, 1, 1],
    [64, 50, 3, 1, 1, 1, 1], [64, 55, 3, 1, 1, 2, 0],
    [64, 28, 2, 1, 1, 2, 1], [128, 20, 1, 2, 0, 1, 0],
    [64, 21, 1, 1, 1, 1, 1], [132, 55, 3, 2, 1, 1, 1],
    [64, 22, 1, 2, 1, 2, 1], [32, 32, 2, 2, 0, 2, 1],
    [32, 35, 2, 3, 1, 1, 1], [63, 60, 3, 2, 0, 2, 0],
    [1, 65, 3, 2, 0, 2, 1],
])
# Loan columns: A1, A2, A3, A4, approve; work and house use 1=yes, 2=no.
LOAN = np.array([
    [1, 2, 2, 3, 0], [1, 2, 2, 2, 0], [1, 1, 2, 2, 1],
    [1, 1, 1, 3, 1], [1, 2, 2, 3, 0], [2, 2, 2, 3, 0],
    [2, 2, 2, 2, 0], [2, 1, 1, 2, 1], [2, 2, 1, 1, 1],
    [2, 2, 1, 1, 1], [3, 2, 1, 1, 1], [3, 2, 1, 2, 1],
    [3, 1, 2, 2, 1], [3, 1, 2, 1, 1], [3, 2, 2, 3, 0],
])


def entropy(counts):
    counts = np.asarray(counts)
    positive = counts[counts > 0]
    p = positive / positive.sum()
    return -np.sum(p * np.log2(p))


def gini(counts):
    counts = np.asarray(counts)
    return 1 - np.sum((counts / counts.sum()) ** 2)


def counts(labels, weights):
    return np.bincount(labels, weights=weights, minlength=2)[::-1]


def split_score(labels, weights, groups, impurity):
    branches = [counts(labels[groups == branch], weights[groups == branch])
                for branch in np.unique(groups)]
    sizes = np.array([branch.sum() for branch in branches])
    loss = sum(size * impurity(branch) for size, branch in zip(sizes, branches))
    return loss / sizes.sum(), entropy(sizes), branches


def id3(rows, attributes):
    labels = rows[:, -1]
    if len(np.unique(labels)) == 1 or not attributes:
        return Counter(labels).most_common(1)[0][0]
    weights = np.ones(len(rows))
    chosen = min(attributes, key=lambda a: split_score(
        labels, weights, rows[:, a], entropy)[0])
    children = {value: id3(rows[rows[:, chosen] == value],
                           [a for a in attributes if a != chosen])
                for value in np.unique(rows[:, chosen])}
    return chosen, children


def predict_id3(tree, row):
    while isinstance(tree, tuple):
        attribute, children = tree
        tree = children[row[attribute]]
    return tree


def regression_splits(x, y):
    thresholds = (x[:-1] + x[1:]) / 2
    fits = []
    for threshold in thresholds:
        left, right = y[x <= threshold], y[x > threshold]
        mean_left, mean_right = left.mean(), right.mean()
        sse = np.sum((left - mean_left)**2) + np.sum((right - mean_right)**2)
        fits.append((threshold, mean_left, mean_right, sse))
    return np.array(fits)


def main():
    weight, age, band, income, student, credit, buy = SHOP.T
    shop_entropy = entropy(counts(buy, weight))
    assert_allclose(counts(buy, weight), [641, 383])
    assert_allclose(shop_entropy, .95371136868)
    group_results = [split_score(buy, weight, values, entropy)
                     for values in (band, income, student, credit)]
    conds = np.array([row[0] for row in group_results])
    assert_allclose(group_results[0][2], [[128, 256], [256, 0], [257, 127]])
    assert_allclose(group_results[2][2], [[221, 319], [420, 64]])
    assert_allclose(shop_entropy - conds, [.2659743, .017596, .1726117, .0453418], atol=5e-7)
    assert np.argmin(conds) == 0
    young = band == 1
    assert_allclose(split_score(buy[young], weight[young], student[young], entropy)[2],
                    [[0, 256], [128, 0]])
    old = band == 3
    assert_allclose(split_score(buy[old], weight[old], credit[old], entropy)[2],
                    [[256, 0], [1, 127]])
    old_excellent = old & (credit == 2)
    assert_allclose(split_score(buy[old_excellent], weight[old_excellent],
                               student[old_excellent], entropy)[2], [[1, 63], [0, 64]])
    assert_allclose([127/128, 257/384, 383/384], [.9921875, .66927083, .99739583])

    # Figure 6.1: the same four validation records score differently when
    # the pre-pruning test has only a one-level candidate to evaluate.
    age_partition = np.array([0, 0, 1, 1])
    second_split = np.array([0, 1, 0, 1])
    validation_labels = np.array([0, 1, 1, 0])
    deeper_predictions = age_partition != second_split
    assert np.count_nonzero(validation_labels == 0) == 2
    for a in (0, 1):
        branch = age_partition == a
        assert np.count_nonzero(validation_labels[branch] == 0) == 1
        assert np.count_nonzero(deeper_predictions[branch] == validation_labels[branch]) == 2
    assert np.count_nonzero(deeper_predictions == validation_labels) == 4

    labels = LOAN[:, -1]
    unit = np.ones(len(labels))
    loan_entropy = entropy(counts(labels, unit))
    results = [split_score(labels, unit, LOAN[:, a], entropy) for a in range(4)]
    gains = loan_entropy - np.array([row[0] for row in results])
    ratios = gains / np.array([row[1] for row in results])
    assert_allclose(loan_entropy, .97095059)
    assert_allclose(gains, [.0830075, .3236502, .4199731, .3629896], atol=5e-7)
    assert_allclose(ratios, [.0523719, .3524465, .4325381, .2318539], atol=1e-6)
    qualified = np.flatnonzero(gains > gains.mean())
    assert qualified.tolist() == [1, 2, 3]
    assert qualified[np.argmax(ratios[qualified])] == 2
    for result, groups in zip(results, (
        [[2, 3], [3, 2], [4, 1]], [[5, 0], [4, 6]],
        [[6, 0], [3, 6]], [[4, 0], [4, 2], [1, 4]],
    )):
        assert_allclose(result[2], groups)
    no_house = LOAN[LOAN[:, 2] == 2]
    target = no_house[:, -1]
    unit_subset = np.ones(len(target))
    subset_h = entropy(counts(target, unit_subset))
    subset_gains = [subset_h - split_score(target, unit_subset, no_house[:, a], entropy)[0]
                    for a in (0, 1, 3)]
    assert_allclose(subset_gains, [.2516292, .9182958, .4738514], atol=5e-7)
    tree = id3(LOAN, list(range(4)))
    assert tree == (2, {1: 1, 2: (1, {1: 1, 2: 0})})
    assert_allclose([predict_id3(tree, row) for row in LOAN], labels)
    candidates = [(0, 1), (0, 2), (0, 3), (1, 1), (2, 1), (3, 1), (3, 2), (3, 3)]
    scores = [split_score(labels, unit, LOAN[:, a] == v, gini)[0] for a, v in candidates]
    assert_allclose(scores, [.44, .48, .44, .32, .2666666667, .36363636, .47407407, .32])
    assert candidates[np.argmin(scores)] == (2, 1)
    assert split_score(target, unit_subset, no_house[:, 1] == 1, gini)[0] == 0

    ordered = np.sort(age)
    thresholds = (ordered[:-1] + ordered[1:]) / 2
    split_gains = np.array([shop_entropy - split_score(buy, weight, age <= t, entropy)[0]
                            for t in thresholds])
    assert_allclose(thresholds, [18.5, 19.5, 20.5, 21.5, 23.5, 26.5, 30, 33.5, 40,
                                 47.5, 52.5, 55, 57.5, 62.5])
    assert thresholds[np.argmax(split_gains)] == 20.5
    assert_allclose(split_gains[11], split_gains[12])
    assert_allclose(split_gains, [.093789, .199776, .468469, .259958, .160105,
                                 .049627, .019915, .010072, .003491, .000458,
                                 .013473, .085552, .085552, .000660], atol=5e-7)
    assert_allclose(split_score(buy, weight, age > 20.5, entropy)[2], [[0, 256], [641, 127]])
    # The question combines the two age-55 records, but the threshold table
    # lists both original rows. They must still describe the same population.
    assert [counts(buy[age == a], weight[age == a]).tolist() for a in sorted(set(age))] == [
        [0, 64], [0, 64], [0, 128], [64, 0], [64, 0], [128, 0], [64, 0],
        [32, 0], [32, 0], [60, 0], [64, 0], [132, 64], [0, 63], [1, 0],
    ]
    assert round(split_score(buy, weight, age > 20.5, entropy)[0], 6) == 0.485243
    known = np.ones(len(SHOP), dtype=bool)
    known[[0, 3, 6]] = False
    available_counts = counts(buy[known], weight[known])
    available_cond, _, branches = split_score(buy[known], weight[known], band[known], entropy)
    assert_allclose(available_counts, [517, 319])
    assert_allclose(branches, [[128, 192], [192, 0], [197, 127]])
    available_gain = entropy(available_counts) - available_cond
    assert_allclose(available_gain, .2130868, atol=5e-7)

    y = np.array([5.56, 5.70, 5.91, 6.40, 6.80, 7.05, 8.90, 8.70, 9.00, 9.05])
    x = np.arange(1, 11)
    fits = regression_splits(x, y)
    assert_allclose(fits[:, -1], [15.7230889, 12.0833875, 8.3656381, 5.775475,
                                  3.91132, 1.9300083, 8.0098095, 11.7354, 15.7386])
    assert_allclose(fits[np.argmin(fits[:, -1])], [6.5, 6.23666667, 8.9125, 1.93000833])
    fits_left = regression_splits(x[:6], y[:6])
    assert_allclose(fits_left[:, -1], [1.30868, .754, .27706667, .436725, 1.06432])
    assert_allclose(fits_left[np.argmin(fits_left[:, -1])], [3.5, 5.72333333, 6.75, .27706667])
    predicted = np.select([x <= 3.5, x <= 6.5], [y[:3].mean(), y[3:6].mean()],
                          default=y[6:].mean())
    assert_allclose(np.sum((predicted - y)**2), .3489416667)

    # Self-test values, including impurity, miniature gain and complexity tie.
    assert_allclose([entropy([4, 4]), gini([4, 4]), entropy([8, 0]), gini([8, 0])],
                    [1, .5, 0, 0])
    assert_allclose([entropy([1, 3])/2, gini([1, 3]), 1/4],
                    [.40563906, .375, .25])
    assert_allclose(np.array([3, 5]) / 8, [.375, .625])
    assert [(8 + a, 2*a) for a in (2, 8, 10)] == [(10, 4), (16, 16), (18, 20)]
    assert_allclose(available_gain * 836 / 1024, .173966, atol=5e-6)
    assert_allclose(predicted[[1, 4, 7]], [5.72333333, 6.75, 8.9125])

    print("Shopping gains:", shop_entropy - conds)
    print("Loan gain ratios and mean gain:", ratios, gains.mean())
    print("Continuous age gains:", split_gains)
    print("Missing age:", entropy(available_counts), available_cond,
          available_gain, available_gain * 836 / 1024)
    print("Chapter 6 tree verification passed.")


def check_reader_examples():
    for groups, gain, mistakes in [([[1, 0], [4, 5]], .10803155, 4),
                                    ([[4, 1], [1, 4]], .27807191, 2)]:
        cond = sum(sum(row)*entropy(row) for row in groups) / 10
        assert_allclose(1-cond, gain, atol=1e-7)
        assert sum(min(row) for row in groups) == mistakes
    assert_allclose(entropy([4, 5])/2, .4955, atol=.00005)
    def classify(length, width):
        return 0 if length <= 2.45 else (1 if width <= 1.75 else 2)
    assert [classify(4.8, 1.6), classify(4.8, 1.8), classify(2.4, 1.8)] == [1, 2, 0]
    assert [classify(2.45, 2), classify(4, 1.75), classify(4, 1.76)] == [0, 1, 2]
    assert round(4900/54, 2) == 90.74
    # Table 4.2, ordered by fruit number. Root ties are resolved as good.
    train = {1: (0, 1), 2: (0, 1), 3: (0, 1), 6: (1, 1), 7: (1, 1),
             10: (2, 0), 14: (0, 0), 15: (1, 0), 16: (2, 0), 17: (1, 0)}
    counts = np.zeros((3, 2), dtype=int)
    for navel, answer in train.values():
        counts[navel, 1-answer] += 1
    assert counts.tolist() == [[3, 1], [2, 2], [0, 2]]
    labels = {4: 1, 5: 1, 8: 1, 9: 0, 11: 0, 12: 0, 13: 0}
    root = {i: 1 for i in labels}
    stump = {**root, 11: 0, 12: 0}
    by_color = {**stump, 5: 0}
    full = {**by_color, 8: 0}
    def correct(tree):
        return sum(tree[i] == truth for i, truth in labels.items())
    assert list(map(correct, [root, stump, by_color, full])) == [3, 5, 4, 3]
    assert list(map(correct, [full, by_color, by_color, stump, stump, root])) == [3, 4, 4, 5, 5, 3]
    assert [round(100*k/7, 1) for k in (3, 4, 5)] == [42.9, 57.1, 71.4]
    known = np.array([5., 3.])
    assert_allclose(known+2*known/known.sum(), [6.25, 3.75])


def check_chapter_variants():
    p = np.array([.8, .2])
    info = -np.log(p) / np.log(2)
    assert_allclose(info, [.3219, 2.3219], atol=5e-5)
    assert_allclose(p*info, [.2575, .4644], atol=5e-5)
    for branches, expected in [([(4, 1), (1, 4)], .2781), ([(3, 0), (2, 5)], .3958)]:
        assert sum(min(b) for b in branches) == 2
        child_entropy = sum(sum(b)*entropy(b) for b in branches)/10
        assert_allclose(entropy([5, 5]) - child_entropy, expected, atol=5e-5)
    assert entropy([5, 5]) == 1 and entropy([10, 0]) == 0
    y = np.array([0., 0., 0., 0., 2., 4.])
    for i, means, sse, sum_mse in [(4, [0, 3], [0, 2], 1), (5, [.4, 4], [3.2, 0], .64)]:
        groups = [y[:i], y[i:]]
        assert_allclose([np.mean(g) for g in groups], means)
        assert_allclose([np.sum((g-np.mean(g))**2) for g in groups], sse)
        assert_allclose(sum(np.var(g) for g in groups), sum_mse)


if __name__ == "__main__":
    check_chapter_variants()
    check_reader_examples()
    main()
