#!/usr/bin/env python3
"""Writes the fixed ray set for raybox_micro. Deterministic: integer PRNG and IEEE basic operations only.

Columns: id, class, px, py, pz, vx, vy, vz. Floats are hexadecimal, so no precision is lost. Units: mm.
"""
import math
import sys

HALF = (50.0, 50.0, 75.0)  # the Example B4 calorimeter box, 10 x 10 x 15 cm
COUNTS = {"outside": 2560, "axis_parallel": 512, "inside": 512, "surface": 512}
MASK = (1 << 64) - 1
state = 20261223


def uniform(lo: float, hi: float) -> float:  # splitmix64
    global state
    state = (state + 0x9E3779B97F4A7C15) & MASK
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return lo + (hi - lo) * (((z ^ (z >> 31)) >> 11) * 2.0**-53)


def unit(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return [c / n for c in v] if n > 1e-3 else unit([uniform(-1, 1) for _ in range(3)])


def outside_point():
    while True:
        p = [uniform(-200, 200) for _ in range(3)]
        if any(abs(c) > h + 1e-3 for c, h in zip(p, HALF)):
            return p


def ray(kind: str, i: int):
    if kind == "outside":  # aimed at a slightly larger box, for a mix of hits and misses
        p = outside_point()
        return p, unit([uniform(-1.4 * h, 1.4 * h) - c for h, c in zip(HALF, p)])
    if kind == "axis_parallel":  # one or two zero components, some of them negative zero
        axis = i % 3
        p = [uniform(-1.3 * h, 1.3 * h) for h in HALF]
        side = 1.0 if i % 2 else -1.0
        p[axis] = side * uniform(HALF[axis] + 1, 200)
        zero = -0.0 if i % 4 == 0 else 0.0
        v = [zero, zero, zero]
        v[axis] = -side
        if i % 5 == 0:
            v[(axis + 1) % 3] = uniform(-0.5, 0.5)
            v = [c if c != 0 else zero for c in unit(v)]
        return p, v
    if kind == "inside":
        return [uniform(-0.99 * h, 0.99 * h) for h in HALF], unit([uniform(-1, 1) for _ in range(3)])
    axis = i % 3  # surface: exactly on a face, going in or out
    p = [uniform(-0.99 * h, 0.99 * h) for h in HALF]
    p[axis] = HALF[axis] if i % 2 else -HALF[axis]
    return p, unit([uniform(-1, 1) for _ in range(3)])


def main() -> None:
    out = open(sys.argv[1], "w", newline="\n") if len(sys.argv) > 1 else sys.stdout
    print("id,class,px,py,pz,vx,vy,vz", file=out)
    n = 0
    for kind, count in COUNTS.items():
        for i in range(count):
            p, v = ray(kind, i)
            print(n, kind, *(float(c).hex() for c in p + v), sep=",", file=out)
            n += 1


if __name__ == "__main__":
    main()
