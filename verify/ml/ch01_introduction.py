"""Recompute the array, loss, risk, nearest-neighbor and regression examples."""

import numpy as np


def one_hot(labels, classes):
    return np.eye(classes, dtype=int)[np.asarray(labels)]


def huber(residual, delta):
    absolute = np.abs(residual)
    return np.where(absolute < delta, residual**2 / 2, delta * absolute - delta**2 / 2)


def binary_cross_entropy(label, probability):
    return -label * np.log(probability) - (1 - label) * np.log1p(-probability)


# Example 1.2 and Q2–Q3.
digits = [0, 3, 9]
encoded = one_hot(digits, 10)
assert encoded.shape == (3, 10)
np.testing.assert_array_equal(encoded.argmax(axis=1), digits)
np.testing.assert_array_equal(encoded.sum(axis=1), [1, 1, 1])
image = np.arange(3 * 224 * 224).reshape(3, 224, 224)
horizontal = np.flip(image, axis=2)
vertical = np.flip(image, axis=1)
assert horizontal.shape == vertical.shape == (3, 224, 224)
assert horizontal[2, 40, 12] == image[2, 40, 211]
assert vertical[2, 40, 12] == image[2, 183, 12]
assert np.stack([image] * 8).shape == (8, 3, 224, 224)
assert np.arange(1, 10).reshape(3, 3).shape == (3, 3)
assert np.arange(1, 19).reshape(2, 3, 3).shape == (2, 3, 3)
assert np.prod([2, 2, 2, 2]) == 16
batch = np.arange(4 * 3 * 20 * 30).reshape(4, 3, 20, 30)
assert batch.ndim == 4 and np.flip(batch, axis=3)[1, 2, 18, 0] == batch[1, 2, 18, 29]
data = np.ones((12, 3))
targets = one_hot(np.arange(12) % 4, 4)
assert data.shape == (12, 3) and targets.shape == (12, 4)
np.testing.assert_array_equal(targets[2], [0, 0, 1, 0])

# Example 1.3.
def matches(rule, sample):
    return all(given == "*" or given == actual for given, actual in zip(rule, sample, strict=True))

sample = ("青绿", "蜷缩", "沉闷")
assert matches(("青绿", "蜷缩", "*"), sample)
assert not matches(("青绿", "蜷缩", "浊响"), sample)

# Examples 1.4–1.5 and Q5–Q7.
error = 5 - 3
assert abs(error) == 2 and error**2 == 4
np.testing.assert_allclose(huber(error, 1), 1.5)
np.testing.assert_allclose(binary_cross_entropy(1, 0.8), 0.2231435513142097)
np.testing.assert_allclose(np.maximum(0, 1 - 0.6), 0.4)
np.testing.assert_allclose(np.exp(-0.6), 0.5488116360940264)
np.testing.assert_allclose(huber(np.array([0.5, 1.0]), 1), [0.125, 0.5])
np.testing.assert_allclose(binary_cross_entropy(0, 0.2), 0.2231435513142097)
np.testing.assert_allclose(np.maximum(0, 1 - (-1) * 0.4), 1.4)
risk = np.mean((np.array([[2, 4], [1, 3]]) - [2, 4])**2, axis=1)
np.testing.assert_array_equal(risk, [0, 1])
structural = risk + 0.5 * np.array([3, 0.5])
np.testing.assert_allclose(structural, [1.5, 1.25])
assert risk.argmin() == 0 and structural.argmin() == 1
squared = (np.array([2, 3, 3]) - [1, 3, 5])**2
np.testing.assert_array_equal(squared, [1, 0, 4])
np.testing.assert_allclose(squared.mean(), 5 / 3)

# Examples 1.6–1.7 and Q8, Q10.
points = np.array([[1, 0], [0, 2], [3, 0], [4, 0]])
labels = np.array(["A", "B", "A", "B"])
outputs = np.array([4, 8, 12, 16])
distances = np.linalg.norm(points, axis=1)
np.testing.assert_array_equal(distances, [1, 2, 3, 4])
order = np.argsort(distances)
for k, expected in ((3, 8), (1, 4)):
    indices = order[:k]
    values, counts = np.unique(labels[indices], return_counts=True)
    assert values[counts.argmax()] == "A"
    assert outputs[indices].mean() == expected

pupils = np.array([30000, 50000, 40000])
np.testing.assert_allclose(4.91e-5 * pupils, [1.473, 2.455, 1.964])
np.testing.assert_allclose(4.85 + 4.91e-5 * pupils, [6.323, 7.305, 6.814])


def check_visual_examples():
    # Three mail records, and the order of pixels under each flip.
    records = np.array([[1, 0], [4, 3], [2, 1]])
    assert records.shape == (3, 2) and records[1, 0] == 4
    pixels = np.arange(1, 7).reshape(2, 3)
    np.testing.assert_array_equal(pixels[:, ::-1], [[3, 2, 1], [6, 5, 4]])
    np.testing.assert_array_equal(pixels[::-1], [[4, 5, 6], [1, 2, 3]])
    # Textbook table 1.1 with one value or a wildcard in each position.
    from itertools import product

    rules = list(product(["青绿", "乌黑", "浅白", "*"], ["蜷缩", "稍蜷", "硬挺", "*"],
                         ["清脆", "沉闷", "浊响", "*"]))
    observations = [
        (("青绿", "蜷缩", "浊响"), True),
        (("乌黑", "蜷缩", "浊响"), True),
        (("青绿", "硬挺", "清脆"), False),
        (("乌黑", "稍蜷", "沉闷"), False),
    ]
    for (fruit, good), count in zip(observations, [8, 4, 3, 3], strict=True):
        rules = [r for r in rules if matches(r, fruit) == good]
        assert len(rules) == count
    assert set(rules) == {("*", "蜷缩", "*"), ("*", "*", "浊响"), ("*", "蜷缩", "浊响")}
    assert sum(matches(r, sample) for r in rules) == 1
    e = np.array([[0, 4], [2, 2]])
    np.testing.assert_allclose(np.abs(e).mean(axis=1), [2, 2])
    np.testing.assert_allclose((e**2).mean(axis=1), [8, 4])


def check_chapter_variants():
    links = np.array([1, 4, 2])
    labels = np.array([0, 1, 0])
    thresholds = np.array([2, 3, 4])
    predictions = links >= thresholds[:, None]
    np.testing.assert_array_equal(predictions, [[0, 1, 1], [0, 1, 0], [0, 1, 0]])
    errors = (predictions != labels).sum(axis=1)
    assert errors.tolist() == [1, 0, 0] and errors[0]/len(labels) == 1/3
    assert np.array([.5, .2, .3]) @ (predictions[0] != labels) == .3
    best = thresholds[errors == errors.min()]
    assert max(best) == 4 and (3 >= best).tolist() == [True, False]
    np.testing.assert_allclose([binary_cross_entropy(y, .8) for y in (1, 0)], [.2231, 1.6094], atol=5e-5)
    risk, penalty = np.array([0, 1]), np.array([3, .5])
    switch = (risk[1]-risk[0])/(penalty[0]-penalty[1])
    assert switch == .4
    np.testing.assert_allclose(risk + .2*penalty, [.6, 1.1])
    np.testing.assert_allclose(risk + switch*penalty, [1.2, 1.2])
    assert (risk + .5*penalty).argmin() == 1


check_chapter_variants()
check_visual_examples()
print("Lecture 1: tensor axes, one-hot, loss and risk, kNN and predictions passed.")
