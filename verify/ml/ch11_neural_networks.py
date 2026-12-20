"""Recalculate the numeric examples and self-tests in lecture 11."""

import numpy as np
from numpy.testing import assert_allclose


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def perceptron(samples, rate=1):
    weight = np.zeros(samples.shape[1])
    margins = []
    weights = []
    for _ in range(20):
        corrections = 0
        for sample in samples:
            margin = weight @ sample
            margins.append(margin)
            if margin <= 0:
                weight = weight + rate * sample
                corrections += 1
            weights.append(weight.copy())
        if corrections == 0:
            return np.array(margins), np.array(weights)
    raise AssertionError("Perceptron did not converge on the separable slide data")


def softmax(logits):
    scores = np.exp(logits - np.max(logits))
    return scores / scores.sum()


def cross_entropy(target, probability):
    return -np.inner(target, np.log(probability))


def normalize_batch(batch, scale, shift):
    mean = np.mean(batch)
    variance = np.var(batch)
    standardized = (batch - mean) / np.sqrt(variance)
    return mean, variance, standardized, scale * standardized + shift


def central_diff(fn, value, h=1e-5):
    return (fn(value + h) - fn(value - h)) / (2 * h)


# 11.1–11.3: activation, the full margin/weight table, and a parameter count.
net = np.inner([1, 2], [1, -1]) - (-1)
assert net == 0
assert_allclose([sigmoid(net), central_diff(sigmoid, net)], [0.5, 0.25])
# Validate the tangent at every stop of the figure against finite differences.
positions = np.arange(-50, 51) / 10
outputs = sigmoid(positions)
assert_allclose(outputs * (1 - outputs), central_diff(sigmoid, positions), atol=1e-9)
data = np.array([[0, 0, 1], [0, 1, 1], [-1, 0, -1], [-1, -1, -1]])
margins, steps = perceptron(data)
assert_allclose(margins, [0, 1, -1, 1, 0, 1, 0, 2, 0, 1, 1, 1, 1, 1, 1, 1])
assert_allclose(
    steps, [(0, 0, 1)] * 2 + [(-1, 0, 0)] * 2 + [(-1, 0, 1)] * 2
    + [(-2, 0, 0)] * 2 + [(-2, 0, 1)] * 8,
)
assert -steps[-1, 2] / steps[-1, 0] == 0.5
assert_allclose(data @ steps[-1], [1, 1, 1, 1])
assert (2 + 1) * 3 + (3 + 1) == 13
assert_allclose(sigmoid(np.inner([2, 1], [0.5, -1]) + 1), 0.731059, atol=5e-7)

# 11.4–11.5: full analytic matrices checked against finite differences.
x = np.array([0.05, 0.10])
y = np.array([0.01, 0.99])
v = np.array([[0.15, 0.25], [0.20, 0.30]])
w = np.array([[0.40, 0.50], [0.45, 0.55]])
hidden_net = x @ v + 0.35
hidden = sigmoid(hidden_net)
out_net = hidden @ w + 0.60
out = sigmoid(out_net)
loss_parts = (out - y) ** 2 / 2
out_delta = (out - y) * out * (1 - out)
hidden_delta = (w @ out_delta) * hidden * (1 - hidden)
assert_allclose(hidden_net, [0.3775, 0.3925])
assert_allclose(hidden, [0.593270, 0.596884], atol=5e-7)
assert_allclose(out_net, [1.105906, 1.224921], atol=5e-7)
assert_allclose(out, [0.751365, 0.772928], atol=5e-7)
assert_allclose(loss_parts, [0.274811, 0.023560], atol=5e-7)
assert_allclose(loss_parts.sum(), 0.29837110876)
assert_allclose(out_delta, [0.138499, -0.038098], atol=5e-7)
assert_allclose(hidden_delta, [0.00877135, 0.00995426], atol=5e-8)
hidden_branches = w[0, :] * out_delta
assert_allclose([*hidden_branches, hidden_branches.sum(), hidden[0] * (1 - hidden[0])],
                [0.055399, -0.019049, 0.036350, 0.241301], atol=5e-7)
grad_v = np.outer(x, hidden_delta)
grad_w = np.outer(hidden, out_delta)
assert_allclose([grad_w[0, 0], grad_v[0, 0]], [0.082167041, 0.000438568], atol=5e-10)
assert_allclose([w[0, 0] - 0.5 * grad_w[0, 0], v[0, 0] - 0.5 * grad_v[0, 0]],
                [0.358916, 0.149781], atol=5e-7)


def squared_loss(v, w):
    prediction = sigmoid(sigmoid(x @ v + 0.35) @ w + 0.60)
    return np.sum((prediction - y) ** 2) / 2


for matrix, expected, along_output in [(v, grad_v, False), (w, grad_w, True)]:
    for idx in np.ndindex(matrix.shape):
        move = np.zeros_like(matrix)
        move[idx] = 1
        if along_output:
            actual = central_diff(lambda e: squared_loss(v, w + e * move), 0)
        else:
            actual = central_diff(lambda e: squared_loss(v + e * move, w), 0)
        assert_allclose(actual, expected[idx], atol=1e-9)

# 11.6–11.7: sigmoid+BCE, thresholds and the computation graph.
h = sigmoid(0.5)
p = sigmoid(0.4 * h)
g = 1 - p
e = h * (1 - h) * 0.4 * g
updates = 0.1 * np.array([g * h, e, -g, -e])
assert_allclose([h, p, g, e], [0.622459, 0.561926, 0.438074, 0.041180], atol=5e-7)
assert_allclose(updates, [0.027268, 0.004118, -0.043807, -0.004118], atol=5e-7)
params = np.array([0.4, 0.5, 0, 0])


def binary_loss(params):
    wo, vi, theta, gamma = params
    return -np.log(sigmoid(wo * sigmoid(vi - gamma) - theta))


for axis, step in zip(np.eye(4), updates):
    assert_allclose(central_diff(lambda d: binary_loss(params + d * axis), 0), -step / 0.1)
assert_allclose(central_diff(lambda weight: 1 / (np.exp(-weight) + 1), 0), 0.25)

# 11.8–11.10: first gradient step by batch size, softmax, and momentum.
grad = np.array([1, -3, 5, 1])
assert_allclose([1 - 0.1 * grad[:size].mean() for size in (4, 1, 2)], [0.9, 0.9, 1.1])
assert [int(np.ceil(len(grad) / size)) for size in (4, 1, 2)] == [1, 4, 2]
logits = np.array([np.log(2), 0, 0])
target = np.array([0, 1, 0])
prediction = softmax(logits)
assert_allclose(prediction, [0.5, 0.25, 0.25])
assert_allclose(cross_entropy(target, prediction), np.log(4))
assert_allclose(prediction - target, [0.5, -0.75, 0.25])
for axis, delta in zip(np.eye(3), prediction - target):
    assert_allclose(
        central_diff(lambda d: cross_entropy(target, softmax(logits + d * axis)), 0),
        delta,
    )
assert_allclose(np.power([0.25, 2], 10), [9.536743164e-7, 1024])
average = 0
parameter = 1
for grad, expected_average, expected_parameter in [(4, 0.4, 0.96), (-2, 0.16, 0.944)]:
    average = 0.9 * average + 0.1 * grad
    parameter -= 0.1 * average
    assert_allclose([average, parameter], [expected_average, expected_parameter])

# 11.11–11.12: label smoothing and batch normalization.
prediction = np.array([0.30, 0.60, 0.05, 0.01, 0.03, 0.01])
target = np.eye(6)[1]
smooth = (1 - 0.3) * target + 0.3 / 6
assert_allclose(smooth, [0.05, 0.75, 0.05, 0.05, 0.05, 0.05])
assert_allclose(-smooth * np.log(prediction),
                [0.060199, 0.383119, 0.149787, 0.230259, 0.175328, 0.230259], atol=5e-7)
assert_allclose([cross_entropy(target, prediction), cross_entropy(smooth, prediction)],
                [0.510825624, 1.228949385], atol=1e-9)
mean, var, z, transformed = normalize_batch([1, 3, 5], 2, 1)
assert_allclose([mean, var, z.mean(), z.var()], [3, 8/3, 0, 1])
assert_allclose(z, [-1.224745, 0, 1.224745], atol=5e-7)
assert_allclose(transformed, [-1.449490, 1, 3.449490], atol=5e-7)

# Q1–Q5: the input transform, derivatives, collapsed layer, modified W and count.
net = np.inner([2, -1], [0.5, -2]) - 2
assert [net, -2, max(net, 0)] == [1, -2, 1]
assert_allclose([sigmoid(0), central_diff(sigmoid, 0), np.tanh(0), central_diff(np.tanh, 0)],
                [0.5, 0.25, 0, 1])
assert -3 * (2 * 2 + 1) + 4 == -6 * 2 + 1 == -11
sample = -np.append([1, 2], 1)
initial = np.zeros(3)
assert initial @ sample == 0
assert_allclose(initial + 0.5 * sample, [-0.5, -1, -0.5])
assert (3 + 1) * 4 + (4 + 1) * 2 == 26
assert_allclose(np.mean([[0, 0], [1, 1]], axis=0), np.mean([[0, 1], [1, 0]], axis=0))

# Q6–Q8: an independent finite difference and hidden path aggregation.
loss = lambda z: (sigmoid(z) - 1) ** 2 / 2
delta = central_diff(loss, 0)
assert_allclose([delta, -0.1 * 2 * delta, -0.1 * delta], [-0.125, 0.025, 0.0125])
paths = np.array([0.4, 0.6]) * [0.2, -0.1]
assert_allclose(paths, [0.08, -0.06])
hidden_signal = paths.sum() * 0.5 * (1 - 0.5)
assert_allclose([hidden_signal, 2 * hidden_signal], [0.005, 0.01])
g = 1 - 0.2
assert_allclose([g, 0.1 * g * 0.5, -0.1 * g], [0.8, 0.04, -0.08])

# Q9–Q13: batch sizing, softmax, Adam moments, validation, label smoothing, BN.
assert divmod(103, 20) == (5, 3)
assert int(np.ceil(103 / 20)) == 6
assert_allclose(-0.1 * np.mean([1, 2, -6]), 0.1)
prediction = softmax(np.zeros(3))
assert_allclose([cross_entropy(np.eye(3)[2], prediction), *prediction], [np.log(3), 1/3, 1/3, 1/3])
assert_allclose(prediction - np.eye(3)[2], [1/3, 1/3, -2/3])
moments = np.zeros(2)
for grad, expected in [(2, [1, 2]), (-2, [-0.5, 3])]:
    moments = 0.5 * (moments + [grad, grad**2])
    assert_allclose(moments, expected)
assert_allclose(1 - 0.1 * moments[0] / np.sqrt(moments[1]), 1.028868, atol=5e-7)
assert np.argmin([0.4, 0.25, 0.3]) + 1 == 2
assert_allclose(0.8 * np.eye(4)[2] + 0.2 / 4, [0.05, 0.05, 0.85, 0.05])
mean, var, z, transformed = normalize_batch([2, 4], 3, -1)
assert_allclose([mean, var], [3, 1])
assert_allclose(z, [-1, 1])
assert_allclose(transformed, [-4, 2])


def check_reader_examples():
    assert_allclose(.6*np.array([2.,-1.]), [1.2,-.6])
    inputs = np.array([[0,0],[1,0],[0,1],[1,1],[.5,.5]])
    net = inputs @ np.array([[1.,-1.],[-1.,1.]]) - .5
    assert_allclose(net, [[-.5,-.5],[.5,-1.5],[-1.5,.5],[-.5,-.5],[-.5,-.5]])
    result = (net>=0).sum(axis=1) >= .5
    assert result.tolist() == [False, True, True, False, False]
    assert (inputs[:4,0] != inputs[:4,1]).tolist() == result[:4].tolist()
    assert (2+1)*2+(2+1)*2 == 12
    def loss_parts_at(w1):
        vh = np.array([[w1,.25],[.2,.3]])
        wo = np.array([[.4,.5],[.45,.55]])
        pred = sigmoid(sigmoid(np.array([.05,.1]) @ vh + .35) @ wo + .6)
        return (pred-np.array([.01,.99]))**2 / 2
    checks = np.stack([loss_parts_at(w1) for w1 in (.149,.151)])
    assert_allclose(checks, [[.274810414777, .023560255414], [.274811751569,.023559795758]],
                    atol=5e-13, rtol=0)
    assert_allclose(checks.sum(axis=1), [.298370670191, .298371547326], atol=5e-13, rtol=0)
    assert_allclose(central_diff(lambda z: loss_parts_at(z).sum(), .15, .001), .000438568,
                    atol=5e-10)
    p = .01
    logit = np.log(p/(1-p))
    derivatives = [central_diff(lambda t: .5*(sigmoid(t)-1)**2, logit),
                   central_diff(lambda t: -np.log(sigmoid(t)), logit)]
    assert_allclose(derivatives, [-.009801, -.99])
    assert_allclose(.99-np.array([1.,.95]), [-.01,.04])
    local = np.array([0.,2.,1.,-1.])
    assert_allclose(-.3*local, [0.,-.6,-.3,.3])
    assert_allclose(-.1*(-.3*local), [0.,.06,.03,-.03])


def check_chapter_variants():
    v = np.arange(1., 7.).reshape(3, 2)
    x = np.array([1., 2., 3.])
    assert (v.T @ x)[1] == sum(v[i, 1]*x[i] for i in range(3))
    def path_loss(w, targets):
        return .5*np.sum((sigmoid(2*w)-np.array(targets))**2)
    for targets, value, gradient in [([1], .125, -.25), ([0, 1], .25, 0.), ([0, 0], .25, .5)]:
        assert_allclose(path_loss(0., targets), value)
        assert_allclose(central_diff(lambda w: path_loss(w, targets), 0.), gradient, atol=1e-9)
    for order, states in [([2., -2.], [1., -.5]), ([-2., 2.], [-1., .5])]:
        assert np.mean(-np.array(order)) == 0
        w = 0.
        for y, expected in zip(order, states):
            w -= .5*(w-y)
            assert w == expected
    g = softmax(np.array([np.log(2), 0, 0])) - [0, 1, 0]
    assert_allclose(g.sum(), 0, atol=1e-12)


check_chapter_variants()
check_reader_examples()
print("ML-11: activation, all numeric examples and self-tests verified.")
