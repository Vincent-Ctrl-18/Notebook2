"""NumPy recomputation of the numeric examples and self-tests in lecture 8."""
from pathlib import Path
import re

import numpy as np
from numpy.testing import assert_allclose


def axes(matrix):
    values, vectors = np.linalg.eigh(matrix)
    return values[::-1], vectors[:, ::-1]


def pca(x):
    mean = x.mean(axis=1, keepdims=True)
    centered = x - mean
    values, vectors = axes(centered @ centered.T / x.shape[1])
    return mean, centered, values, vectors


chapter = Path(__file__).resolve().parents[2] / "docs/ml/ch08-dimensionality-reduction.md"
sample_text = re.search(r'data-pca-axis data-samples="([^"]+)"', chapter.read_text(encoding="utf-8"))[1]
preview_samples = np.array([list(map(int, pair.split(","))) for pair in sample_text.split()]).T
preview_mean, preview_centered, preview_values, _ = pca(preview_samples)
assert_allclose(preview_mean, 0)
assert_allclose(preview_values, [4.5, .5])
for angle, expected in ((-45, (.5, 4.5)), (0, (2.5, 2.5)), (45, (4.5, .5))):
    radians = np.deg2rad(angle)
    axis = np.array([np.cos(radians), np.sin(radians)])
    coefficients = axis @ preview_centered
    residual = preview_centered - np.outer(axis, coefficients)
    measured = (np.mean(coefficients ** 2), np.mean(np.sum(residual ** 2, axis=0)))
    assert_allclose(measured, expected)


def shortest_paths(adjacency):
    distance = adjacency.copy()
    for i in range(len(distance)):
        distance = np.minimum(distance, distance[:, i, None] + distance[None, i, :])
    return distance


def mds(distance):
    h = np.eye(len(distance)) - np.ones_like(distance) / len(distance)
    gram = -0.5 * h @ (distance ** 2) @ h
    values, vectors = axes(gram)
    vector = vectors[:, 0]
    if vector[-1] < 0:
        vector = -vector
    return gram, values[0], vector * np.sqrt(values[0])


def scatter(classes):
    means = classes.mean(axis=1)
    within = ((classes - means[:, None]) ** 2).mean()
    between = np.var(means)
    return classes.mean(), within, between, np.var(classes)


# 8.1–8.2: shape features and the class/total scatter identity.
r, a, b = 2, 1, 4
circle = [np.pi * r**2, 2*np.pi*r, 2*r]
strip = [a*b, 2*(a+b), min(a,b)]
assert_allclose(circle, [4*np.pi, 4*np.pi, 4])
assert_allclose(strip, [4, 10, 1])
assert_allclose([circle[2]**2/circle[0], strip[2]**2/strip[0]], [4/np.pi, 1/4])
for scale in (0.5, 2, 5):
    assert_allclose((scale*circle[2])**2 / (scale**2*circle[0]), 4/np.pi)
assert_allclose(np.ones(2) @ [1,3] / np.sqrt(2), 2*np.sqrt(2))
assert_allclose(scatter(np.array([[-1,1],[3,5]])), [2,1,4,5])
one = np.array([-1,1])
pairwise = (one[:, None] - one) ** 2
assert pairwise.mean() == 2
assert pairwise[np.nonzero(pairwise)].mean() == 4
assert_allclose(2**2 / np.array([4, 2]), [1,2])

# 8.3: K-L source data, PCA source data, and source four-subject matrix.
points = np.array([[2,2,3],[2,3,3]])
both = np.column_stack([points, -points])
raw = both @ both.T / both.shape[1]
assert_allclose(raw, np.array([[17,19],[19,22]]) / 3)
values, vectors = axes(raw)
main = np.abs(vectors[:,0])
assert_allclose(values, [12.88792263, 0.11207737])
assert_allclose(main, [0.65937299, 0.75181597])
assert_allclose(main @ both, [2.82238, 3.57419, 4.23357, -2.82238, -3.57419, -4.23357], atol=5e-6)
assert_allclose(axes(np.array([[5.7,6.3],[6.3,7.3]]))[0], [12.85059052,.14940948], atol=5e-5)
points = np.array([[-1,-1,0,2,0],[-2,0,0,1,1]])
mean, centered, values, vectors = pca(points)
assert_allclose(mean, np.zeros((2,1)))
assert_allclose(centered @ centered.T / 5, [[6/5,4/5],[4/5,6/5]])
assert_allclose(values, [2,.4])
main = np.abs(vectors[:,0])
projection = main @ centered
assert_allclose(projection, np.array([-3,-1,0,3,1])/np.sqrt(2))
reconstructed = np.outer(main, projection)
assert_allclose(reconstructed[:,0], [-1.5,-1.5])
assert_allclose(np.sum((points[:,0] - reconstructed[:,0])**2), .5)
mean_reconstruction_error = np.mean(np.sum((points - reconstructed)**2, axis=0))
assert_allclose(mean_reconstruction_error, .4)
sample_count = centered.shape[1]
unbiased_covariance = centered @ centered.T / (sample_count - 1)
unbiased_trace_gap = np.trace(unbiased_covariance) - main @ unbiased_covariance @ main
assert_allclose((sample_count - 1) / sample_count * unbiased_trace_gap,
                mean_reconstruction_error)
assert_allclose(values[0]/values.sum(), 5/6)
correlation = np.array([
    [1,.44,.29,.33], [.44,1,.35,.32], [.29,.35,1,.60], [.33,.32,.60,1]
])
values, vectors = axes(correlation)
assert_allclose(values, [2.17016506,.87100546,.56617908,.39265040])
rates = np.cumsum(values) / values.sum()
assert_allclose(rates[:2], [.5425413,.76029263], atol=1e-8)
assert np.argmax(rates > .75) + 1 == 2
assert_allclose(np.abs(vectors[2:,0]) * np.sqrt(values[0]), [0.77892661,0.78234444])

# 8.6: centering the Gram matrix and constructing a unit feature axis.
train = np.array([-1., 1.])
k = np.outer(train, train)
values, vectors = axes(k)
assert_allclose(values, [2,0])
v = vectors[:,0]
if v[-1] < 0:
    v = -v
alpha = v / np.sqrt(values[0])
assert_allclose(alpha, [-.5,.5])
assert_allclose(np.outer(train, train), [[1,-1],[-1,1]])
assert_allclose(alpha @ (2*train), 2)
assert (np.inner([1,2],[2,1])+1)**2 == 25

# Noncentered nonlinear features distinguish H @ K0 @ H from the original Gram matrix.
training_inputs = np.array([0., 1., 3.])
features = np.stack([training_inputs, training_inputs**2])
training_mean = features.mean(axis=1, keepdims=True)
features_centered = features - training_mean
sample_count = training_inputs.size
centering = np.eye(sample_count) - np.ones((sample_count, sample_count)) / sample_count
gram_raw = features.T @ features
gram_centered = centering @ gram_raw @ centering
assert_allclose(gram_centered, features_centered.T @ features_centered)
kernel_values, kernel_vectors = axes(gram_centered)
positive = kernel_values > 1e-10
coefficients = kernel_vectors[:, positive] / np.sqrt(kernel_values[positive])
feature_axes = features_centered @ coefficients
covariance = features_centered @ features_centered.T / sample_count
assert_allclose(feature_axes.T @ feature_axes, np.eye(feature_axes.shape[1]), atol=1e-12)
assert_allclose(covariance @ feature_axes, feature_axes * (kernel_values[positive] / sample_count))
new_features = np.array([2., 4.])
raw_kernel_column = features.T @ new_features
centered_kernel_column = centering @ (raw_kernel_column - gram_raw.mean(axis=1))
assert_allclose(coefficients.T @ centered_kernel_column,
                feature_axes.T @ (new_features - training_mean[:, 0]))

# 8.7–8.8: Isomap and MDS walk through to the recovered distances.
distance = shortest_paths(np.array([[0,1,np.inf],[1,0,2],[np.inf,2,0]]))
assert_allclose(distance, [[0,1,3],[1,0,2],[3,2,0]])
assert_allclose((distance**2).mean(axis=1), np.array([10,5,13])/3)
assert_allclose((distance**2).mean(), 28/9)
gram, value, z = mds(distance)
assert_allclose(gram, np.array([[16,4,-20],[4,1,-5],[-20,-5,25]])/9)
assert_allclose(value,14/3)
assert_allclose(z, np.array([-4,-1,5])/3)
assert_allclose(np.abs(z[:,None]-z), distance)

# Q1–Q7: scale invariance, metrics, eigenvalues and scores.
assert 12 / 3 == (12 * 2) / (3 * 2)
diff = np.array([4,1]) - [1,-3]
assert_allclose(
    [np.linalg.norm(diff), np.linalg.norm(diff,ord=1),
     np.sqrt(diff @ np.linalg.solve(np.diag([9,4]),diff))], [5,7,np.sqrt(5)],
)
assert_allclose(scatter(np.array([[0,2],[4,6]])), [3,1,4,5])
assert_allclose((1-4)**2 / np.array([3,9]), [3,1])
values, vectors = axes(np.diag([1,9,4]))
assert_allclose(values, [9,4,1])
assert_allclose(np.abs(vectors[:,:2]) .T @ [2,3,5], [3,5])
mean, centered, values, vectors = pca(np.array([[1,3],[3,5]]))
assert_allclose(mean[:,0], [2,4])
assert_allclose(centered @ centered.T / 2, np.ones((2,2)))
assert_allclose(values, [2,0])
assert_allclose(np.abs(vectors[:,0]) @ centered, [-np.sqrt(2),np.sqrt(2)])
spectrum = np.array([6,2,1,1])
keep = np.argmax(np.cumsum(spectrum)/spectrum.sum() >= .8) + 1
assert keep == 2 and spectrum[keep:].sum() == 2

# Q8: an axial LDA direction needs conditions on both means and within-class scatter.
vertical_axis = np.linalg.solve(np.diag([100, .02]), [0, 2])
assert_allclose(vertical_axis, [0, 100])
within_class = np.array([[100, -1], [-1, .02]])
half_mean_gap = np.ones(2)
total_covariance = within_class + np.outer(half_mean_gap, half_mean_gap)
assert_allclose(total_covariance, np.diag([101, 1.02]))
assert_allclose(np.linalg.solve(within_class, 2 * half_mean_gap), [2.04, 202])

# Q9–Q12: kernel projection, shortest paths, LLE weights, and two-point MDS.
coeff = np.array([1,-1]) / (np.sqrt(2) * np.sqrt(8))
assert_allclose(coeff, [.25,-.25])
assert_allclose(coeff @ [2,-2], 1)
matrix = np.array([[0,2,np.inf],[2,0,5],[np.inf,5,0]])
assert shortest_paths(matrix)[0,2] == 7
matrix[1,2] = matrix[2,1] = np.inf
assert np.isinf(shortest_paths(matrix)[0,2])
assert_allclose(np.linalg.solve([[-2,1],[1,1]],[0,1]), [1/3,2/3])
gram, value, z = mds(np.array([[0,4],[4,0]]))
assert_allclose(gram, [[4,-4],[-4,4]])
assert_allclose(value,8)
assert_allclose(z, [-2,2])


def check_reader_examples():
    points = np.array([[3, 1], [5, 3], [1, 3], [3, 5]])
    assert_allclose(points @ np.array([-1., 1.])/np.sqrt(2.), np.sqrt(2.)*np.array([-1, -1, 1, 1]))
    assert_allclose(1000/10**6, .001)
    X = np.array([[10., 10.], [-1., 1.]])
    mean = X.mean(axis=1, keepdims=True)
    centered = X-mean
    assert_allclose(X @ X.T/2, np.diag([100., 1.]))
    assert_allclose(centered @ centered.T/2, np.diag([0., 1.]))
    assert_allclose(mean + np.diag([0., 1.]) @ centered, X)
    X = np.array([(x,y) for y in (-2.,-1.,1.,2.) for x in (-4.,4.)]).T
    covariance = X @ X.T / 8
    assert_allclose(covariance, np.diag([16., 2.5]))
    assert_allclose(X[:, :4].mean(axis=1), [0., -1.5])
    assert_allclose(X[:, 4:].mean(axis=1), [0., 1.5])
    assert round(100 * 16/np.trace(covariance), 2) == 86.49
    for v in (-4.,4.):
        assert (X[1, X[0] == v] > 0).sum() == 2
    x = np.array([2.,4.])
    H = np.eye(2)-np.ones((2, 2))/2
    K0 = np.outer(x, x)
    assert_allclose(K0.mean(axis=1), [6., 12.])
    assert_allclose(H @ K0 @ H, [[1.,-1.], [-1.,1.]])
    k0 = 5*x
    kc = H @ (k0-K0.mean(axis=1))
    alpha = np.array([-.5,.5])
    assert_allclose(kc, [-2., 2.])
    assert_allclose([alpha @ kc, alpha @ k0], [2., 5.])
    base = np.diag([4., 1.])
    scale = np.diag([1., 100.])
    scaled = scale @ base @ scale
    assert_allclose(scaled, np.diag([4.,10000.]))
    for matrix in (base, scaled):
        inv_std = np.diag(np.diag(matrix)**(-.5))
        assert_allclose(inv_std @ matrix @ inv_std, np.eye(2))


def check_chapter_variants():
    pairs = np.array([[1., 2., 3.], [1., 2., 1.]])
    mu, centered, _, _ = pca(pairs)
    assert_allclose(mu[:, 0], [2., 4/3])
    assert_allclose(np.prod(centered, axis=0), [1/3, 0, -1/3])
    assert_allclose(centered @ centered.T / 3, np.diag([2/3, 2/9]), atol=1e-15)
    assert np.mean(pairs[1] == 2) == 1/3 and np.all(pairs[1, pairs[0] == 2] == 2)
    points = np.array([[-1., -1, 0, 2, 0], [-2., 0, 0, 1, 1]])
    translated = points + np.array([[10], [1]])
    mean, centered, values, _ = pca(translated)
    assert_allclose(mean.ravel(), [10, 1])
    assert_allclose(centered, points)
    for sign in [1, -1]:
        u = sign*np.ones(2)/np.sqrt(2)
        coord = u @ centered
        assert_allclose(np.var(coord), values[0])
        assert_allclose(np.var(2*coord), 4*values[0])
        assert_allclose(coord[0], -sign*3/np.sqrt(2))
        recon = mean[:, 0] + u*coord[0]
        assert_allclose(recon, [8.5, -.5])
        assert_allclose(np.sum((translated[:, 0] - recon)**2), .5)
    weights = np.array([2/3, 1/3])
    assert_allclose([weights @ np.array([0, 3]), weights @ np.array([6, 9])], [1, 7])


check_chapter_variants()
check_reader_examples()
print("ML-08: scatter, K-L, PCA, KPCA, graph paths, LLE and MDS verified.")
