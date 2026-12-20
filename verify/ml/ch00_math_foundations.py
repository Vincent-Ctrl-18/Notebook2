"""Check lecture 0 with direct substitution, finite differences, and NumPy."""

import numpy as np
from numpy.testing import assert_allclose


def check_null_spaces():
    # The slider traverses a single direction, including its negative multiples and zero.
    constraint = np.array([[1, -2]])
    assert constraint.shape[1] - np.linalg.matrix_rank(constraint) == 1
    for t in np.arange(-2, 2.5, 0.5):
        point = t * np.array([2, 1])
        assert_allclose(constraint @ point, 0)
        assert (point[1] == 0) == np.all(point == 0)

    original = np.array([[1, 1, -1, -1], [2, -5, 3, 2], [7, -7, 3, 1]], dtype=float)
    reduced = original.copy()
    reduced[1] -= 2 * reduced[0]
    assert_allclose(reduced[1], [0, -7, 5, 4])
    reduced[2] -= 7 * reduced[0]
    assert_allclose(reduced[2], [0, -14, 10, 8])
    reduced[2] -= 2 * reduced[1]
    assert_allclose(reduced[2], 0)
    reduced[1] /= -7
    assert_allclose(reduced[1], [0, 1, -5/7, -4/7])
    reduced[0] -= reduced[1]
    assert_allclose(reduced[0], [1, 0, -2/7, -3/7])
    basis = np.vstack([-reduced[:2, 2:], np.eye(2)])
    assert_allclose(basis, [[2/7, 3/7], [5/7, 4/7], [1, 0], [0, 1]])
    assert_allclose(original @ basis, 0, atol=1e-12)
    assert np.linalg.matrix_rank(original) == np.linalg.matrix_rank(basis) == 2
    # Q1.
    other = np.array([[1, 1, 1], [2, 2, 2]])
    basis = np.array([[-1, -1], [1, 0], [0, 1]])
    assert np.linalg.matrix_rank(other) == 1
    assert np.linalg.matrix_rank(basis) == 2
    assert_allclose(other @ basis, 0)


def check_orthogonality_and_eigenvalues():
    # Examples 0.2, 0.7 and Q8.
    a = np.array([[1, 1], [1, 0], [0, 1]], dtype=float)
    a1, a2 = a.T
    assert_allclose(a1 @ a2 / (np.linalg.norm(a1) * np.linalg.norm(a2)), 0.5)
    b2 = a2 - (a1 @ a2 / (a1 @ a1)) * a1
    assert_allclose(b2, [0.5, -0.5, 1])
    q = np.column_stack([a1 / np.linalg.norm(a1), b2 / np.linalg.norm(b2)])
    assert_allclose(q[:, 1], np.array([1, -1, 2]) / np.sqrt(6))
    assert_allclose(q.T @ q, np.eye(2), atol=1e-12)
    r = np.array([[np.sqrt(2), 1 / np.sqrt(2)], [0, np.sqrt(6) / 2]])
    assert_allclose(q.T @ a, r, atol=1e-12)
    assert_allclose(q @ r, a, atol=1e-12)

    # Example 0.3, including the repeated eigenspace and diagonalization.
    a = np.array([[3, 2, 4], [2, 0, 2], [4, 2, 3]])
    assert_allclose(np.poly(a), [1, -6, -15, -8], atol=1e-12)
    assert_allclose(np.linalg.eigvalsh(a), [-1, -1, 8])
    assert_allclose([np.trace(a), np.linalg.det(a)], [6, 8])
    b1, b2, b3 = (np.array(v) for v in ([2, 1, 2], [1, 0, -1], [1, -2, 0]))
    assert_allclose(a @ b1, 8 * b1)
    assert_allclose(a @ b2, -b2)
    assert_allclose(a @ b3, -b3)
    b3 = b3 - (b2 @ b3 / (b2 @ b2)) * b2
    assert_allclose(b3, [0.5, -2, 0.5])
    q = np.column_stack([b / np.linalg.norm(b) for b in (b1, b2, b3)])
    assert_allclose(q.T @ q, np.eye(3), atol=1e-12)
    assert_allclose(q.T @ a @ q, np.diag([8, -1, -1]), atol=1e-12)

    # Q2–4.
    u, v = np.array([3, 4]), np.array([4, -3])
    assert u @ v == 0 and np.rad2deg(np.arccos(0)) == 90
    assert_allclose(u / np.linalg.norm(u), [3/5, 4/5])
    assert_allclose(v / np.linalg.norm(v), [4/5, -3/5])
    a = np.array([[2, 1], [0, 1]])
    assert_allclose(np.poly(a), [1, -3, 2])
    assert_allclose(a @ [1, 0], [2, 0])
    assert_allclose(a @ [-1, 1], [-1, 1])
    a = np.array([[3, -1], [-1, 2]])
    x = np.array([1, 2])
    assert_allclose([a[0, 0], np.linalg.det(a), x @ a @ x], [3, 5, 7])


def check_norms():
    # Example 0.4 and Q5.
    x = np.array([3, -4])
    a = np.array([[1, 2], [-3, 4]])
    assert_allclose([np.linalg.norm(x, p) for p in (1, 2, np.inf)], [7, 5, 4])
    assert_allclose(np.sum(np.abs(a)), 10)
    assert_allclose(a.T @ a, [[10, -10], [-10, 20]])
    assert_allclose(
        [np.linalg.norm(a, p) for p in (1, 2, np.inf, "fro")],
        [6, np.sqrt(15 + 5 * np.sqrt(5)), 7, np.sqrt(30)],
    )
    assert_allclose(np.sqrt(x @ np.diag([4, 1]) @ x), np.sqrt(52))
    a = np.array([[1, 1], [0, 1]])
    assert_allclose(a.T @ a, [[1, 1], [1, 2]])
    assert_allclose(
        [np.linalg.norm(a, p) for p in (1, 2, np.inf, "fro")],
        [2, np.sqrt((3 + np.sqrt(5)) / 2), 2, np.sqrt(3)],
    )


def gradient(f, at, step=1e-5):
    derivatives = []
    for index in np.ndindex(at.shape):
        delta = np.zeros_like(at, dtype=float)
        delta[index] = step
        derivatives.append((f(at + delta) - f(at - delta)) / (2 * step))
    return np.stack(derivatives, axis=-1)


def check_differentiation():
    # The two-dimensional worked expansion in the gradient section.
    w = np.array([1.0, -1.0])
    coefficient = np.array([3.0, -2.0])
    matrix = np.array([[2.0, 3.0], [-1.0, 4.0]])
    assert_allclose(gradient(lambda v: coefficient @ v, w), coefficient)
    assert_allclose(w @ matrix @ w, 2 * w[0]**2 + 2 * w[0] * w[1] + 4 * w[1]**2)
    assert_allclose(gradient(lambda v: v @ matrix @ v, w), [2, -6])
    assert_allclose((matrix + matrix.T) @ w, [2, -6])

    # Example 0.5 and Q7: derive normal equations, then check a separate SVD solver.
    a = np.array([[1, 0], [0, 1], [1, 1]], dtype=float)
    b = np.array([1, 2, 2], dtype=float)
    assert_allclose(a.T @ a, [[2, 1], [1, 2]])
    assert_allclose(a.T @ b, [3, 4])
    x = np.linalg.solve(a.T @ a, a.T @ b)
    assert_allclose(x, [2/3, 5/3])
    assert_allclose(np.linalg.lstsq(a, b, rcond=None)[0], x)
    assert_allclose(a @ x - b, [-1/3, -1/3, 1/3])
    assert_allclose(a.T @ (a @ x - b), 0, atol=1e-12)
    a = np.ones((2, 1))
    b = np.array([2, 4])
    assert_allclose(a.T @ a, [[2]])
    assert_allclose(a.T @ b, [6])
    x = np.linalg.lstsq(a, b, rcond=None)[0]
    assert_allclose(x, [3])
    assert_allclose(a @ x - b, [1, -1])

    # Example 0.6 and Q6, verified by finite differences.
    def f(x):
        return np.array([x[0] ** 2 + x[1], x[0] * x[1]])

    assert_allclose(gradient(f, np.array([2, 3])), [[4, 1], [3, 2]])
    a = np.array([[1, 2], [0, 3]])
    x = np.array([1, 2])
    assert_allclose(gradient(lambda y: y @ a @ y, x), [6, 14])
    assert_allclose((a + a.T) @ x, [6, 14])
    # Both dimension-consistent interpretations of the p.69 misprint.
    x = np.arange(6).reshape(2, 3)
    right = np.array([[1, 1, 1], [0, 2, 0], [-1, 0, 1]])
    assert_allclose(
        gradient(lambda y: np.trace(y.T @ a @ y), x).reshape(x.shape),
        (a + a.T) @ x, atol=1e-8,
    )
    assert_allclose(
        gradient(lambda y: np.trace(y @ right @ y.T), x).reshape(x.shape),
        x @ (right + right.T), atol=1e-8,
    )


def penrose(a, inverse):
    assert_allclose(a @ inverse @ a, a, atol=1e-12)
    assert_allclose(inverse @ a @ inverse, inverse, atol=1e-12)
    assert_allclose((a @ inverse).conj().T, a @ inverse, atol=1e-12)
    assert_allclose((inverse @ a).conj().T, inverse @ a, atol=1e-12)


def check_svd_and_projection():
    # Example 0.8 and Q9.
    a = np.array([[3, 0, 0], [0, 2, 0]])
    assert_allclose(a.T @ a, np.diag([9, 4, 0]))
    assert_allclose(np.linalg.svd(a, compute_uv=False), [3, 2])
    assert_allclose(np.eye(2) @ np.diag([3, 2]) @ np.eye(3)[:, :2].T, a)
    for k in (-2, 0, 4):
        assert_allclose(a @ [2, 2, k], [6, 4])
    assert_allclose(np.linalg.pinv(a) @ [6, 4], [2, 2, 0])
    a = np.array([[0, 2], [0, 0]])
    assert_allclose(a.T @ a, np.diag([0, 4]))
    assert_allclose(a @ [0, 1] / 2, [1, 0])
    assert_allclose(np.linalg.pinv(a) @ [4, 1], [0, 2])

    # Example 0.9 and Q10.
    x = np.array([[1], [1]])
    y = np.array([[0], [1]])
    skew = np.hstack((x, np.zeros_like(x))) @ np.linalg.inv(np.hstack((x, y)))
    orthogonal = x @ np.linalg.inv(x.T @ x) @ x.T
    assert_allclose(skew, [[1, 0], [1, 0]])
    assert_allclose(skew @ skew, skew)
    assert_allclose(orthogonal, 0.5 * np.ones((2, 2)))
    assert_allclose(orthogonal @ orthogonal, orthogonal)
    assert_allclose(skew @ [2, 0], [2, 2])
    assert_allclose(orthogonal @ [2, 0], [1, 1])
    assert_allclose(x.T @ (np.array([2, 0]) - orthogonal @ [2, 0]), 0)
    assert_allclose(skew @ [0, 2], 0)
    assert_allclose(orthogonal @ [0, 2], [1, 1])

    # Example 0.10 and Q11.
    a = np.array([[1, 1]])
    inverse = np.array([[0.5], [0.5]])
    penrose(a, inverse)
    assert_allclose(np.linalg.pinv(a), inverse)
    assert_allclose(inverse @ [4], [2, 2])
    for k in (-2, 0, 3):
        x = (inverse @ [4]) + k * np.array([1, -1])
        assert_allclose(a @ x, [4])
        assert_allclose(x @ x, 8 + 2 * k**2)
    stacked = np.vstack((a, a))
    assert_allclose(np.linalg.pinv(stacked), 0.25 * np.ones((2, 2)))
    a = np.diag([3, 0])
    inverse = np.diag([1/3, 0])
    penrose(a, inverse)
    assert_allclose(a @ inverse, np.diag([1, 0]))


def check_definiteness():
    # Examples showing the p.101/p.104 printed implications fail, plus Q12.
    a = np.diag([0, -1])
    assert np.linalg.det(a[:1, :1]) == np.linalg.det(a) == 0
    assert np.linalg.eigvalsh(a)[0] == -1
    a = np.diag([2, 2, -1])
    assert np.trace(a) == 3 > max(np.linalg.eigvalsh(a))
    assert np.linalg.eigvalsh(a)[0] == -1
    a = np.array([[1, 1]])
    assert_allclose(np.eye(1) - a @ np.linalg.pinv(a), 0, atol=1e-12)
    assert_allclose(np.linalg.eigvalsh(np.diag([2, 0])), [0, 2])
    assert_allclose(np.linalg.eigvalsh(np.diag([2, -1])), [-1, 2])
    x = np.array([0, 1])
    assert x @ np.diag([2, 0]) @ x == 0
    assert x @ np.diag([2, -1]) @ x == -1


def check_reading_diagrams():
    # 0.1: two bills, and a proportional replacement for the second.
    w = np.array([4, 2])
    a = np.array([[1, 2], [3, 1]])
    assert_allclose(a @ w, [8, 14])
    assert np.linalg.matrix_rank(a) == 2
    a[1] = 2 * a[0]
    assert_allclose(a @ w, [8, 16])
    assert_allclose(a @ [2, -1], 0)
    # 0.2: rescaling the first basis vector changes the coefficient only.
    for u, expected in [(np.array([1, 1]), 2), (np.array([2, 2]), 1)]:
        y = np.array([3, 1])
        t = (u @ y) / (u @ u)
        assert t == expected
        assert_allclose(t * u, [2, 2])
        assert u @ (y - t * u) == 0
    # The first figure is reused in the SVD section.
    a = np.diag([2, -1])
    vectors = np.array([[1, 0], [0, 1], [1, 1]]).T
    assert_allclose(a @ vectors, [[2, 0, 2], [0, -1, -1]])
    assert_allclose(np.diag([1, -1]) @ np.diag(np.linalg.svd(a, compute_uv=False)), a)
    a = np.array([[1, 2], [-3, 4]])
    assert_allclose(a @ [-1, 1], [1, 7])
    assert np.linalg.norm(a, np.inf) == 7
    a = np.diag([1.0, 0.01])
    assert_allclose(np.linalg.cond(a), 100)
    assert_allclose(np.linalg.solve(a, [[1, 1, 1.01], [0.01, 0.02, 0.01]]),
                    [[1, 1, 1.01], [1, 2, 1]])
    # Distances in the second figure, with actual projection matrices checked above.
    p = np.array([2, 0])
    for target, d2 in [([2, 2], 4), ([1, 1], 2)]:
        r = p - target
        assert r @ r == d2


def check_matrix_appendix():
    b = np.array([[1, 3], [7, 2]])
    x = np.arange(4).reshape(2, 2)
    y = x + [[0, 1], [0, 0]]
    assert np.trace(y @ b) - np.trace(x @ b) == 7
    assert np.trace(y.T @ b) - np.trace(x.T @ b) == 3
    a = np.array([[3, 0, 0], [0, 2, 0]])
    first = np.array([[3, 0, 0], [0, 0, 0]])
    assert_allclose(first @ [2, 2, 0], [6, 0])
    assert_allclose([np.linalg.norm(a-first), np.linalg.norm(first)], [2, 3])


def check_bill_question():
    a = np.array([[1, 2], [2, 4], [2, 1]])
    b = np.array([8, 16, 10])
    assert np.linalg.matrix_rank(a[:2]) == 1
    for x in ([4, 2], [6, 1]):
        assert_allclose(a[:2] @ x, b[:2])
    assert np.linalg.matrix_rank(a) == 2
    assert_allclose(np.linalg.lstsq(a, b, rcond=None)[0], [4, 2])
    assert_allclose(a @ [4, 2], b)


def check_chapter_variants():
    u, w = np.array([1, 2]), np.array([4, 2])
    assert u @ w == 8
    assert_allclose(np.outer(w, u), [[4, 8], [2, 4]])
    a = np.stack((u, 2*u))
    assert np.linalg.matrix_rank(a) == 1
    for total, expected_rank in ((16, 1), (17, 2)):
        augmented = np.column_stack([a, [8, total]])
        assert_allclose(augmented[1] - 2*augmented[0], [0, 0, total-16])
        assert np.linalg.matrix_rank(augmented) == expected_rank
    diag = np.diag([2, -1])
    for value, vector in zip([2, -1], np.eye(2)):
        m = value*np.eye(2) - diag
        assert np.linalg.det(m) == 0 and np.linalg.matrix_rank(m) == 1
        assert_allclose(m @ vector, np.zeros(2))
    f = np.poly1d([1, -3])**2
    assert f.deriv()(1) == -4 and (f(1), f(6)) == (4, 9)
    for h in [.25, .125, -.25]:
        assert (f(1+h)-f(1))/h == -4+h
    b = np.array([[1, 2], [2, 1]])
    vectors = np.array([[1, 1], [1, -1]])
    assert_allclose(vectors @ b, [[3, 3], [-1, 1]])
    assert_allclose(np.diag(vectors @ b @ vectors.T), [6, -2])


if __name__ == "__main__":
    check_chapter_variants()
    check_bill_question()
    check_matrix_appendix()
    check_reading_diagrams()
    check_null_spaces()
    check_orthogonality_and_eigenvalues()
    check_norms()
    check_differentiation()
    check_svd_and_projection()
    check_definiteness()
    print("ML-00: all numeric examples and source corrections verified")
