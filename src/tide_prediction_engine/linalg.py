"""Small dense linear algebra written from scratch (no numpy).

Only what harmonic least squares needs: normal-equation assembly and
Gaussian elimination with partial pivoting.
"""
from __future__ import annotations


class SingularMatrixError(ValueError):
    """Raised when a system has no unique solution."""


def solve_linear_system(matrix: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve ``matrix @ x = rhs`` by Gaussian elimination, partial pivoting."""
    n = len(matrix)
    if n == 0 or any(len(row) != n for row in matrix) or len(rhs) != n:
        raise ValueError("matrix must be square and match rhs length")
    # Augmented copy; inputs are never mutated.
    aug = [list(matrix[i]) + [rhs[i]] for i in range(n)]

    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12:
            raise SingularMatrixError(
                f"singular system: near-zero pivot in column {col}"
            )
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        pivot_value = aug[col][col]
        for row in range(col + 1, n):
            factor = aug[row][col] / pivot_value
            if factor == 0.0:
                continue
            for k in range(col, n + 1):
                aug[row][k] -= factor * aug[col][k]

    x = [0.0] * n
    for row in range(n - 1, -1, -1):
        residual = aug[row][n] - sum(aug[row][k] * x[k] for k in range(row + 1, n))
        x[row] = residual / aug[row][row]
    return x


def normal_equations(
    design: list[list[float]], observations: list[float]
) -> tuple[list[list[float]], list[float]]:
    """Return (A^T A, A^T y) for a design matrix A and observations y."""
    if not design:
        raise ValueError("design matrix is empty")
    if len(design) != len(observations):
        raise ValueError("design rows must match observation count")
    width = len(design[0])
    if any(len(row) != width for row in design):
        raise ValueError("design matrix rows have inconsistent width")
    ata = [[0.0] * width for _ in range(width)]
    aty = [0.0] * width
    for row, y in zip(design, observations):
        for i in range(width):
            aty[i] += row[i] * y
            ri = row[i]
            for j in range(width):
                ata[i][j] += ri * row[j]
    return ata, aty


def least_squares(design: list[list[float]], observations: list[float]) -> list[float]:
    """Least-squares coefficients via the normal equations."""
    if len(design) < len(design[0]):
        raise ValueError("need at least as many observations as parameters")
    ata, aty = normal_equations(design, observations)
    return solve_linear_system(ata, aty)
