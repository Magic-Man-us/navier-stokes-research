# Breakthrough 27 active-triad common-fiber search evidence

This directory freezes the corrected discovery programs, numerical outputs, and exact rational
certificate for the B27 two-resonance active-triad family. The programs remain `*.py.txt`
evidence artifacts rather than production modules.

## Exact result

The family has four real parameters `x,y,z,theta`. Scale the six B25 representatives
`(100),(010),(110),(001),(120),(021)` by

```text
x, y, z, a, u, b exp(i theta),
```

where

```text
u   ={39/(yz)+4x}/43,
a^2 ={145-56x^2-20y^2-33z^2}/36,
b^2 ={4671-11z^2-4120u^2}/1500.
```

Here `u,a^2,b^2` are rational functions of `x,y,z`, while `a,b` and a threshold phase can be
algebraic. The admissibility bound below gives `yzu>31/43`, so `u` cannot vanish and both
resonant triads remain active. Nonzero `x,y` and positive `a^2` keep the
`(100),(010),(001)` wavevectors occupied, so every admitted field has rank three. For positive
spectator energies, this fixes the raw common fiber

```text
q=4816,                         S=312,                         D=23500.
```

The two active triads give

```text
S=-32xyz+344yzu,
T=-96xyz+1464yzu.
```

Exact signed zero-sum orbit enumeration finds only `(-110,010,100)` and
`(-120,010,110)`. A full nonlinear replay at four distinct rational twist phases independently
returns `S=312,T=1368`, ruling out a hardcoded omission of another resonance.

Eliminating the constrained amplitudes gives

```text
Q=116920-132z^2,
T=(57096+1728xyz)/43.
```

At `C=0`, `r_S=r_D=3q(DT-SQ)/(S D^2)`. Positivity of `a^2` implies

```text
56x^2+20y^2+33z^2<145,
|xyz|^2<609725/199584<4,
yzu>31/43,
z^2<145/33<5.
```

Therefore

```text
43(DT-SQ)<-136772160,
r_S<-23935128/89740625<0.
```

Every reduced vector `(r_S,C_tau)` in this family lies in one strict open half-plane, so no
positive Farkas circuit is possible. This is a family-local exact null, not a global `C=0` sign
theorem and not a persistence, continuation, blowup, regularity, or Clay-problem result.
At the B25 base amplitudes, the exact certificate constructs both algebraic unit-circle phase
roots, verifies `C=0`, and obtains
`r_S=r_D=-161405832/448703125`; the rational zero phase is explicitly not used as a threshold
state.

## Corrected search ledger

| Search | Coarse phase-grid evaluation cap | `C=0` roots | Result |
|---|---:|---:|---|
| local `13^3` grid | 54,925 | 2,118 | `r_S in [-.3658373,-.3468325]` |
| deterministic broad pass, seed `270027` | 204,000 | 560 | `r_S in [-.4104311,-.3347533]` |
| combined | 258,925 | 2,678 | all `r_S<0` |

The evaluation cap counts only the initial phase grids. It excludes the bisection evaluations and
the final full-rate replay at each retained root.

The local roots have `C_tau` range approximately `[-580513.9,387127.3]`. Thus the missing circuit
is specifically caused by the first-coordinate half-plane, not a failure of `C_tau` to change
sign. The exact certificate proves the half-plane statement without using these floating signs.

An earlier exploratory output incorrectly normalized the shell-five amplitude by the already
scaled energy `540` rather than the unscaled modal energy `1500`. Its reported invariants moved,
so it was deleted and is intentionally absent here. Every retained root checks `q,S,D` against the
common fiber before it is recorded.

## Files

- `b27_active_triad_scout.py.txt` and `b27_active_triad_scout_13.json`: corrected local grid and
  complete material `C_tau` replay.
- `b27_active_triad_rate_scout.py.txt` and `b27_active_triad_rate_scout_12000.json`: deterministic
  broad admissible-family search, computing only the threshold zero and `r_S`.
- `b27_active_triad_exact_null.py.txt` and `b27_active_triad_exact_null.json`: exact `Fraction`
  reconstruction of the mode energies, signed triad orbits, full-field phase invariants, algebraic
  threshold phases, elimination, and strict rate bound.
- `SHA256SUMS`: hashes of every frozen source and machine-readable output.

## Replay

From the repository root, restore each `*.py.txt` file to the same basename without `.txt` in a
temporary directory. The floating scouts resolve sibling helpers from that directory, then reuse
the B21 helper and the minimal unused-SciPy import stub frozen in
`research/runs/b26-shell-energy-search/`:

```text
cp research/runs/b26-shell-energy-search/b21_scout.py.txt <temporary-directory>/b21_scout.py
mkdir -p <temporary-directory>/scipy
cp research/runs/b26-shell-energy-search/scipy_init.py.txt <temporary-directory>/scipy/__init__.py
cp research/runs/b26-shell-energy-search/scipy_optimize.py.txt <temporary-directory>/scipy/optimize.py
```

The corrected local run was

```text
PYTHONPATH=<temporary-directory>:src:tests .venv/bin/python <temporary-directory>/b27_active_triad_scout.py --workers 16 --grid 13 --minimum 0.94 --maximum 1.06 --phases 24 --output <temporary-directory>/b27_active_triad_scout_13.json
```

The broad pass was

```text
PYTHONPATH=<temporary-directory>:src:tests .venv/bin/python <temporary-directory>/b27_active_triad_rate_scout.py --workers 16 --states 12000 --phases 16 --seed 270027 --output <temporary-directory>/b27_active_triad_rate_scout_12000.json
```

The exact certificate is single-process:

```text
PYTHONPATH=src:tests .venv/bin/python <temporary-directory>/b27_active_triad_exact_null.py
```

It writes `b27_active_triad_exact_null.json` under `/tmp`; copy that result to the temporary
directory before comparing it with the frozen artifact. The multiprocessing searches require an
execution context that permits `ProcessPoolExecutor`.

## Next target

One next search for this scalar-rescaling ansatz should add a third active resonance with a
distinct shell-eigenvalue ratio. After
enforcing common `q,D,S` and `C=0`, it must prevent `Q` from collapsing to one remaining squared
scale and permit `DT-SQ` to cross zero inside the positive-energy region. Only then is it useful to
compute `C_tau`, Farkas multipliers, and the weighted `r_0` margin. This is not necessary for every
richer phase or polarization family, which may evade the scalar-rescaling cancellation without a
third resonance.
