"""Lee et al. spreading resistance vs a finite-difference solution of the same disk problem."""
import math

import numpy as np
import pytest
import scipy.sparse as sp
import scipy.sparse.linalg as spl

from analysis.correlations import plate_resistance_max


def fd_max_resistance(a, b, t, k, h, nr=120, nz=30):
    dr, dz = b / nr, t / nz
    rc = (np.arange(nr) + 0.5) * dr
    N = nr * nz
    A = sp.lil_matrix((N, N))
    B = np.zeros(N)
    qf = 1.0 / (math.pi * a * a)
    for j in range(nz):
        for i in range(nr):
            p, r = j * nr + i, rc[i]
            for di in (-1, 1):
                if 0 <= i + di < nr:
                    G = k * (r + di * dr / 2) * dz / dr
                    A[p, p] -= G
                    A[p, p + di] += G
            for dj in (-1, 1):
                G = k * r * dr / dz
                if 0 <= j + dj < nz:
                    A[p, p] -= G
                    A[p, p + dj * nr] += G
                elif dj == 1:
                    A[p, p] -= 1 / (1 / (h * r * dr) + dz / 2 / (k * r * dr))
                elif r < a:
                    B[p] -= qf * r * dr
    T = spl.spsolve(A.tocsr(), B)
    return T[0]


@pytest.mark.parametrize("h", [2000.0, 7000.0])
def test_lee_matches_numerical(h):
    a, b = math.sqrt(625e-6 / math.pi), math.sqrt(2500e-6 / math.pi)
    assert plate_resistance_max(625e-6, 2500e-6, 3e-3, 387.6, h) == pytest.approx(
        fd_max_resistance(a, b, 3e-3, 387.6, h), rel=0.06)
