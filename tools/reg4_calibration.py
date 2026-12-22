"""Registration 4: how often would the pass criteria be met by luck, and how
often would they catch a real effect?

Simulated prices only. This script never reads data/ and says nothing about how
the trend gate did on the Nasdaq-100. It exists so that the rates quoted in
docs/PREREGISTRATION.md can be reproduced (about three minutes on four cores):

    python tools/reg4_calibration.py

Two worlds, both GJR-GARCH(1,1) with about 22% annual volatility:
  no-trend  constant drift, so past prices say nothing about future returns
  bears     the same, plus bear phases averaging 15 months at a drift of -40% a
            year, arriving about once every eight years
"""
import sys
from multiprocessing import Pool

import numpy as np

ANN, MONTH = 252, 21
WARM = 10 * ANN                      # history before each evaluation window
MONTHS = (180, 192)                  # window A 1996-2010, window B 2011-2026
COST, ROLL, CASH = 1e-4, 2e-4 / ANN, 0.025 / ANN
N_BOOT = 199
SEED = 20261222


def simulate(n, bears, rng):
    a, g, b = 0.03, 0.12, 0.89       # persistence 0.98
    vbar = 0.22 ** 2 / ANN
    z = rng.standard_t(6, n) / np.sqrt(6 / 4)
    u = rng.random(n)
    r, v, bear = np.empty(n), vbar, False
    up = (0.20 if bears else 0.12) / ANN
    for t in range(n):
        if bears:
            bear = u[t] >= 1 / (15 * MONTH) if bear else u[t] < 1 / (8 * ANN)
        e = np.sqrt(v) * z[t]
        r[t] = (-0.40 / ANN if bear else up) + e
        v = vbar * (1 - a - g / 2 - b) + (a + g * (e < 0)) * e * e + b * v
    return np.maximum(r, -0.25)


def resample(r, n, rng):
    """n stationary-bootstrap copies of r, mean block 21 days."""
    T = len(r)
    new = rng.random((n, T)) < 1 / 21
    new[:, 0] = True
    pos = np.arange(T)
    start = np.maximum.accumulate(np.where(new, pos, 0), axis=1)
    origin = np.take_along_axis(rng.integers(0, T, (n, T)), start, axis=1)
    return r[(origin + pos - start) % T]


def weights(r):
    """Held scaler weight and held monthly gate over the window, rows = paths."""
    n = r.shape[1]
    c2 = np.cumsum(np.pad(np.log1p(r) ** 2, ((0, 0), (1, 0))), axis=1)
    t = np.arange(WARM - 1, n - 1)
    w = np.minimum(1, np.sqrt(c2[:, t + 1] / (t + 1)) / np.sqrt((c2[:, t + 1] - c2[:, t - 20]) / 21))
    px = np.cumprod(1 + r, axis=1)[:, MONTH - 1::MONTH]
    cp = np.cumsum(np.pad(px, ((0, 0), (1, 0))), axis=1)
    on = px[:, 9:] > (cp[:, 10:] - cp[:, :-10]) / 10          # column k is month-end k + 9
    g = on[:, WARM // MONTH - 10:-1].astype(float)
    return w, g.repeat(MONTH, axis=1)


def port(w, r):
    dw = np.abs(np.diff(w, axis=1, prepend=w[:, :1]))
    return w * r + (1 - w) * CASH - dw * COST - w * ROLL


def mdd(x):
    p = np.cumprod(1 + x, axis=1)
    return np.max(1 - p / np.maximum(np.maximum.accumulate(p, axis=1), 1), axis=1)


def es(x, q):
    return -np.sort(x)[:int(np.ceil(q * len(x)))].mean()


def monthly(x):
    return np.prod(1 + x.reshape(-1, MONTH), axis=1) - 1


def window(months, bears, rng):
    r = simulate(WARM + months * MONTH, bears, rng)
    R = np.vstack([r, resample(r, N_BOOT, rng)])
    w, g = weights(R)
    R = R[:, WARM:]
    m = (w * g).mean(1, keepdims=True) / w.mean(1, keepdims=True) * w
    gated, matched = port(w * g, R), port(m, R)
    T = np.log(mdd(gated) / mdd(matched))
    x, y, s = gated[0], matched[0], port(w[:1], R[:1])[0]
    ann = lambda z: np.prod(1 + z) ** (ANN / len(z)) - 1
    return [mdd(gated[:1])[0] < mdd(s[None])[0], es(x, .01) < es(s, .01), T[0] < 0,
            ann(x) >= ann(y) - 0.01, es(x, .01) < es(y, .01),
            es(monthly(x), .05) < es(monthly(y), .05)], T


NAMES = ["MDD < scaler", "ES99 < scaler", "MDD < matched", "return floor", "ES99 < matched", "monthly ES95 < matched"]


def one(args):
    bears, i = args
    rng = np.random.default_rng([SEED, bears, i])
    (ca, ta), (cb, tb) = (window(m, bears, rng) for m in MONTHS)
    T = (ta + tb) / 2
    return [ca, cb], (1 + (T[1:] <= T[0]).sum()) / (1 + N_BOOT)


def main(n=1000):
    with Pool() as pool:
        for bears in (0, 1):
            C, P = map(np.array, zip(*pool.imap(one, [(bears, i) for i in range(n)], 4)))
            print("bears" if bears else "no-trend", "n =", n)
            for j, name in enumerate(NAMES):
                print(f"  {name:24s} A {C[:, 0, j].mean():.2f}  B {C[:, 1, j].mean():.2f}  both {C[:, :, j].all(1).mean():.2f}")
            risk, floor, tail = C[:, :, :3].all((1, 2)), C[:, :, 3].all(1), C[:, :, 5].all(1)
            print(f"  risk criteria in B alone {C[:, 1, :3].all(1).mean():.3f}, in both windows {risk.mean():.3f}")
            for q in (.05, .10):
                p = P <= q
                print(f"  p<={q:.2f}: alone {p.mean():.3f}, + risk {(p & risk).mean():.3f}, "
                      f"+ risk + floor {(p & risk & floor).mean():.3f}, + tail too {(p & risk & floor & tail).mean():.3f}")


if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:2]))
