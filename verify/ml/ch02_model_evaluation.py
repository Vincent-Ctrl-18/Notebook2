"""Recalculate the model evaluation examples and their intermediate values."""

from itertools import product
from math import exp, isclose, log, sqrt

import numpy as np
from scipy.optimize import linprog
from scipy.stats import chi2, t
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import auc, confusion_matrix, roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier


SCORES = np.array([0.77, 0.65, 0.56, 0.56, 0.50, 0.30, 0.20, 0.15])
LABELS = np.array([1, 0, 1, 0, 1, 1, 0, 0])


def binary_counts(truth, predicted):
    tp = int(np.sum((truth == 1) & (predicted == 1)))
    fp = int(np.sum((truth == 0) & (predicted == 1)))
    tn = int(np.sum((truth == 0) & (predicted == 0)))
    fn = int(np.sum((truth == 1) & (predicted == 0)))
    return tp, fp, tn, fn


def roc_steps(scores, truth):
    points = []
    for threshold in [float("inf"), *sorted(set(scores), reverse=True)]:
        tp, fp, tn, fn = binary_counts(truth, scores >= threshold)
        points.append((threshold, tp, fp, tn, fn, fp / (fp + tn), tp / (tp + fn)))
    return points


def check_neighbors_and_bias():
    assert [np.linalg.norm([1, 2], ord=order) for order in (1, 2, np.inf)] == [3, sqrt(5), 2]
    points = np.array([[1, -1], [2, 1], [-3, 0], [0, 4], [-4, 2], [-2, 5], [-6, 0]])
    classes = np.array([1, 1, 0, 0, 0, 1, 0])
    squared = (points ** 2).sum(axis=1)
    order = squared.argsort()
    assert squared[order].tolist() == [2, 5, 9, 16, 20, 29, 36]
    assert [int(classes[order[:k]].sum()) for k in (1, 3, 5)] == [1, 2, 2]
    assert int(classes[order[1:4]].sum()) == 1
    squared[2] = 1
    moved = squared.argsort()
    assert classes[moved[0]] == 0 and classes[moved[:3]].sum() == 2

    # Counting affine line separations independent of the geometric drawing.
    for coordinates, expected in (
        ([(0, 0), (1, 0), (0, 1)], 8),
        ([(0, 0), (1, 0), (2, 0)], 6),
        ([(0, 0), (1, 0), (1, 1), (0, 1)], 14),
    ):
        design = np.column_stack([np.ones(len(coordinates)), coordinates])
        achievable = 0
        for labels in product((-1, 1), repeat=len(coordinates)):
            feasible = linprog(
                np.zeros(3), A_ub=-design * np.array(labels)[:, None],
                b_ub=-np.ones(len(coordinates)), bounds=[(None, None)] * 3, method="highs",
            )
            achievable += int(feasible.success)
        assert achievable == expected

    estimates = np.array([1, 3, 5])
    truth = 2
    observed = np.array([1, 3])
    assert estimates.mean() == 3 and isclose(estimates.var(), 8 / 3)
    assert (estimates.mean() - truth) ** 2 == 1 and observed.var() == 1
    assert isclose(np.mean((estimates - truth) ** 2), 11 / 3)
    assert isclose(np.mean((estimates[:, None] - observed[None, :]) ** 2), 14 / 3)

    sample = load_breast_cancer()
    train, test, y_train, y_test = train_test_split(sample.data, sample.target,
                                                    stratify=sample.target, random_state=66)
    assert (len(train), len(test)) == (426, 143)
    for k, correct_train, correct_test in [(1, 426, 129), (3, 408, 132), (6, 403, 134), (10, 400, 131)]:
        model = KNeighborsClassifier(n_neighbors=k).fit(train, y_train)
        assert (model.predict(train) == y_train).sum() == correct_train
        assert (model.predict(test) == y_test).sum() == correct_test


def check_validation():
    labels = np.tile([1, 1, 0, 0], 3)
    held_out = set()
    for train, valid in StratifiedKFold(3).split(np.zeros((12, 1)), labels):
        assert len(train) == 8 and len(valid) == 4 and labels[valid].sum() == 2
        assert not set(train).intersection(valid) and not held_out.intersection(valid)
        held_out.update(valid)
    assert held_out == set(range(12))
    scores = np.array([0.5, 0.75, 1.0])
    assert scores.mean() == 0.75 and isclose(scores.std(), sqrt(1 / 24))
    assert scores.std(ddof=1) == 0.25
    assert set("ABCD") - set("AACD") == {"B"}
    no_b = sum("B" not in sequence for sequence in product("ABCD", repeat=4))
    assert no_b / 4 ** 4 == (3 / 4) ** 4 == 81 / 256
    assert isclose((1 - 1 / 100_000) ** 100_000, exp(-1), rel_tol=1e-5)


def check_metrics():
    slide = np.array([
        [398, 1, 1, 2, 16], [0, 233, 0, 2, 1], [1, 0, 188, 0, 1],
        [0, 3, 0, 165, 1], [10, 1, 0, 0, 226],
    ])
    assert slide.sum() == 1250 and np.trace(slide) == 1210
    assert np.trace(slide) / slide.sum() == 0.968
    true = [1, 1, 2, 2, 3]
    pred = [1, 2, 2, 3, 3]
    np.testing.assert_array_equal(confusion_matrix(true, pred, labels=[1, 2, 3]),
                                  [[1, 1, 0], [0, 1, 1], [0, 0, 1]])

    points = roc_steps(SCORES, LABELS)
    assert [row[1:5] for row in points] == [
        (0, 0, 4, 4), (1, 0, 4, 3), (1, 1, 3, 3), (2, 2, 2, 2),
        (3, 2, 2, 1), (4, 2, 2, 0), (4, 3, 1, 0), (4, 4, 0, 0),
    ]
    fpr, tpr, thresholds = roc_curve(LABELS, SCORES, drop_intermediate=False)
    np.testing.assert_allclose([(row[5], row[6]) for row in points], np.column_stack([fpr, tpr]))
    np.testing.assert_allclose([row[0] for row in points], thresholds)
    assert auc(fpr, tpr) == roc_auc_score(LABELS, SCORES) == 0.65625
    areas = np.diff(fpr) * (tpr[:-1] + tpr[1:]) / 2
    np.testing.assert_allclose(areas, [0, 1 / 16, 3 / 32, 0, 0, 1 / 4, 1 / 4])

    tp, fp, tn, fn = binary_counts(LABELS, SCORES >= 0.50)
    p, r = tp / (tp + fp), tp / (tp + fn)
    specificity = tn / (tn + fp)
    assert (p, r, specificity, (tp + tn) / len(LABELS)) == (0.6, 0.75, 0.5, 0.625)
    assert isclose(2 * p * r / (p + r), 2 / 3)
    assert isclose(3 * p * r / (2 * p + r), 9 / 13)
    assert binary_counts(LABELS, SCORES >= 0.56) == (2, 2, 2, 2)
    assert (SCORES >= 0.56).sum() == LABELS.sum() == 4


def check_regression_and_tests():
    x, y = np.array([0, 1, 2]), np.array([1, 3, 2])
    design = np.column_stack([np.ones(len(x)), x])
    intercept, slope = np.linalg.lstsq(design, y, rcond=None)[0]
    np.testing.assert_allclose([intercept, slope], [1.5, 0.5])
    pred = intercept + slope * x
    errors = y - pred
    np.testing.assert_allclose(errors, [-0.5, 1, -0.5])
    assert isclose(np.abs(errors).mean(), 2 / 3) and isclose(np.mean(errors ** 2), 0.5)
    assert isclose(sqrt(np.mean(errors ** 2)), sqrt(0.5))
    sse, ssr, sst = (errors ** 2).sum(), ((pred - y.mean()) ** 2).sum(), ((y - y.mean()) ** 2).sum()
    np.testing.assert_allclose([sse, ssr, sst, 1 - sse / sst], [1.5, 0.5, 2, 0.25])
    assert isclose(float(errors @ (pred - y.mean())), 0, abs_tol=1e-12)
    assert 1 - 6 / 4 == -0.5
    step = 1e-5
    numerical_derivative = ((2 + step - 3) ** 2 - (2 - step - 3) ** 2) / (2 * step)
    assert isclose(numerical_derivative, -2) and isclose(numerical_derivative / 2, -1)

    for probabilities, expected in (([0.9, 0.2, 0.7], 0.22839300363692283),
                                    ([0.6, 0.4, 0.55], 0.539829424427044)):
        observed = [1, 0, 1]
        assert all((p >= .5) == y for p, y in zip(probabilities, observed, strict=True))
        loss = -sum(log(p if y else 1 - p) for p, y in zip(probabilities, observed, strict=True)) / len(observed)
        assert isclose(loss, expected, rel_tol=1e-6)

    estimates = np.array([0.11, 0.14, 0.10, 0.13, 0.12])
    stat = sqrt(len(estimates)) * (estimates.mean() - 0.10) / estimates.std(ddof=1)
    assert isclose(estimates.mean(), 0.12) and isclose(estimates.var(ddof=1), 0.00025)
    assert isclose(stat, sqrt(8)) and stat > t.ppf(0.975, df=4)
    discordant = (12, 3)
    statistic = (abs(discordant[0] - discordant[1]) - 1) ** 2 / sum(discordant)
    assert statistic == 64 / 15 and statistic > chi2.ppf(0.95, df=1)


def check_reader_examples():
    # Ten matching folds for three candidates, then one full fit.
    fold = np.arange(10)
    train = [np.delete(fold, i) for i in fold[::-1]]
    assert sum(9 in row for row in train) == 9
    assert len(train) * 3 + 1 == 31
    values = np.array([1, 3, 20])
    centers = np.array([np.delete(values, i).mean() for i in range(3)])
    np.testing.assert_allclose(centers, [11.5, 10.5, 2])
    np.testing.assert_allclose(values - centers, [-10.5, -7.5, 18])
    assert values[-1] - values.mean() == 12
    p, r = 3/5, 3/4
    for b, expected in [(2, 9/13), (4, 5/7)]:
        assert isclose((1 + b) * p * r / (b * p + r), expected)
    scores = np.array([77, 65, 56, 56, 50, 30, 20, 15])
    bad = np.array([1, 0, 1, 0, 1, 1, 0, 0], dtype=bool)
    selected = scores[None, :] >= np.arange(101)[:, None]
    counts = selected.sum(axis=1)
    detected = (selected & bad).sum(axis=1)
    assert not any(counts == 3)
    assert max(detected[counts <= 3]) == 1
    np.testing.assert_array_equal(counts[[77,65,56]], [1,2,4])
    np.testing.assert_array_equal(detected[[77,65,56]], [1,1,2])
    np.testing.assert_allclose(detected[[77,65]] / counts[[77,65]], [1,1/2])
    np.testing.assert_allclose(detected[[77,65]] / bad.sum(), [1/4,1/4])


def check_chapter_variants():
    gaps = np.abs(np.array([.02, .06]) - .09)
    np.testing.assert_allclose(gaps, [.07, .03])
    assert (gaps > .05).tolist() == [True, False]
    pred, prob = np.array([1, 5]), np.array([.75, .25])
    mean = pred @ prob
    assert mean == 2 and (pred - mean) @ prob == 0 and (pred-mean)**2 @ prob == 3
    assert isclose(sqrt((pred-mean)**2 @ prob), sqrt(3))
    train = np.array([1, 3])
    assert train.mean() == 2 and train.std() == 1
    np.testing.assert_allclose((np.array([1, 3, 20])-train.mean())/train.std(), [-1, 1, 18])
    paired = np.array([[1., 1.], [3., 3.]])
    a, noise = (paired - 2).T
    assert a.mean() == noise.mean() == 0
    assert a.var() == noise.var() == (a*noise).mean() == 1
    assert ((a-noise)**2).mean() == 0 and (-2*a*noise).mean() == -2
    new = SCORES.copy()
    new[3] = .55
    assert [r[1:3] for r in roc_steps(new, LABELS)[2:5]] == [(1, 1), (2, 1), (2, 2)]
    for level, count in [(.55, 4), (.555, 3), (.56, 3), (.561, 2)]:
        assert np.count_nonzero(new >= level) == count
    tp, fp, tn, fn = binary_counts(LABELS, new >= .56)
    assert tp/(tp+fp) == 2/3 and tp/(tp+fn) == 2/4
    assert roc_auc_score(LABELS, new) == 22/32 == roc_auc_score(LABELS, SCORES) + 1/32


if __name__ == "__main__":
    check_chapter_variants()
    check_reader_examples()
    check_neighbors_and_bias()
    check_validation()
    check_metrics()
    check_regression_and_tests()
    print("ML-02 checks passed: distance, bias/variance, validation, ROC/AUC and regression")
