"""Verify the vote, boosting, sampling and diversity arithmetic of lecture 7."""

from math import comb

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal


def binomial_majority(n, success):
    return sum(comb(n, k) * success**k * (1 - success)**(n - k) for k in range(n // 2 + 1, n + 1))


def ada_update(weights, wrong):
    error = weights @ wrong
    coefficient = 0.5 * np.log((1 - error) / error)
    unnormalized = weights * np.exp(coefficient * np.where(wrong, 1, -1))
    normalizer = unnormalized.sum()
    return error, coefficient, normalizer, unnormalized / normalizer


def fit_stump(values):
    candidates = []
    for split in range(1, len(values)):
        means = np.array([values[:split].mean(), values[split:].mean()])
        fitted = np.repeat(means, [split, len(values) - split])
        cost = np.square(values - fitted).sum()
        candidates.append((cost, split + 0.5, means, fitted))
    return min(candidates, key=lambda candidate: candidate[0]), np.array([row[0] for row in candidates])


def two_level_data(training_count, test_count, learner_count, width, folds=5):
    """Reassemble fold-held predictions and average fold predictions on test rows."""
    fold_indices = np.array_split(np.arange(training_count), folds)
    learner_training = []
    learner_test = []
    for learner in range(learner_count):
        predictions = np.empty((training_count, width))
        test_predictions = []
        for fold, validation in enumerate(fold_indices):
            fit_indices = np.concatenate([indices for i, indices in enumerate(fold_indices) if i != fold])
            assert np.intersect1d(fit_indices, validation).size == 0
            predictions[validation] = validation[:, None] + learner
            test_predictions.append(np.full((test_count, width), learner + fold))
        assert_array_equal(predictions[:, 0], np.arange(training_count) + learner)
        learner_training.append(predictions)
        learner_test.append(np.mean(test_predictions, axis=0))
    return np.hstack(learner_training), np.hstack(learner_test)


def ambiguity(predictions, target, weights):
    predictions = np.asarray(predictions)
    estimate = np.dot(weights, predictions)
    return np.array([estimate, (target - estimate)**2,
                     np.dot(weights, np.square(target - predictions)),
                     np.dot(weights, np.square(predictions - estimate))])


def diversity(a, b, c, d):
    m = a + b + c + d
    agreement = (a + d) / m
    chance = ((a + b) * (a + c) + (c + d) * (b + d)) / m**2
    correlation = (a * d - b * c) / np.sqrt((a + b) * (a + c) * (c + d) * (b + d))
    q = (a * d - b * c) / (a * d + b * c)
    kappa = (agreement - chance) / (1 - chance)
    return np.array([(b + c) / m, correlation, q, agreement, chance, kappa])


# Examples 7.1–7.3 and Q1, Q3–Q4.
assert_allclose(binomial_majority(1000, 0.51), 0.7260985557305042)
assert_allclose(binomial_majority(3, 0.8), 0.896)
x = np.arange(1, 11)
y = np.array([1, 1, 1, -1, -1, -1, 1, 1, 1, -1])
wrong = np.where(x <= 3, 1, -1) != y
assert_array_equal(x[wrong], [7, 8, 9])
error, coefficient, normalizer, weights = ada_update(np.full(10, 0.1), wrong)
assert_allclose([error, coefficient, normalizer], [0.3, 0.42364893, 0.91651514])
assert_allclose([weights[0] * normalizer, weights[6] * normalizer], [0.06546537, 0.15275252], atol=1e-8)
assert_allclose(weights, np.where(wrong, 1 / 6, 1 / 14))
# The exponential objective is stationary and strictly minimized at the reported coefficient.
correct_mass = (1 - error) * np.exp(-coefficient)
incorrect_mass = error * np.exp(coefficient)
assert_allclose(incorrect_mass - correct_mass, 0, atol=1e-12)
assert correct_mass + incorrect_mass > 0
assert_allclose([weights[~wrong].sum(), weights[wrong].sum()], [0.5, 0.5])

x = np.arange(6)
y = np.array([1, 1, -1, -1, 1, -1])
predictions = np.array([np.where(x < 1.5, 1, -1), np.where(x < 4.5, 1, -1), np.where(x > 3.5, 1, -1)])
expected_error = [1 / 6, 1 / 5, 3 / 16]
expected_coefficient = [0.80471896, 0.69314718, 0.73316853]
expected_normalizer = [0.74535599, 0.8, 0.78062475]
expected_weight = [[0.1, 0.1, 0.1, 0.1, 0.5, 0.1], np.array([1, 1, 4, 4, 5, 1]) / 16,
                   [1 / 6, 1 / 6, 2 / 13, 2 / 13, 5 / 26, 1 / 6]]
expected_score = np.array([[0.80472, 0.80472, -0.80472, -0.80472, -0.80472, -0.80472],
                           [1.49787, 1.49787, -0.11157, -0.11157, -0.11157, -1.49787],
                           [0.76470, 0.76470, -0.84474, -0.84474, 0.62160, -0.76470]])
weights, score = np.full(6, 1 / 6), np.zeros(6)
for t, prediction in enumerate(predictions):
    wrong = prediction != y
    assert_array_equal(x[wrong], [[4], [2, 3], [0, 1, 5]][t])
    error, coefficient, normalizer, next_weights = ada_update(weights, wrong)
    assert_allclose([error, coefficient, normalizer],
                    [expected_error[t], expected_coefficient[t], expected_normalizer[t]])
    assert_allclose(next_weights, expected_weight[t])
    assert_allclose(normalizer, 2 * np.sqrt(error * (1 - error)))
    assert_allclose(next_weights, weights / (2 * np.where(wrong, error, 1 - error)))
    assert_allclose(next_weights[wrong].sum(), 0.5)
    weights = next_weights
    score += coefficient * prediction
    assert_allclose(score, expected_score[t], atol=5e-6)
assert_array_equal(np.sign(score), y)
error, coefficient, _, weights = ada_update(np.full(5, 1 / 5), np.array([False] * 4 + [True]))
assert_allclose([error, coefficient], [1 / 5, np.log(2)])
assert_allclose(weights, [1 / 8] * 4 + [1 / 2])
error, coefficient, normalizer, weights = ada_update(np.full(4, 0.25), np.array([True, False] * 2))
assert_allclose([error, coefficient, normalizer], [0.5, 0, 1])
assert_allclose(weights, np.full(4, 0.25))

# Example 7.4 and Q5: fit each stump to the remaining residual, preserve precision.
labels = np.array([5.56, 5.70, 5.91, 6.40, 6.80, 7.05, 8.90, 8.70, 9.00, 9.05])
estimate = np.zeros_like(labels)
splits = [6.5, 3.5, 6.5, 4.5, 6.5, 2.5]
means = [[6.2367, 8.9125], [-0.5133, 0.2200], [0.1467, -0.2200], [-0.1608, 0.1072],
         [0.0715, -0.1072], [-0.1506, 0.0377]]
costs = [1.9300, 0.8007, 0.4780, 0.3056, 0.2289, 0.1722]
candidate_costs = [[15.7231, 12.0834, 8.3656, 5.7755, 3.9113, 1.9300, 8.0098, 11.7354, 15.7386],
                   [1.4213, 1.0099, 0.8007, 1.1403, 1.6654, 1.9300, 1.9299, 1.8984, 1.9090]]
for t in range(6):
    (cost, split, node_means, fitted), candidates = fit_stump(labels - estimate)
    assert split == splits[t]
    assert_allclose(node_means, means[t], atol=5e-5)
    estimate += fitted
    assert_allclose(cost, np.square(labels - estimate).sum())
    assert_allclose(cost, costs[t], atol=5e-5)
    if t < 2:
        assert_allclose(candidates, candidate_costs[t], atol=5e-5)
    if t == 0:
        assert_allclose(labels - estimate, [-0.6767, -0.5367, -0.3267, .1633, .5633,
                                           .8133, -.0125, -.2125, .0875, .1375], atol=5e-5)
    if t == 1:
        assert_allclose(estimate, np.repeat([5.7233, 6.4567, 9.1325], [3, 3, 4]), atol=5e-5)
assert_allclose(estimate, np.repeat([5.6300, 5.8183, 6.5516, 6.8197, 8.9502], [2, 1, 1, 2, 4]), atol=5e-5)
labels = np.array([1, 2, 5])
estimate = np.zeros(3)
for expected_split, expected_costs in [(2.5, [4.5, 0.5]), (1.5, [0.125, 0.5])]:
    (cost, split, _, update), candidates = fit_stump(labels - estimate)
    assert split == expected_split
    assert_allclose(candidates, expected_costs)
    estimate += update
assert_allclose(estimate, [1, 1.75, 5.25])
assert_allclose(np.square(labels - estimate).sum(), 0.125)

# Q6: check logits against centered differences of the loss.
def sigmoid(x):
    return 1 / (1 + np.exp(-x))


step = 1e-5
loss_derivative = (-np.log(sigmoid(step)) + np.log(sigmoid(-step))) / (2 * step)
assert_allclose([sigmoid(0), -loss_derivative], [0.5, 0.5])

# Examples 7.5–7.7 and Q7–Q10.
full = np.arange(1, 8)
assert_array_equal(np.setdiff1d(full, [2, 2, 1, 3, 7, 2, 4]), [5, 6])
assert_array_equal(np.setdiff1d(full, [7, 3, 2, 1, 1, 7, 7]), [4, 5, 6])
assert_allclose((6 / 7)**7, 0.33992, atol=5e-6)
assert_allclose(np.exp(-1), 0.368, atol=5e-4)
assert_allclose((3 / 4)**4, 81 / 256)
assert_array_equal(np.setdiff1d(np.arange(1, 5), [1, 1, 4, 2]), [3])

votes = np.array([[0.2, 0.3, 0, 0.5], [0.1, 0.6, 0, 0.3]]) * np.array([[0.7], [0.3]])
assert_allclose(votes, [[.14, .21, 0, .35], [.03, .18, 0, .09]])
assert_allclose(votes.sum(axis=0), [.17, .39, 0, .44])
assert votes.sum(axis=0).argmax() == 3
tags = np.array([0, 0, 1, 2, 2])
counts = np.bincount(tags)
assert counts.max() < len(tags) / 2
assert_array_equal(np.flatnonzero(counts == counts.max()), [0, 2])
weighted = np.bincount(tags, weights=[0.25, 0.10, 0.10, 0.30, 0.25])
assert_allclose(weighted, [.35, .10, .55])
assert weighted.argmax() == 2

for source in [(100, 20, 3, 1), (80, 15, 4, 2)]:
    n_train, n_test, n_learners, width = source
    train, test = two_level_data(*source)
    assert train.shape == (n_train, n_learners * width)
    assert test.shape == (n_test, n_learners * width)
    assert_allclose(test[0], np.repeat(np.arange(n_learners) + 2, width))

# Examples 7.8–7.9 and Q11–Q12.
for args, expected in [(([2, 6], 3, [3 / 4, 1 / 4]), [3, 0, 3, 3]),
                       (([4, 8], 7, [0.5, 0.5]), [6, 1, 5, 4])]:
    values = ambiguity(*args)
    assert_allclose(values, expected)
    assert_allclose(values[1], values[2] - values[3])
metrics = diversity(5, 2, 1, 2)
assert_allclose(metrics, [0.30, 0.35634832, 2 / 3, 0.70, 0.54, 0.34782609])
assert abs(metrics[1]) < abs(metrics[2])
assert_allclose(diversity(10, 10, 10, 10), [0.5, 0, 0, 0.5, 0.5, 0])



def check_reader_examples():
    for table, per_sample, correct in [
            ([[1,1,0], [0,1,1], [1,0,1]], [2,2,2], 3),
            ([[1,1,0]]*3, [3,3,0], 2), (np.eye(3), [1,1,1], 0)]:
        counts = np.array(table).sum(axis=0)
        assert_array_equal(counts, per_sample)
        assert (counts >= 2).sum() == correct
    # The four columns in slide 25 pool identical prediction histories.
    n = np.array([2, 3, 4, 2])
    y = np.array([1, 1, -1, -1])
    G = np.array([[-1,1,-1,-1], [1,-1,-1,-1], [1,1,1,-1]])
    weights = np.ones(4)/n.sum()
    expected = [[1/11]*4, [1/4, 1/18, 1/18, 1/18], [3/20, 1/6, 1/30, 1/30]]
    final = np.zeros_like(weights)
    for t, g in enumerate(G):
        assert_allclose(weights, expected[t])
        err = ((y != g) * weights) @ n
        assert_allclose(err, [2/11, 1/6, 2/15][t])
        alpha = .5 * np.log((1-err)/err)
        assert round(alpha, 4) == [.7520, .8047, .9359][t]
        weights *= np.exp(-alpha*g*y)
        weights /= weights @ n
        final += alpha*g
    assert_allclose(final, [.9886, .8832, -.6209, -2.4927], atol=.00005)
    assert_array_equal(np.sign(final), y)
    data = np.array([5.56, 5.7, 5.91, 6.4, 6.8, 7.05, 8.9, 8.7, 9., 9.05])
    base = np.repeat([data[:6].mean(), data[6:].mean()], [6, 4])
    d = data-base
    next_prediction = base+np.repeat([d[:3].mean(), d[3:].mean()], [3, 7])
    assert_allclose(next_prediction, np.repeat([5.7233, 6.4567, 9.1325], [3, 3, 4]), atol=.00005)
    assert_allclose(next_prediction - base, np.repeat([-.5133, .22], [3, 7]), atol=.00005)
    # Slides 44 and 46 recompute SSE with the printed, rounded predictions.
    printed_2 = np.repeat([5.72, 6.46, 9.13], [3, 3, 4])
    printed_6 = np.repeat([5.63, 5.82, 6.56, 6.83, 8.95], [2, 1, 1, 2, 4])
    assert_allclose([np.square(data - pred).sum() for pred in (printed_2, printed_6)],
                    [.7905, .1703])
    assert_allclose([data[:3].mean(), data[3:6].mean(), data[6:].mean()],
                    [5.7233, 6.75, 8.9125], atol=.00005)
    assert_allclose(next_prediction[[0, 3, 6]], [5.7233, 6.4567, 9.1325], atol=.00005)
    assert_allclose([-d[6], next_prediction[6]-data[6]], [.0125, .2325])
    assert ((next_prediction-data)**2).sum() < d @ d
    new_weights = np.array([1/6]*3 + [1/14]*7)
    errors = [new_weights[:2].sum(), new_weights[3:6].sum(), new_weights[:3].sum()]
    assert_allclose(errors, [1/3, 3/14, .5])
    assert np.argmin(errors) == 1
    assert_allclose(.5*np.log((1-errors[2])/errors[2]), 0.)


def check_chapter_variants():
    assert_allclose([.6**2*.4, 3*.6**2*.4, .6**3, binomial_majority(3, .6)], [.144, .432, .216, .648])
    before = .4
    score = before - .7
    assert_allclose(score, -.3)
    assert np.exp(-(-1)*score) < np.exp(-(-1)*before)
    for a, mean, positive in [(.51, .3467, False), (.99, .5067, True)]:
        p = np.array([a, .51, .02])
        assert (p >= .5).sum() == 2 and (p.mean() >= .5) == positive
        assert_allclose(p.mean(), mean, atol=5e-5)
    assert_allclose(diversity(4, 1, 1, 4)[3:], [.8, .5, .6])
    assert_allclose(diversity(8, 1, 1, 0)[3:], [.8, .82, -1/9])


check_chapter_variants()
check_reader_examples()
print("Lecture 7: majority, AdaBoost, boosting trees, Bagging, Stacking and diversity passed.")
