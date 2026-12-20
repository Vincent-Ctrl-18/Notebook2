"""Verify the lecture's hard/soft-margin and kernel calculations."""

from math import exp, isclose

import numpy as np
from scipy.optimize import minimize
from sklearn.datasets import load_iris
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


def dual(gram, labels, C=None):
    hessian = gram * np.outer(labels, labels)
    fit = minimize(
        lambda alpha: 0.5 * alpha @ hessian @ alpha - alpha.sum(),
        np.zeros(len(labels)),
        jac=lambda alpha: hessian @ alpha - 1,
        bounds=[(0, C)] * len(labels),
        constraints={"type": "eq", "fun": lambda alpha: labels @ alpha, "jac": lambda alpha: labels},
        method="SLSQP",
        options={"ftol": 1e-12},
    )
    assert fit.success, fit.message
    return fit.x, -fit.fun


def check_distance_and_hard_margin():
    w, b, x = np.array([3, 4]), -5, np.array([2, 1])
    score = w @ x + b
    normal_projection = x - score * w / (w @ w)
    np.testing.assert_allclose(normal_projection, [7 / 5, 1 / 5])
    assert isclose(w @ normal_projection + b, 0, abs_tol=1e-12)
    assert np.linalg.norm(x - normal_projection) == score / np.linalg.norm(w) == 1
    assert 2 / np.linalg.norm(w) == 0.4
    assert (2 * w @ x + 2 * b) / np.linalg.norm(2 * w) == 1
    assert isclose((-5) / np.linalg.norm(w), -1)

    # The constrained minimum is attained at x=z=1, with lambda=-2.
    result = minimize(lambda x: x @ x, [0., 2.], constraints={"type": "eq", "fun": lambda x: x.sum() - 2})
    np.testing.assert_allclose(result.x, [1., 1.], atol=1e-8)
    assert isclose(result.fun, 2)

    points = np.array([[-1, 0], [1, 0], [3, 1], [-3, 1]])
    labels = np.array([-1, 1, 1, -1])
    gram = points @ points.T
    alpha, dual_value = dual(gram, labels)
    np.testing.assert_allclose(alpha, [.5, .5, 0, 0], atol=1e-7)
    weights = (alpha * labels) @ points
    bias = labels[1] - weights @ points[1]
    margins = labels * (points @ weights + bias)
    np.testing.assert_allclose(weights, [1, 0], atol=1e-8)
    assert isclose(bias, 0, abs_tol=1e-8)
    np.testing.assert_allclose(margins, [1, 1, 3, 3])
    scale = 2 / margins.min()
    strict_margins = labels * (points @ (scale * weights) + scale * bias)
    np.testing.assert_allclose(strict_margins, [2, 2, 6, 6])
    assert np.all(strict_margins - 1 > 0)
    np.testing.assert_allclose(alpha * (margins - 1), 0, atol=1e-8)
    assert isclose(0.5 * weights @ weights, dual_value)
    assert isclose(weights @ [-2, 10] + bias, -2)


def check_soft_margin():
    points = np.array([-2, -.5, .5, 2])
    labels = np.array([-1, 1, -1, 1])
    gram = np.outer(points, points)
    for C, expected_alpha, expected_w, expected_slack, expected_objective in (
        (0.5, [.25, .5, .5, .25], .5, [0, 1.25, 1.25, 0], 1.375),
        (0.1, [.1, .1, .1, .1], .3, [.4, 1.15, 1.15, .4], .355),
    ):
        alpha, dual_value = dual(gram, labels, C)
        np.testing.assert_allclose(alpha, expected_alpha, atol=1e-7)
        weight = np.dot(alpha * labels, points)
        assert isclose(weight, expected_w, abs_tol=1e-8)
        free = np.flatnonzero((alpha > 1e-6) & (alpha < C - 1e-6))
        bias = labels[free[0]] - weight * points[free[0]] if len(free) else 0.0
        assert isclose(bias, 0, abs_tol=1e-8)
        margins = labels * (weight * points + bias)
        slack = np.maximum(0, 1 - margins)
        np.testing.assert_allclose(slack, expected_slack, atol=1e-8)
        np.testing.assert_allclose(alpha * (margins - 1 + slack), 0, atol=1e-8)
        np.testing.assert_allclose((C - alpha) * slack, 0, atol=1e-8)
        assert isclose(0.5 * weight ** 2 + C * slack.sum(), dual_value)
        assert isclose(dual_value, expected_objective)
        assert (margins < 0).sum() == 2
        if not len(free):
            assert np.allclose(alpha, C)
            thresholds = labels - weight * points
            lower = max(thresholds[labels < 0])
            upper = min(thresholds[labels > 0])
            np.testing.assert_allclose([lower, upper], [-.4, .4])
            for endpoint in (lower, upper):
                t = labels * (weight * points + endpoint)
                assert np.all(t <= 1 + 1e-8)
                assert isclose(0.5 * weight**2 + C * np.maximum(0, 1 - t).sum(), dual_value)
            for outside in (lower - .01, upper + .01):
                assert np.any(labels * (weight * points + outside) > 1 + 1e-8)
            # At b = 0.4 the fourth sample is on the support plane with alpha = C.
            upper_margins = labels * (weight * points + upper)
            upper_slack = np.maximum(0, 1 - upper_margins)
            np.testing.assert_allclose(upper_margins, [.2, .25, -.55, 1], atol=1e-8)
            np.testing.assert_allclose(upper_slack, [.8, .75, 1.55, 0], atol=1e-8)
            assert isclose(upper_slack.sum(), 3.1)
            assert isclose(alpha[-1], C, abs_tol=1e-8)
    np.testing.assert_allclose(1 - np.array([0, .3, 1, 1.6]), [1, .7, 0, -.6])

    # Duplicate the positive free point. A valid optimum may assign the duplicate zero.
    C = .5
    duplicated_points = np.append(points, points[-1])
    duplicated_labels = np.append(labels, labels[-1])
    alpha = np.array([.25, .5, .5, .25, 0])
    weight = (alpha * duplicated_labels) @ duplicated_points
    bias = duplicated_labels[3] - weight * duplicated_points[3]
    margins = duplicated_labels * (weight * duplicated_points + bias)
    slack = np.maximum(0, 1 - margins)
    assert duplicated_labels @ alpha == 0
    assert np.all((0 <= alpha) & (alpha <= C))
    assert isclose(weight, .5) and isclose(bias, 0, abs_tol=1e-12)
    assert margins[-1] == 1 and slack[-1] == 0 and alpha[-1] == 0
    np.testing.assert_allclose(alpha * (margins - 1 + slack), 0)
    np.testing.assert_allclose((C - alpha) * slack, 0)
    _, optimum = dual(np.outer(duplicated_points, duplicated_points), duplicated_labels, C=C)
    assert isclose(0.5 * weight**2 + C * slack.sum(), optimum)


def quadratic_features(points):
    return np.column_stack((points[:, 0] ** 2, np.sqrt(2) * points.prod(axis=1), points[:, 1] ** 2))


def check_kernel():
    ellipse = np.array([[1., .5], [1., 1.]])
    np.testing.assert_allclose((ellipse ** 2) @ np.array([.25, 1.]), [.5, 1.25])
    np.testing.assert_allclose(np.array([-2, 0, 2]) ** 2 - 1, [3, -1, 3])
    points = np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]])
    labels = np.array([1, -1, -1, 1])
    gram = (points @ points.T) ** 2
    np.testing.assert_allclose(gram, [[4, 0, 0, 4], [0, 4, 4, 0], [0, 4, 4, 0], [4, 0, 0, 4]])
    mapped = quadratic_features(points)
    np.testing.assert_allclose(mapped @ mapped.T, gram, atol=1e-12)
    np.testing.assert_allclose(np.linalg.eigvalsh(gram), [0, 0, 8, 8], atol=1e-12)
    alpha, value = dual(gram, labels, C=1)
    np.testing.assert_allclose(alpha, [1 / 8] * 4)
    bias = labels[0] - (alpha * labels) @ gram[:, 0]
    assert isclose(bias, 0, abs_tol=1e-8)
    assert isclose(value, 0.25)
    np.testing.assert_allclose((alpha * labels) @ gram + bias, labels, atol=1e-8)
    test = np.array([[2, -1], [2, 1], [0, 2]])
    np.testing.assert_allclose((alpha * labels) @ (points @ test.T) ** 2 + bias, [-2, 2, 0], atol=1e-8)
    invalid = np.array([[1, 2], [2, 1]])
    assert np.array([1, -1]) @ invalid @ np.array([1, -1]) == -2
    assert isclose(exp(-0.1 * 4), 0.670320046)
    assert isclose(exp(-5 * 4), 2.061153622438558e-9)
    assert 1 / (2 * 2 ** 2) == (1 / (2 * 1 ** 2)) / 4
    assert exp(-4 / 8) > exp(-4 / 2)


def check_experiment():
    data = load_iris()
    train, test, train_y, test_y = train_test_split(data.data[:, :2], data.target, test_size=.3, random_state=42)
    scaler = StandardScaler().fit(train)
    scaled_train, scaled_test = scaler.transform(train), scaler.transform(test)
    np.testing.assert_allclose(scaled_train.mean(axis=0), 0, atol=1e-12)
    model = SVC(kernel="linear", C=1., random_state=42).fit(scaled_train, train_y)
    predicted = model.predict(scaled_test)
    matrix = confusion_matrix(test_y, predicted)
    np.testing.assert_array_equal(matrix, [[19, 0, 0], [0, 7, 6], [0, 6, 7]])
    assert (predicted == test_y).sum() == 33 and len(test_y) == 45
    assert len(train_y) == 105 and matrix[1, 1] / matrix[1].sum() == 7 / 13


def check_reader_examples():
    check = np.testing.assert_allclose
    X = np.array([[-1., 0.], [1., 0.], [3., 1.], [-3., 1.], [.5, 0.]])
    y = np.array([-1, 1, 1, -1, 1])
    additions = np.array([[2., 0.], [1., 0.], [.5, 0.], [-1., 0.]])
    check(additions @ np.array([1., 0.]), [2., 1., .5, -1.])
    w1, bias = np.linalg.solve([[-1., 1.], [.5, 1.]], [-1., 1.])
    check([w1, bias, -bias/w1, 1/w1], [4/3, 1/3, -.25, .75])
    check(y * (X[:, 0]*w1 + bias), [1., 5/3, 13/3, 11/3, 1.])
    z = np.array([-.5, .5, 1.5])
    check(np.maximum(0., 1-z), [1.5, .5, 0.])
    assert (z < 0).tolist() == [True, False, False]
    gram = np.array([[1., 2.], [2., 1.]])
    c = np.array([1., -1.])
    check(gram @ c, [-1., 1.])
    check(c @ gram @ c, -2.)
    assert (np.linalg.eigvalsh(np.outer(c, c)) >= 0).all()
    xs = labels = np.array([-1., 1., 1.])
    for a in (np.array([.5, .5, 0.]), np.array([.5, .25, .25])):
        w = (a * labels) @ xs
        check([a @ labels, w], [0., 1.])
        check(labels * (w * xs), np.ones(3))
        check(a.sum() - w**2/2, .5*w**2)


def check_chapter_variants():
    xs, y = np.array([1., 3.]), np.array([-1, 1])
    np.testing.assert_allclose((1-.6) * np.array([0, 10, 100]), [0, 4, 40])
    for c, expected_a, value in [(None, .5, .5), (.25, .25, .375)]:
        alpha, optimum = dual(np.outer(xs, xs), y, C=c)
        np.testing.assert_allclose(alpha, [expected_a]*2)
        assert isclose(optimum, value)
        w = (alpha*y) @ xs
        assert isclose(w, 2*expected_a)
        if c is None:
            np.testing.assert_allclose(y - w*xs, [-2, -2])
            assert isclose(w*w/2, value)
        else:
            np.testing.assert_allclose(y - w*xs, [-1.5, -.5])
            for b, expected_t in [(-1., [.5, .5]), (-.75, [.25, .75]), (-1.5, [1, 0]), (-.5, [0, 1])]:
                margin = y*(w*xs+b)
                np.testing.assert_allclose(margin, expected_t, atol=1e-12)
                slack = np.maximum(0, 1-margin)
                assert isclose(slack.sum(), 1) and isclose(w*w/2+c*slack.sum(), value)


if __name__ == "__main__":
    check_chapter_variants()
    check_reader_examples()
    check_distance_and_hard_margin()
    check_soft_margin()
    check_kernel()
    check_experiment()
    print("ML-05 checks passed: primal/dual agreement, KKT, kernels, and the Iris experiment")
