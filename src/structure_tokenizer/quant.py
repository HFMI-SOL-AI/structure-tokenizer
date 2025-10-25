import numpy as np


def to_bin(x: float, lo: float, hi: float, n: int) -> int:
    x = float(np.clip(x, lo, hi - 1e-12))
    return int(np.floor((x - lo) / (hi - lo) * n))


def from_bin(k: int, lo: float, hi: float, n: int) -> float:
    w = (hi - lo) / n
    return lo + (k + 0.5) * w
