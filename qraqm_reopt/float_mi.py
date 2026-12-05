#!/usr/bin/env python3
"""Float port of conditional_information."""
import numpy as np

def marginal(law, positions):
    """law: dict[tuple -> float]"""
    out = {}
    for key, p in law.items():
        if p <= 0:
            continue
        sub = tuple(key[i] for i in positions)
        out[sub] = out.get(sub, 0.0) + p
    return out

def conditional_information(law, first, second, given=()):
    joint = marginal(law, tuple(first) + tuple(second) + tuple(given))
    left = marginal(law, tuple(first) + tuple(given))
    right = marginal(law, tuple(second) + tuple(given))
    conditioning = marginal(law, tuple(given))
    fs, ss = len(first), len(second)
    result = 0.0
    for key, prob in joint.items():
        if prob <= 0:
            continue
        x = key[:fs]
        y = key[fs:fs+ss]
        z = key[fs+ss:]
        denom = left.get(x+z, 0.0) * right.get(y+z, 0.0)
        if denom <= 0:
            continue
        ratio = prob * conditioning.get(z, 0.0) / denom
        if ratio > 0 and abs(ratio - 1.0) > 1e-18:
            result += prob * np.log2(ratio)
    return result

print("Float conditional_information ready.")
print("Can now be dropped in beside the exact version for side-by-side checks.")
