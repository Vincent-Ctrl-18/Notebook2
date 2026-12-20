"""Recompute pair metrics, assignments, EM and linkage for chapter 9."""

from collections import deque
from itertools import combinations

import numpy as np
from numpy.testing import assert_allclose


def pair_counts(actual, reference):
    pairs = np.zeros((2, 2), dtype=int)
    for i, j in combinations(range(len(actual)), 2):
        pairs[int(actual[i] != actual[j]), int(reference[i] != reference[j])] += 1
    return pairs.ravel()


def internal_scores(groups):
    intra = [np.abs(group[:, None] - group) for group in groups]
    average = [np.mean(matrix[np.triu_indices(len(matrix), k=1)]) for matrix in intra]
    diam = max(matrix.max() for matrix in intra)
    center = np.array([group.mean() for group in groups])
    dbi = np.mean([max((average[i] + average[j]) / abs(center[i] - center[j])
                       for j in range(len(groups)) if i != j) for i in range(len(groups))])
    gap = min(np.abs(left[:, None] - right).min() for left, right in combinations(groups, 2))
    return dbi, gap / diam


def dbscan(points, eps, minimum):
    mask = np.abs(points[:, None] - points) <= eps
    core = set(np.flatnonzero(mask.sum(axis=1) >= minimum))
    candidates, unseen = set(core), set(range(len(points)))
    clusters = []
    while candidates:
        seed = min(candidates)
        before = set(unseen)
        unseen.remove(seed)
        queue = deque([seed])
        while queue:
            point = queue.popleft()
            if point in core:
                added = unseen.intersection(np.flatnonzero(mask[point]))
                unseen.difference_update(added)
                queue.extend(sorted(added))
        cluster = before - unseen
        candidates.difference_update(cluster)
        clusters.append(cluster)
    return core, clusters, unseen


def linkage_matrix(distances, groups, link):
    return np.array([[link(distances[np.ix_(left, right)]) for right in groups]
                     for left in groups])


def verify_self_test():
    assert_allclose(internal_scores([np.array([0, 4]), np.array([10, 12])]), [2/3, 1.5])
    samples = np.array([0, 2, 7, 9])
    centers = np.array([0, 2])
    for expected in [[0, 6], [1, 8], [1, 8]]:
        assignment = np.argmin(abs(samples[:, None] - centers), axis=1)
        centers = np.array([samples[assignment == j].mean() for j in range(2)])
        assert_allclose(centers, expected)

    prototypes = np.array([1., 5.])
    winner = np.argmin(abs(prototypes - 4))
    assert winner == 1
    prototypes[winner] -= .25 * (4 - prototypes[winner])
    assert_allclose(prototypes, [1, 5.25])

    data = np.array([-1., 1.])
    responsibility = np.array([[.8, .2], [.2, .8]])
    mass = responsibility.sum(axis=0)
    means = data @ responsibility / mass
    assert_allclose(mass / len(data), [.5, .5])
    assert_allclose(means, [-.6, .6])
    assert_allclose((responsibility * (data[:, None] - means)**2).sum(axis=0)/mass, [.64, .64])

    samples = np.array([0, .5, 1, 2.5])
    assert dbscan(samples, .55, 3) == ({1}, [{0, 1, 2}], {3})
    assert dbscan(samples, .45, 3) == (set(), [], {0, 1, 2, 3})
    samples = np.array([0, 1, 3])
    distances = abs(samples[:, None] - samples)
    assert distances[0, 1] == 1
    assert linkage_matrix(distances, [[0, 1], [2]], np.min)[0, 1] == 2
    assert linkage_matrix(distances, [[0, 1], [2]], np.max)[0, 1] == 3


def main():
    verify_self_test()
    a, b, c, d = pair_counts([1, 1, 1, 2, 2], [1, 1, 2, 2, 2])
    assert (a, b, c, d) == (2, 2, 2, 4)
    assert_allclose([a/(a+b+c), a/np.sqrt((a+b)*(a+c)), (a+d)/(a+b+c+d)],
                    [1/3, .5, .6])
    assert_allclose(internal_scores([np.array([0, 2]), np.array([8, 10])]), [.5, 3])

    difference = np.array([4, 6]) - [1, 2]
    covariance = np.diag([9, 4])
    assert_allclose([np.linalg.norm(difference, ord=1), np.linalg.norm(difference),
                     np.sqrt(difference @ np.linalg.solve(covariance, difference))],
                    [7, 5, np.sqrt(5)])
    category_counts = np.array([[3, 1], [1, 3]])
    proportions = category_counts / category_counts.sum(axis=1, keepdims=True)
    vdm = np.sum((proportions[0] - proportions[1])**2)
    assert_allclose([vdm, np.sqrt(2**2 + vdm)], [.5, np.sqrt(4.5)])
    assert_allclose(np.sqrt(np.dot([4, 1], difference**2)), np.sqrt(52))

    points = np.array([
        [0, 0], [1, 0], [0, 1], [1, 1], [2, 1], [1, 2], [2, 2], [3, 2],
        [6, 6], [7, 6], [8, 6], [6, 7], [7, 7], [8, 7], [9, 7], [7, 8],
        [8, 8], [9, 8], [8, 9], [9, 9],
    ])
    centers = points[:2]
    errors = []
    for round_number in range(3):
        squared = np.sum((points[:, None] - centers)**2, axis=-1)
        assignment = np.argmin(squared, axis=1)
        if round_number == 0:
            assert_allclose(squared[:4], [[0, 1], [1, 0], [1, 2], [2, 1]])
            assert np.flatnonzero(assignment == 0).tolist() == [0, 2]
        if round_number == 1:
            assert_allclose(squared[[0, -1]], [[.25, 545/9], [613/4, 221/9]])
        if round_number > 0:
            assert np.flatnonzero(assignment == 0).tolist() == list(range(8))
        updated = np.array([points[assignment == j].mean(axis=0) for j in range(2)])
        assert_allclose(updated, [[0, .5], [17/3, 16/3]] if round_number == 0
                        else [[5/4, 9/8], [23/3, 22/3]])
        if round_number == 2:
            assert_allclose(updated, centers)
        centers = updated
        errors.append(np.sum((points - centers[assignment])**2))
    assert_allclose(errors, [320.5, 905/24, 905/24])

    prototypes = np.array([0., 4.])
    for sample, label, expected in [(1., 0, [.5, 4]), (2.5, 0, [.5, 4.75])]:
        winner = np.argmin(np.abs(prototypes - sample))
        signed_eta = .5 if winner == label else -.5
        prototypes[winner] += signed_eta * (sample - prototypes[winner])
        assert_allclose(prototypes, expected)

    data, mu = np.array([-1., 1.]), np.array([-1., 1.])
    alpha, variance = np.array([.5, .5]), np.ones(2)
    densities = np.exp(-.5 * (data[:, None] - mu)**2 / variance)
    densities /= np.sqrt(2*np.pi*variance)
    posterior = densities * alpha
    posterior /= posterior.sum(axis=1, keepdims=True)
    masses = posterior.sum(axis=0)
    means = data @ posterior / masses
    variances = np.sum(posterior * (data[:, None] - means)**2, axis=0) / masses
    assert_allclose(posterior, [[.88079708, .11920292], [.11920292, .88079708]])
    assert_allclose(masses/len(data), [.5, .5])
    assert_allclose(means, [-.76159416, .76159416])
    assert_allclose(variances, [.41997434, .41997434])
    assert posterior.argmax(axis=1).tolist() == [0, 1]

    points = np.array([0, .4, .8, 1.2, 1.6, 4, 4.4, 4.8, 5.2, 5.6, 8])
    core, cluster, noise = dbscan(points, .45, 3)
    assert core == {1, 2, 3, 6, 7, 8}
    assert cluster == [set(range(5)), set(range(5, 10))]
    assert noise == {10}
    assert dbscan(points, .39, 3) == (set(), [], set(range(11)))

    samples = np.array([[0, 3, 1, 2, 0], [1, 3, 0, 1, 0], [3, 3, 0, 0, 1],
                        [1, 1, 0, 2, 0], [3, 2, 1, 2, 1], [4, 1, 1, 1, 0]])
    squared = np.sum((samples[:, None] - samples)**2, axis=-1)
    expected = np.array([
        [0, 3, 15, 6, 11, 21],
        [3, 0, 6, 5, 8, 14],
        [15, 6, 0, 13, 6, 8],
        [6, 5, 13, 0, 7, 11],
        [11, 8, 6, 7, 0, 4],
        [21, 14, 8, 11, 4, 0],
    ])
    assert_allclose(squared, expected)
    groups = [[i] for i in range(6)]
    for merge in [(0, 1, 3), (3, 4, 4), (0, 2, 5)]:
        first, second, height_squared = merge
        matrix = linkage_matrix(squared, groups, np.min)
        candidates = [(matrix[i, j], i, j) for i, j in combinations(range(len(groups)), 2)]
        assert min(candidates) == (height_squared, first, second)
        groups[first] += groups.pop(second)
    assert groups == [[0, 1, 3], [2], [4, 5]]
    final = linkage_matrix(squared, groups, np.min)
    assert_allclose(final, [[0, 6, 7], [6, 0, 6], [7, 6, 0]])
    assert np.min(final[np.triu_indices(3, k=1)]) == 6
    assert_allclose(linkage_matrix(squared, [[0, 1], [3]], np.mean)[0, 1], 5.5)
    assert_allclose(linkage_matrix(squared, [[0, 1], [3]], np.max)[0, 1], 6)
    print("Chapter 9 clustering verification passed.")


def check_reader_examples():
    ref = [1, 1, 2, 2]
    assert_allclose(pair_counts([2, 2, 1, 1], ref), [2, 0, 0, 4])
    assert_allclose(pair_counts([1, 2, 3, 4], ref), [0, 0, 2, 4])
    x = np.array([0., 2., 3., 9.])
    def error(x, centers, labels):
        return ((x - centers[labels])**2).sum()
    def step(x, centers, expected):
        label = np.argmin(abs(x[:, None]-centers), axis=1)
        updated = np.array([x[label==i].mean() for i in range(len(centers))])
        assert_allclose(updated, expected)
        assert_allclose(np.argmin(abs(x[:, None]-updated), axis=1), label)
        return error(x, centers, label), error(x, updated, label)
    start = np.array([0., 10.])
    assert_allclose(error(x, start, [0, 0, 1, 1]), 54.)
    assert_allclose(step(x, start, [5/3, 9.]), [14., 14/3])
    weighted = np.array([.8, .2]) * np.exp(-.5 * (np.array([0., 4.])-2)**2)
    gamma = weighted/weighted.sum()
    assert_allclose([gamma[0], 2*gamma[0]], [.8, 1.6])
    points = np.array([0, 1, 2, 3, 5, 7, 8, 9, 10])
    assert_allclose((abs(points-points[:, None]) <= 2).sum(axis=1), [3,4,4,4,3,4,4,4,3])
    core, clusters, noise = dbscan(points, 2, 4)
    assert core == {1, 2, 3, 5, 6, 7} and not noise
    assert clusters == [set(range(5)), set(range(5,9))]
    _, backwards, _ = dbscan(points[::-1], 2, 4)
    assert [set(points[::-1][list(g)]) for g in backwards] == [{5,7,8,9,10}, {0,1,2,3}]
    assert dbscan(points, 2, 3) == (set(range(9)), [set(range(9))], set())
    assert dbscan(points, 1, 3) == ({1, 2, 6, 7}, [set(range(4)), set(range(5,9))], {4})
    x = np.array([0.,1.,5.,6.,8.])
    assert_allclose(step(x, np.array([0.,6.]), [.5,19/3]), [6.,31/6])
    assert_allclose(np.mean([.5,19/3]), 41/12)


def check_chapter_variants():
    for extra, expected in [([], [2, 2, 2, 4]), ([3], [2, 2, 2, 9])]:
        counts = pair_counts([1, 1, 1, 2, 2]+extra, [1, 1, 2, 2, 2]+extra)
        assert counts.tolist() == expected
        a, b, c, d = counts
        assert a/(a+b+c) == 1/3
        assert (a+d)/counts.sum() == (11/15 if extra else .6)
    x = np.array([0., 3., 7.])
    for start, boundaries, final, error in [([0, 3], [1.5, 2.5], [0, 5], 8), ([3, 7], [5, 4.25], [1.5, 7], 4.5)]:
        centers = np.array(start)
        for boundary in boundaries:
            assert centers.mean() == boundary
            assignment = np.argmin(abs(x[:, None] - centers), axis=1)
            centers = np.array([x[assignment == i].mean() for i in range(2)])
            assert_allclose(centers, final)
        assert np.sum((x-centers[assignment])**2) == error
    squared = np.array([1, 2, 5])**2
    old = np.array([squared[:2].mean(), squared[-1]])
    assert old.mean() == 13.75 and old @ [2, 1]/3 == 10 == squared.mean()


if __name__ == "__main__":
    check_chapter_variants()
    check_reader_examples()
    main()
