"""Check chapter 3 worked regression, discrimination, logistic, LDA and Softmax."""

from itertools import combinations

import numpy as np
from numpy.testing import assert_allclose


def design(values):
    values = np.asarray(values, dtype=float)
    return np.column_stack((values, np.ones(len(values))))


def polynomial2(x):
    a, b = x
    return np.array([a, b, a*a, b*b, a*b])


def directional_derivative(function, point, direction, step=1e-5):
    return (function(point + step * direction) - function(point - step * direction)) / (2 * step)


def check_regression():
    # Example 3.1: cross-check scalar formula with matrix least squares.
    x = np.array([482, 383, 421, 364, 362])
    y = np.array([78, 65, 71, 64, 61])
    assert (x.sum(), y.sum(), x @ x, x @ y) == (2012, 339, 819794, 137760)
    b = (x @ y - len(x)*x.mean()*y.mean()) / (x @ x - len(x)*x.mean()**2)
    a = y.mean() - b*x.mean()
    assert_allclose([b, a, b*450+a], [0.1324518947, 14.50135757, 74.10471019])
    assert_allclose(y.mean() - 0.132*x.mean(), 14.6832)
    assert_allclose(np.linalg.lstsq(design(x), y, rcond=None)[0], [b, a])

    # Example 3.2: two descent steps and the two ridge conventions, plus Q3.
    x = design([0, 2])
    y = np.array([1, 5])
    point = np.array([1.0, 0.3])
    prediction = x @ point
    direction = np.array([1.0, -2.0])
    assert_allclose(prediction.T @ y, point.T @ x.T @ y)
    assert_allclose(prediction.T @ y, y.T @ x @ point)

    def squared_error(weight):
        return np.sum((y - x @ weight)**2)

    assert_allclose(squared_error(point), y @ y - 2 * point @ x.T @ y + point @ x.T @ x @ point)
    assert_allclose(directional_derivative(squared_error, point, direction),
                    2 * (x.T @ (prediction - y)) @ direction)
    w = np.zeros(2)
    for gradient, loss, next_weight in [
        ([-5, -3], 6.5, [1.25, 0.75]),
        ([-1.75, -1], 0.78125, [1.6875, 1]),
    ]:
        error = x @ w - y
        calculated = x.T @ error / len(y)
        assert_allclose(calculated, gradient)
        assert_allclose(error @ error / (2*len(y)), loss)
        w -= 0.25*calculated
        assert_allclose(w, next_weight)
    assert_allclose(np.sum((x @ w - y)**2) / 4, 0.09765625)
    assert_allclose(x.T @ x, [[4, 2], [2, 2]])
    assert_allclose(x.T @ y, [10, 6])
    for penalty, expected in [
        (np.zeros((2, 2)), [2, 1]),
        (np.diag([2, 0]), [1, 2]),
        (2*np.eye(2), [1.4, 0.8]),
        (np.diag([1, 0]), [4/3, 5/3]),
    ]:
        assert_allclose(np.linalg.solve(x.T @ x + penalty, x.T @ y), expected)
    assert_allclose(polynomial2((2, -1)), [2, -1, 4, 1, -2])
    assert_allclose(polynomial2((-1, 3)), [-1, 3, 1, 9, -3])

    # Q1 and Q2.
    assert design(np.zeros((4, 3))).shape == (4, 4)
    x = design([1, 3])
    assert_allclose(x.T @ x, [[10, 4], [4, 2]])
    y = np.array([2, 6])
    assert_allclose(x.T @ y, [20, 8])
    assert_allclose(np.linalg.solve(x.T @ x, x.T @ y), [2, 0], atol=1e-12)


def unique_positive(scores):
    winners = np.flatnonzero(scores > 0)
    if len(winners) == 1 and np.count_nonzero(scores < 0) == len(scores) - 1:
        return int(winners[0]) + 1
    return None


def undefeated(pairs):
    # Class order 1,2,3 with entries d12,d13,d23.
    upper = np.zeros((3, 3))
    upper[np.triu_indices(3, 1)] = pairs
    games = upper - upper.T
    winners = np.flatnonzero(np.count_nonzero(games > 0, axis=1) == 2)
    return int(winners[0]) + 1 if len(winners) else None


def increment(weight, x, step):
    score = weight @ x
    return score, weight + step*x if score <= 0 else weight


def check_discriminants():
    # Example 3.3 and Q5–6.
    one_vs_rest = np.array([[-1, 1, 1], [1, 1, -4], [0, -1, 1]])
    good = one_vs_rest @ [7, 5, 1]
    invalid = one_vs_rest @ [0, 0, 1]
    assert_allclose(good, [-1, 8, -4])
    assert_allclose(invalid, [1, -4, 1])
    assert unique_positive(good) == 2 and unique_positive(invalid) is None
    pairwise = np.array([[-1, -1, 5], [-1, 0, 3], [-1, 1, 0]])
    output = pairwise @ [4, 3, 1]
    assert_allclose(output, [-2, -1, -1])
    assert undefeated(output) == 3 and undefeated([1, -1, 1]) is None
    shared = np.array([[-1, 1, 0], [1, 1, -1], [0, -1, 0]])
    output = shared @ [1, 1, 1]
    assert_allclose(output, [0, 1, -1])
    assert np.argmax(output) == 1
    assert_allclose([shared[i] - shared[j] for i, j in combinations(range(3), 2)],
                    [[-2, 0, 1], [-1, 2, 0], [1, 2, -1]])
    assert_allclose(design([[1, 0], [0, 1], [1, 1]]) @ [2, -1, -1], [1, -2, 0])
    negative = np.array([-3, -1, -2])
    assert unique_positive(negative) is None and np.argmax(negative) == 1

    # Example 3.4 and Q7.
    samples = design([2, 0]) * np.array([[1], [-1]])
    weight = np.zeros(2)
    trace = []
    for case in np.tile(samples, (3, 1)):
        score, weight = increment(weight, case, 1)
        trace.append([score, *weight])
    assert_allclose(trace, [[0, 2, 1], [-1, 2, 0], [4, 2, 0],
                            [0, 2, -1], [3, 2, -1], [1, 2, -1]])
    assert_allclose(design([2, 0]) @ weight, [3, -1])
    score, weight = increment(np.array([1, -1]), np.array([-1, -1]), 0.5)
    assert score == 0
    assert_allclose(weight, [0.5, -1.5])


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def binary_loss(true_labels, estimates):
    true_class_probability = np.where(true_labels == 1, estimates, 1-estimates)
    return true_class_probability, -np.log(true_class_probability).mean()


def check_logistic():
    # Example 3.5 and Q8–9.
    y = np.array([1, 0, 1, 0, 1])
    true_class, loss = binary_loss(y, np.array([.9, .01, .95, .03, .99]))
    assert_allclose(true_class, [.9, .99, .95, .97, .99])
    assert round(5*loss, 4) == 0.2072 and round(loss, 4) == 0.0414
    true_class, loss = binary_loss(y, np.array([.85, .45, .75, .55, .70]))
    assert_allclose(true_class, [.85, .55, .75, .45, .7])
    assert round(5*loss, 4) == 2.2032 and round(loss, 4) == 0.4406
    assert_allclose(sigmoid(np.log(4)), 0.8)
    assert round(binary_loss(np.array([1, 0]), np.array([.9, .2]))[1], 4) == 0.1643

    # Example 3.6 and Q10.
    x = design([0, 2])
    y = np.array([0, 1])
    point = np.array([0.7, -0.4])
    z = x @ point
    probabilities = sigmoid(z)
    assert_allclose(sigmoid(-z), 1 - probabilities)
    assert_allclose((sigmoid(z + 1e-5) - sigmoid(z - 1e-5)) / (2e-5),
                    probabilities * (1 - probabilities))

    def log_likelihood(weight):
        scores = x @ weight
        return np.sum(y * np.log(sigmoid(scores)) + (1-y) * np.log(sigmoid(-scores)))

    assert_allclose(-log_likelihood(point), np.sum(np.logaddexp(0, z) - y * z))
    direction = np.array([1.0, 0.3])
    assert_allclose(directional_derivative(log_likelihood, point, direction),
                    (x.T @ (y - probabilities)) @ direction)
    assert_allclose(directional_derivative(lambda w: -log_likelihood(w), point, direction),
                    (x.T @ (probabilities - y)) @ direction)
    p = sigmoid(x @ np.zeros(2))
    g = x.T @ (p-y) / len(y)
    h = x.T @ ((p*(1-p))[:, None]*x) / len(y)
    assert_allclose(g, [-0.5, 0])
    assert_allclose(h, [[0.5, 0.25], [0.25, 0.25]])
    assert_allclose(-g, [0.5, 0])
    newton = -np.linalg.solve(h, g)
    assert_allclose(newton, [2, -2])
    logits = x @ newton
    assert_allclose(logits, [-2, 2])
    assert_allclose(np.mean(np.logaddexp(0, logits)-y*logits), np.logaddexp(0, -2))
    x = np.ones((1, 2))
    assert_allclose(x.T @ [-0.5], [-0.5, -0.5])
    h = x.T @ x / 4
    assert_allclose(h, [[0.25, 0.25], [0.25, 0.25]])
    assert np.linalg.matrix_rank(h) == 1
    # Squared loss of sigmoid is locally nonconvex at p=.1, y=1.
    p = 0.1
    derivative2 = 2*(p**2*(1-p)**2+(p-1)*p*(1-p)*(1-2*p))
    z = np.log(p/(1-p))
    step = 1e-4
    def loss(t):
        return (sigmoid(t)-1)**2
    assert_allclose(derivative2, -0.1134)
    assert_allclose((loss(z+step)-2*loss(z)+loss(z-step))/step**2, derivative2, atol=1e-7)


def check_lda_and_softmax():
    # Example 3.7 and Q11.
    for point, direction, coordinate, vector in [
        ([3, 2], [1, 3], 9/np.sqrt(10), [0.9, 2.7]),
        ([2, 0], [1, 1], np.sqrt(2), [1, 1]),
    ]:
        unit = np.array(direction) / np.linalg.norm(direction)
        assert_allclose(unit @ point, coordinate)
        assert_allclose((unit @ point)*unit, vector)

    # Example 3.8.
    x = np.array([[[-1, 0], [3, 0], [1, 1], [1, -1]],
                  [[1, 2], [5, 2], [3, 3], [3, 1]]])
    means = x.mean(axis=1)
    assert_allclose(means, [[1, 0], [3, 2]])
    center = x - means[:, None, :]
    scatters = center.transpose(0, 2, 1) @ center
    assert_allclose(scatters, np.repeat(np.diag([8, 2])[None], 2, axis=0))
    sw = scatters.sum(axis=0)
    delta = means[0]-means[1]
    sb = np.outer(delta, delta)
    w = np.linalg.solve(sw, delta)
    assert_allclose(sw, np.diag([16, 4]))
    assert_allclose(sb, 4*np.ones((2, 2)))
    assert_allclose(w, [-1/8, -1/2])
    assert_allclose(means @ w, [-1/8, -11/8])
    assert_allclose(np.mean(means @ w), -3/4)
    assert_allclose(w @ [2, 0], -1/4)
    assert_allclose(w @ sb @ w/(w @ sw @ w), 5/4)

    # Example 3.9 and Q13–14.
    probabilities = np.array([[.1, .1, 0, 0, 0, .7, 0, .1, 0, 0],
                              [.2, .3, .1, 0, 0, .3, .1, 0, 0, 0]])
    assert_allclose(probabilities.sum(axis=1), 1)
    assert_allclose(-np.log(probabilities[:, 5]).round(4), [0.3567, 1.204])
    assert len(list(combinations(range(5), 2))) == 10
    z = np.log([1, 2, 3])
    e = np.exp(z-z.max())
    p = e/e.sum()
    assert_allclose(p, [1/6, 1/3, 1/2])
    assert_allclose(-np.log(p[-1]), np.log(2))


def check_reader_examples():
    x, y = np.array([-1., 0., 1.]), np.array([2., 2., 5.])
    X = design(x)
    assert_allclose(np.linalg.lstsq(X, y, rcond=None)[0], [1.5, 3.])
    for slope in np.arange(-.5, 3.51, .25):
        r = x * slope + 3 - y
        assert_allclose([r.sum(), r @ r], [0., 2*(slope-1.5)**2 + 1.5])
        for shift in (1., -2.):
            assert_allclose((r+shift) @ (r+shift) - r @ r, 3*shift**2)
    for slope, sse in zip((0., 1., 1.5, 2.), (6., 2., 1.5, 2.)):
        r = x * slope + 3 - y
        assert_allclose(r @ r, sse)
    for step, trace in ((1., [1., 4/3]), (3., [3., 0.])):
        slope = 0.
        for nxt in trace:
            slope -= step * x @ (x*slope + 3 - y) / len(y)
            assert_allclose(slope, nxt)
    assert_allclose(np.linalg.solve(X.T @ X + np.diag([1., 0.]), X.T @ y), [1., 3.])
    for slope, cost in ((1.5, 3.75), (1., 3.)):
        assert_allclose(np.sum((slope*x + 3 - y)**2) + slope**2, cost)
    signs = {(1, 2): -1, (1, 3): 1, (2, 3): -1}
    winners = [i if score > 0 else j for (i, j), score in signs.items()]
    assert winners == [2, 1, 3]
    p = np.array([.5, .8])
    updated = 1 / (1 + np.exp(-(np.log(p/(1-p)) + np.log(2.))))
    assert_allclose(updated, [2/3, 8/9])
    assert_allclose(updated-p, [1/6, 4/45])
    assert_allclose(np.log(p/(1-p)), [0., np.log(4.)])
    for delta in (0., 10.):
        numerators = np.exp(np.array([0., 0., np.log(2.)]) + delta)
        assert_allclose(numerators/numerators.sum(), [.25, .25, .5])
    for intercept, errors, total, sse in ((3, [-.5, 1, -.5], 0., 1.5), (4, [.5, 2, .5], 3., 4.5)):
        r = x*1.5 + intercept - y
        assert_allclose(r, errors)
        assert_allclose([r.sum(), r @ r], [total, sse])


def check_chapter_variants():
    x = np.ones((2, 2))
    y = np.array([1, 5])
    assert np.linalg.det(x.T @ x) == 0
    for w, intercept in [([0, 3], 3), ([2, 1], 1)]:
        assert np.sum((x @ w-y)**2) == 8
        assert np.array([0, 1]) @ w == intercept
    for strength in [.1, 1, 100]:
        ridge = np.linalg.solve(x.T @ x + strength*np.diag([1, 0]), x.T @ y)
        assert_allclose(ridge, [0, 3], atol=1e-12)
    w = np.array([2, -3])
    assert [w @ row for row in [[1, 1], [-1, -1], [-1, 1]]] == [-1, 1, -5]
    assert_allclose(sigmoid(np.log([4., 2.])), [.8, 2/3])
    likelihood = .8*(1-.3)
    assert_allclose(likelihood, .56)
    assert_allclose(-np.log(likelihood), .5798, atol=5e-5)
    scatter, delta = np.diag([16, 4]), np.array([-2, -2])
    for v, result in [([1, 1], .8), ([-1/8, -1/2], 5/4)]:
        assert (delta @ v)**2/(np.array(v) @ scatter @ v) == result


if __name__ == "__main__":
    check_chapter_variants()
    check_reader_examples()
    check_regression()
    check_discriminants()
    check_logistic()
    check_lda_and_softmax()
    print("ML-03: regression, score rules, logistic, LDA and Softmax all verified")
