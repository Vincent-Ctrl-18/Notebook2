"""Recompute the written mock exam's scores and numerical answers."""

from math import isclose, log
from pathlib import Path
import re

import numpy as np
from sklearn.metrics import roc_auc_score

from ch02_model_evaluation import roc_steps
from ch05_support_vector_machines import dual


def check_scoring():
    root = Path(__file__).resolve().parents[2]
    path = root / "docs/ml/mock-exam.md"
    if not path.exists():
        path = root / "work/drafts/ml/mock-exam.md"
    text = path.read_text(encoding="utf-8")
    questions = list(re.finditer(r"^### (\d+)\..*?（(\d+) 分）$", text, re.M))
    assert [int(q[1]) for q in questions] == list(range(1, 18))
    totals = [int(q[2]) for q in questions]
    assert (sum(totals[:8]), sum(totals[8:12]), sum(totals[12:])) == (16, 20, 64)
    assert sum(totals) == 100
    ends = [question.start() for question in questions[1:]] + [len(text)]
    for question, end in zip(questions, ends, strict=True):
        body = text[question.end() : end]
        assert body.count('??? success "解答与评分"') == 1
        assert sum(map(int, re.findall(r"^    - (\d+) 分 · ", body, re.M))) == int(question[2]), question[1]


def sigmoid(value):
    return 1 / (1 + np.exp(-value))


def check_short_questions():
    assert np.dot((2, -1), (3, 4)) - 1 == 1
    assert sigmoid(0) == 0.5
    assert np.dot([1, .5], [2, 4]) == 4

    scores, labels = np.array([.9, .8, .7, .6]), np.array([1, 0, 1, 0])
    thresholds = roc_steps(scores, labels)
    np.testing.assert_allclose([row[-2:] for row in thresholds],
                               [[0, 0], [0, .5], [.5, .5], [.5, 1], [1, 1]])
    fpr, tpr = np.array([row[-2:] for row in thresholds]).T
    assert np.sum(np.diff(fpr) * (tpr[:-1] + tpr[1:]) / 2) == roc_auc_score(labels, scores) == .75
    _, tp, fp, tn, fn, *_ = thresholds[3]
    assert (tp, fp, tn, fn) == (2, 1, 1, 0)
    precision, recall = tp / (tp + fp), tp / (tp + fn)
    assert precision == 2 / 3 and recall == 1 and isclose(2 * precision * recall / (precision + recall), .8)

    x, labels = np.array([2., 0.]), np.array([1., 0.])
    design = np.column_stack((x, np.ones(len(x))))
    before = np.zeros(2)
    p = sigmoid(design @ before)
    np.testing.assert_allclose(p, [.5, .5])
    z = np.array([-1.2, .8])

    def per_sample_loss(logits):
        return np.logaddexp(0, logits) - labels * logits

    step = 1e-5
    slope = (per_sample_loss(z + step) - per_sample_loss(z - step)) / (2 * step)
    np.testing.assert_allclose(slope, sigmoid(z) - labels, atol=1e-9)
    np.testing.assert_allclose((p - labels) @ design / len(x), [-.5, 0])
    np.testing.assert_allclose(before - .2 * ((p - labels) @ design / len(x)), [.1, 0])
    assert -np.mean(labels * np.log(p) + (1 - labels) * np.log(1 - p)) == log(2)

    weights = np.full(3, 1 / 3)
    correct = np.array([1, 1, -1])
    error = weights[correct == -1].sum()
    alpha = .5 * np.log((1 - error) / error)
    assert error == 1 / 3 and isclose(alpha, log(2) / 2)
    correct_term = (1 - error) * np.exp(-alpha)
    wrong_term = error * np.exp(alpha)
    assert isclose(-correct_term + wrong_term, 0, abs_tol=1e-12)
    assert correct_term + wrong_term > 0
    updated = weights * np.exp(-alpha * correct)
    np.testing.assert_allclose(updated / updated.sum(), [.25, .25, .5])
    for continuation, expected_target, expected_update in (
        (4, 6.6, 4.3), (0, 3, 2.5),
    ):
        target = 3 + .9 * continuation
        assert isclose(target, expected_target)
        assert isclose(2 + .5 * (target - 2), expected_update)


def check_bayes_and_tree():
    features = np.array([[1, 1], [1, 0], [0, 1], [1, 0], [0, 0], [0, 0]])
    labels = np.array([1, 1, 1, 0, 0, 0])
    target = np.array([1, 1])
    priors, likelihoods = [], []
    for x in (1, 0):
        data = features[labels == x]
        priors.append((len(data) + 1) / (len(labels) + 2))
        likelihoods.append(((data == target).sum(axis=0) + 1) / (len(data) + 2))
    np.testing.assert_allclose(priors, [.5, .5])
    np.testing.assert_allclose(likelihoods, [[.6, .6], [.4, .2]])
    scores = np.array(priors) * np.prod(likelihoods, axis=1)
    np.testing.assert_allclose(scores, [9 / 50, 2 / 50])
    np.testing.assert_allclose(scores / scores.sum(), [9 / 11, 2 / 11])

    def entropy(probabilities):
        p = probabilities[probabilities > 0]
        return -sum(p * np.log2(p))

    baseline = entropy(np.bincount(labels) / len(labels))
    gains, ginis = [], []
    for feature in features.T:
        conditional_entropy = conditional_gini = 0
        for value in (1, 0):
            chosen = labels[feature == value]
            p = np.bincount(chosen, minlength=2) / len(chosen)
            weight = len(chosen) / len(labels)
            conditional_entropy += weight * entropy(p)
            conditional_gini += weight * (1 - p @ p)
        gains.append(baseline - conditional_entropy)
        ginis.append(conditional_gini)
    assert baseline == 1
    np.testing.assert_allclose(gains, [.08170416594551044, .4591479170272448])
    np.testing.assert_allclose(ginis, [4 / 9, 1 / 4])
    assert int(np.argmax(gains)) == int(np.argmin(ginis)) == 1


def check_svm_and_pca():
    points, labels = np.array([-2, -4, 2, 4]), np.array([-1, -1, 1, 1])
    alpha, objective = dual(np.outer(points, points), labels)
    np.testing.assert_allclose(alpha, [1 / 8, 0, 1 / 8, 0], atol=1e-8)
    w = (alpha * labels) @ points
    bias = labels[2] - w * points[2]
    np.testing.assert_allclose([w, bias, 1 / abs(w), 2 / abs(w)], [.5, 0, 2, 4], atol=1e-8)
    np.testing.assert_allclose(labels * (w * points + bias), [1, 2, 1, 2])
    assert isclose(w * -3 + bias, -1.5) and isclose(.5 * w * w, objective)

    original = np.array([[3, 1, 2, 2], [2, 2, 4, 0]])
    mean = original.mean(axis=1, keepdims=True)
    centered = original - mean
    np.testing.assert_allclose(mean.ravel(), [2, 2])
    np.testing.assert_allclose(centered, [[1, -1, 0, 0], [0, 0, 2, -2]])
    covariance = centered @ centered.T / centered.shape[1]
    np.testing.assert_allclose(covariance, [[.5, 0], [0, 2]])
    values, vectors = np.linalg.eigh(covariance)
    principal = vectors[:, -1] * np.sign(vectors[1, -1])
    np.testing.assert_allclose(values, [.5, 2])
    np.testing.assert_allclose(principal, [0, 1])
    assert values[-1] / values.sum() == .8
    reduced = principal @ centered
    np.testing.assert_allclose(reduced, [0, 0, 2, -2])
    rebuilt = principal * reduced[0] + mean.ravel()
    np.testing.assert_allclose(rebuilt, [2, 2])
    assert np.square(rebuilt - original[:, 0]).sum() == 1
    gram = centered.T @ centered
    gram_values, gram_vectors = np.linalg.eigh(gram)
    mu = gram_values[-1]
    coefficient = gram_vectors[:, -1] * np.sign(gram_vectors[2, -1]) / np.sqrt(mu)
    assert isclose(mu, 8) and isclose(mu, centered.shape[1] * values[-1])
    np.testing.assert_allclose(coefficient, [0, 0, .25, -.25])
    np.testing.assert_allclose(centered @ coefficient, principal)
    np.testing.assert_allclose(gram @ coefficient, reduced)


def check_clustering_and_backpropagation():
    points = np.array([0, 2, 4, 8, 10])
    centers = np.array([1., 4.])
    for expected_group, expected_centers in (
        ([0, 0, 1, 1, 1], [1, 22 / 3]),
        ([0, 0, 0, 1, 1], [2, 9]),
        ([0, 0, 0, 1, 1], [2, 9]),
    ):
        assigned = np.abs(points[:, None] - centers[None, :]).argmin(axis=1)
        centers = np.array([points[assigned == k].mean() for k in (0, 1)])
        np.testing.assert_array_equal(assigned, expected_group)
        np.testing.assert_allclose(centers, expected_centers)
    assert np.square(points - centers[assigned]).sum() == 10

    parameters = np.array([0., 1., 0., .5])  # v, w, hidden threshold, output threshold
    x, y = 2, 1

    def forward(values):
        v, w, gamma, theta = values
        hidden = sigmoid(v * x - gamma)
        return hidden, sigmoid(w * hidden - theta)

    hidden, output = forward(parameters)
    assert hidden == output == .5
    g = y - output
    e = hidden * (1 - hidden) * parameters[1] * g
    assert g == .5 and e == .125
    negative_gradient = np.array([e * x, g * hidden, -e, -g])
    delta = np.eye(len(parameters)) * 1e-5
    finite_difference = np.array([
        (-np.log(forward(parameters + perturbation)[1]) + np.log(forward(parameters - perturbation)[1])) / 2e-5
        for perturbation in delta
    ])
    np.testing.assert_allclose(-negative_gradient, finite_difference, atol=1e-9)
    updated = parameters + .4 * negative_gradient
    np.testing.assert_allclose(updated, [.1, 1.1, -.05, .3])
    assert -np.log(forward(updated)[1]) < -np.log(output)


if __name__ == "__main__":
    check_scoring()
    check_short_questions()
    check_bayes_and_tree()
    check_svm_and_pca()
    check_clustering_and_backpropagation()
    print("ML mock checks passed: 17 questions, 100 points, evaluation through BP")
