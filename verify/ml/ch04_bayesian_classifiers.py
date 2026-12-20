"""Recalculate lecture 4 decisions, likelihoods, naive Bayes and EM."""

from math import erf, sqrt

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal


def posterior(prior, likelihood):
    weighted = np.multiply(prior, likelihood)
    return weighted.sum(), weighted / weighted.sum()


def normal_density(x, mean, variance):
    return np.exp(-0.5 * np.square(x - mean) / variance) / np.sqrt(2 * np.pi * variance)


def laplace(counts):
    counts = np.asarray(counts)
    return (counts + 1) / (counts.sum() + len(counts))


# Examples 4.1–4.2 and Q1–Q3: posterior, risk and thresholds.
evidence, probabilities = posterior([0.9, 0.1], [0.2, 0.4])
assert_allclose(evidence, 0.22)
assert_allclose(probabilities, [9 / 11, 2 / 11])
risk = np.array([[0, 6], [1, 0]]) @ probabilities
assert_allclose(risk, [12 / 11, 9 / 11])
assert probabilities.argmax() == 0 and risk.argmin() == 1
assert_allclose(6 * round(probabilities[1], 3), 1.092)

evidence, probabilities = posterior([0.05, 0.95], [0.5, 0.2])
assert_allclose(evidence, 0.215)
assert_allclose(probabilities, [5 / 43, 38 / 43])
risk = np.array([[0, 1], [10, 0]]) @ probabilities
assert_allclose(risk, [38 / 43, 50 / 43])
assert probabilities.argmax() == 1 and risk.argmin() == 0
assert_allclose([0.5 / 0.2, (1 * 0.95) / (10 * 0.05)], [2.5, 1.9])

evidence, probabilities = posterior([0.7, 0.3], [0.2, 0.8])
assert_allclose(evidence, 0.38)
assert_allclose(probabilities, [7 / 19, 12 / 19])
assert probabilities.argmax() == 1
risk = np.array([[0, 1], [5, 0]]) @ probabilities
assert_allclose(risk, [12 / 19, 35 / 19])
assert risk.argmin() == 0
assert_allclose([3 * 0.8 / (6 * 0.2), 0.8 / 0.2], [2, 4])
assert 2 < 2.5 < 4

# Example 4.3 and Q5–Q6: Gaussian decision geometry.
assert_allclose([erf(n / sqrt(2)) for n in [1, 2, 3]], [0.683, 0.954, 0.997], atol=0.00051)
samples = np.array([[[1, 0, 1], [1, 0, 0], [0, 0, 0], [1, 1, 0]],
                    [[0, 0, 1], [0, 1, 1], [1, 1, 1], [0, 1, 0]]])
means = samples.mean(axis=1)
assert_allclose(means, np.array([[3, 1, 1], [1, 3, 3]]) / 4)
covariances = np.array([np.cov(rows, rowvar=False, bias=True) for rows in samples])
expected_covariance = np.array([[3, 1, 1], [1, 3, -1], [1, -1, 3]]) / 16
assert_allclose(covariances, [expected_covariance, expected_covariance])
inverse = np.linalg.inv(covariances[0])
assert_allclose(inverse, [[8, -4, -4], [-4, 8, 4], [-4, 4, 8]])
assert_allclose(inverse @ expected_covariance, np.eye(3))
normal = (means[0] - means[1]) @ inverse
constant = (-means[0] @ inverse @ means[0] + means[1] @ inverse @ means[1]) / 2
assert_allclose(normal, [8, -8, -8])
assert_allclose(constant, 4)
assert normal @ np.array([0.5, 1, 0]) + constant == 0
assert_allclose(
    np.log(normal_density(np.array([1, 1.5]), 0, 1))
    - np.log(normal_density(np.array([1, 1.5]), 2, 1)),
    [0, -1],
)
assert_allclose(np.diff(1 / (2 * np.array([1, 4]))), [-3 / 8])

# Example 4.4 and Q7–Q8: maximum likelihood.
assert_allclose(np.mean([0, 1, 1, 0, 1]), 3 / 5)
assert_allclose([np.mean([1, 2, 3]), np.var([1, 2, 3])], [2, 2 / 3])
positive_observations = np.array([1, 2])
sum_cubes = np.sum(positive_observations ** 3)
assert sum_cubes == 9
lambda_hat = len(positive_observations) / sum_cubes
assert_allclose(lambda_hat, 2 / 9)

candidates = np.array([lambda_hat / 2, lambda_hat, 2 * lambda_hat])
log_likelihood = len(positive_observations) * np.log(3 * candidates) + (
    2 * np.log(positive_observations).sum() - candidates * sum_cubes
)
assert log_likelihood.argmax() == 1
assert_allclose(len(positive_observations) / lambda_hat - sum_cubes, 0)
assert -len(positive_observations) / lambda_hat ** 2 < 0

# Example 4.5: the two grouped-height distributions.
height = np.linspace(1.4, 1.8, 9)
frequency = np.array([[1, 8, 25, 40, 72, 100, 84, 50, 20], [59, 82, 137, 73, 34, 12, 3, 0, 0]])
assert_array_equal(frequency.sum(axis=1), [400, 400])
assert_allclose(frequency[:, 3] / 400, [0.1, 0.1825])
height_mean = frequency @ height / 400
height_variance = (frequency * (height - height_mean[:, None]) ** 2).sum(axis=1) / 400
assert_allclose(height_mean, [1.6475, 1.498625])
assert_allclose(height_variance, [0.00670625, 0.004266859375])
assert_allclose(normal_density(1.55, height_mean, height_variance), [2.39805660, 4.48263240])
assert_allclose(normal_density(1.58, height_mean, height_variance), [3.46848317, 2.81097760])
assert_allclose(
    normal_density(1.58, np.array([1.648, 1.5]), np.array([0.006, 0.004])),
    [3.50337237, 2.83429131],
)

# Example 4.6 and Q9: p.84 table, rates and decisions.
first = np.repeat([1, 2, 3], 5)
second = np.array(list("SMMSS" + "SMMLL" + "LMMLL"))
labels = np.array([-1, -1, 1, 1, -1, -1, -1, 1, 1, 1, 1, 1, 1, 1, -1])
masks = labels == np.array([[1], [-1]])
class_counts = masks.sum(axis=1)
assert_array_equal(class_counts, [9, 6])
first_counts = masks.astype(int) @ (first[:, None] == [1, 2, 3]).astype(int)
second_counts = masks.astype(int) @ (second[:, None] == ["S", "M", "L"]).astype(int)
assert_array_equal(first_counts, [[2, 3, 4], [3, 2, 1]])
assert_array_equal(second_counts, [[1, 4, 4], [3, 2, 1]])
scores = class_counts / 15 * first_counts[:, 1] / class_counts * second_counts[:, 0] / class_counts
assert_allclose(scores, [1 / 45, 1 / 15])
assert_allclose(scores / scores.sum(), [1 / 4, 3 / 4])
assert scores.argmax() == 1
scores = class_counts / 15 * first_counts[:, 2] / class_counts * second_counts[:, 1] / class_counts
assert_allclose(scores, [16 / 135, 1 / 45])
assert scores.argmax() == 0

# Example 4.7: encoded matches to the four target properties in p.77 row order.
matches = np.array([list(map(int, row)) for row in
                    ["0111", "1010", "0010", "1000", "0110", "0110",
                     "0001", "1000", "0000", "1100", "0011", "0011"]])
positive = np.isin(np.arange(1, 13), [3, 4, 7, 8, 9, 10])
class_counts = np.array([positive.sum(), (~positive).sum()])
counts = np.stack([matches[positive].sum(axis=0), matches[~positive].sum(axis=0)])
assert_array_equal(class_counts, [6, 6])
assert_array_equal(counts, [[3, 1, 1, 1], [1, 3, 6, 3]])
scores = class_counts / 12 * (counts / class_counts[:, None]).prod(axis=1)
assert_allclose(scores, [1 / 864, 1 / 48])
assert_allclose(scores / scores.sum(), [1 / 19, 18 / 19])

# Examples 4.8–4.9 and Q10: p.88 continuous entries and each row's nominal matches.
watermelon = np.array([[.697, .460], [.774, .376], [.634, .264], [.608, .318], [.556, .215],
                       [.403, .237], [.481, .149], [.437, .211], [.666, .091], [.243, .267],
                       [.245, .057], [.343, .099], [.639, .161], [.657, .198], [.360, .370],
                       [.593, .042], [.719, .103]])
nominal_matches = np.array([list(map(int, row)) for row in
                            ["111111", "010111", "011111", "110111", "011111", "101100",
                             "001000", "001101", "000001", "100100", "000001", "011000",
                             "101011", "000011", "001100", "011001", "110001"]])
class_counts = np.array([8, 9])
groups = np.split(watermelon, [8])
group_means = np.array([group.mean(axis=0) for group in groups])
group_variances = np.array([group.var(axis=0, ddof=1) for group in groups])
assert_allclose(group_means, [[0.57375, 0.27875], [0.49611111, 0.15422222]])
assert_allclose(np.sqrt(group_variances), [[0.12921051, 0.10092395], [0.19471867, 0.10779469]], atol=1e-8)
counts = np.array([group.sum(axis=0) for group in np.split(nominal_matches, [8])])
assert_array_equal(counts, [[3, 5, 6, 7, 5, 6], [3, 3, 4, 2, 2, 6]])
densities = normal_density(watermelon[0], group_means, group_variances)
assert_allclose(densities, [[1.95901155, 0.7880521], [1.2033039, 0.06622115]], atol=1e-8)
scores = class_counts / 17 * (counts / class_counts[:, None]).prod(axis=1) * densities.prod(axis=1)
assert_allclose(scores, [0.052378718925, 6.8584240303e-5])
assert scores.argmax() == 0
assert_allclose(scores[0] * (0.375 / (5 / 8)) * (6 / 5), 0.0377126776266)
assert_allclose(laplace([6, 2, 0]), [7 / 11, 3 / 11, 1 / 11])
assert_allclose(laplace(class_counts), [9 / 19, 10 / 19])
assert_allclose(laplace([5, 7])[0], 3 / 7)
assert_allclose(laplace([2, 2, 1, 0])[-1], 1 / 9)

# Example 4.10 and Q11: full precision E/M iteration.
heads = np.array([5, 9, 8, 4, 7])
tails = 10 - heads
label_a = np.array([False, True, True, False, True])
assert_array_equal([heads[label_a].sum(), tails[label_a].sum()], [24, 6])
assert_array_equal([heads[~label_a].sum(), tails[~label_a].sum()], [9, 11])
assert_allclose([heads[label_a].mean() / 10, heads[~label_a].mean() / 10], [0.8, 0.45])


def coin_likelihood(positive, negative, parameter):
    return parameter ** positive[:, None] * (1 - parameter) ** negative[:, None]


parameter = np.array([0.6, 0.5])
observed_log_likelihood = []
for iteration in range(10):
    likelihood = coin_likelihood(heads, tails, parameter)
    observed_log_likelihood.append(np.log(likelihood.mean(axis=1)).sum())
    responsibility = likelihood / likelihood.sum(axis=1, keepdims=True)
    assert_allclose(responsibility.sum(axis=1), np.ones(5))
    weighted_heads = heads[:, None] * responsibility
    weighted_tails = tails[:, None] * responsibility
    assert_allclose(weighted_heads.sum(axis=1), heads)
    assert_allclose(weighted_tails.sum(axis=1), tails)
    totals = np.array([weighted_heads.sum(axis=0), weighted_tails.sum(axis=0)])
    parameter = totals[0] / totals.sum(axis=0)
    if iteration == 0:
        assert_allclose(likelihood[0], [0.0007962624, 0.0009765625])
        assert_allclose(responsibility[:, 0], [0.44915, 0.80499, 0.73347, 0.35216, 0.64722], atol=1e-5)
        assert_allclose(weighted_heads, [[2.2457, 2.7543], [7.2449, 1.7551], [5.8677, 2.1323],
                                         [1.4086, 2.5914], [4.5305, 2.4695]], atol=5.1e-5)
        assert_allclose(weighted_tails, [[2.2457, 2.7543], [.8050, .1950], [1.4669, .5331],
                                         [2.1129, 3.8871], [1.9416, 1.0584]], atol=5.1e-5)
        assert_allclose(totals, [[21.2975, 11.7025], [8.5722, 8.4278]], atol=5.1e-5)
        assert_allclose(parameter, [0.71301224, 0.58133931])
    if iteration == 1:
        assert_allclose(parameter, [0.74529204, 0.56925575])
assert_allclose(parameter, [0.79674415, 0.51965866])
observed_log_likelihood.append(np.log(coin_likelihood(heads, tails, parameter).mean(axis=1)).sum())
assert np.all(np.diff(observed_log_likelihood) >= 0)
likelihood = coin_likelihood(np.array([2]), np.array([0]), np.array([0.6, 0.5]))[0]
assert_allclose(likelihood, [0.36, 0.25])
responsibility_a = likelihood[0] / likelihood.sum()
assert_allclose([responsibility_a, 2 * responsibility_a], [36 / 61, 72 / 61])



def check_reader_examples():
    likelihood = np.array([.75, .05])
    for spam, target_counts, post in [(20, [15, 49], 15/64), (200, [150, 40], 15/19)]:
        population = np.array([spam, 1000-spam])
        hit = population * likelihood
        assert_allclose(hit, target_counts)
        assert_allclose(posterior(population/1000, likelihood)[1][0], post)
        if spam == 20:
            assert_allclose(population-hit, [5, 931])
            risk = np.array([[0, 1], [4, 0]]) @ hit / hit.sum()
            assert_allclose(risk, [49/64, 60/64])
            assert post > 1/5 and risk.argmin() == 0
            assert_allclose(posterior(population/1000, likelihood**2)[1][0], 225/274)
    covariance = np.diag([9, 1])
    for point in (np.array([3, 0]), np.array([0, 1])):
        assert_allclose(point @ np.linalg.inv(covariance) @ point, 1.)
    pair = nominal_matches[:8, [1, 4]]
    assert_allclose(pair.prod(axis=1).mean(), 5/8)
    assert_allclose(pair.mean(axis=0).prod(), 25/64)
    params = np.array([.5, .5])
    for _ in range(2):
        like = coin_likelihood(heads, tails, params)
        resp = like / like.sum(axis=1, keepdims=True)
        assert_allclose(resp, .5)
        assert_allclose([heads @ resp, tails @ resp], [[16.5]*2, [8.5]*2])
        params = (heads @ resp) / ((heads+tails) @ resp)
        assert_allclose(params, [.66, .66])


def check_chapter_variants():
    for factor, expected in [(1, 3.9894), (100, .039894)]:
        center = 1.60 * factor
        sigma = .10 * factor
        assert_allclose(normal_density(center, center, sigma**2), expected, rtol=1e-5)
        assert_allclose((1.61-1.60)*factor/sigma, .1)
    costs = np.array([[1, 3], [5, 2]])
    for q in (np.array([2., 3.]), np.array([1., 6.])):
        risks = costs @ (q/q.sum())
        assert (risks[0] < risks[1]) == ((costs[0, 1]-costs[1, 1])*q[1] < (costs[1, 0]-costs[0, 0])*q[0])
    for observations in (np.array([1., 3., 7.]), np.array([3., 3., 3.])):
        s = np.sum((observations-observations.mean())**2)
        n = len(observations)
        assert_allclose(s/n, np.var(observations))
        if s > 0:
            candidates = np.array([.9, 1, 1.1])*s/n
            ll = np.log(normal_density(observations[:, None], observations.mean(), candidates)).sum(axis=0)
            assert ll.argmax() == 1
        else:
            assert normal_density(3, 3, .1) > normal_density(3, 3, .2)
    h = coin_likelihood(np.array([5]), np.array([5]), .6)[0, 0]
    assert_allclose(h/(h+.5**10), .4491, atol=5e-5)


check_chapter_variants()
check_reader_examples()
print("Lecture 4: Bayesian decisions, Gaussian estimates, naive Bayes, smoothing and coin EM passed.")
