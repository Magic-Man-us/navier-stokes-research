# Breakthrough 26 shell-energy search evidence

This directory freezes the discovery programs and machine-readable outputs used to test whether
spectator-shell energy transfers can create a `C=0` common fiber with reduced rates on both sides
of zero. The programs remain `*.py.txt` evidence artifacts rather than production modules.

## Result and exact reduction

For the B22 spectator branch, let `L=n^2` and transfer shell energy by

```text
e_1=A+(L-5)t/4,
e_5=F-(L-1)t/4,
e_L=E+t.
```

This preserves

```text
q=4240+A+F+E,
D=20764+A+5F+LE,
```

while

```text
Q(t)=103252+A+25F+L^2E+(L-1)(L-5)t,
S=312,
T=1368.
```

On `C=0`, the exact spectral-moment identity reduces the common rate to

```text
r_S=r_D=3q{(57/13)/D-Q(t)/D^2}.
```

The systematic ledger contains 265,632 Fourier field evaluations and 248 numerical `C=0`
brackets:

| Family | Evaluations | `C=0` roots | Result |
|---|---:|---:|---|
| B22 three-shell base | 58,176 | 186 | all `r_S<0` |
| B22 enlarged shell-one reserve | 40,992 | 48 | all `r_S<0` |
| B22 twist augmentation | 46,704 | 14 | all `r_S<0` |
| B21-c shell transfer | 23,328 | 0 | no crossing |
| B21-b two-shell-five transfer | 96,432 | 0 | no crossing |

Across all 248 brackets, `r_S` lies between approximately `-2.6751445390` and
`-0.3460292995`. The JSON field called `C` is `r_S-r_D=(3/2)C_B25`; its zero set and sign
conclusion are unchanged. Because every crossing lies in one open half-plane, none can participate
in the required positive Farkas circuit, regardless of `C_tau` and `r_0`.

The independent continuous manifold probe found 22 further numerical solutions at one fixed
normalized `(S,D,0)` target. Their `C_tau` values cross both signs, but all `r_S` values remain in
`[-0.3600123,-0.3559174]`, so their reduced vectors also cannot surround the origin.

These are bounded and branch-local null results. They do not prove that `r_S<0` on every `C=0`
Fourier state. Their useful conclusion is narrower: passive spectator-shell transfers should be
deprioritized. The next family must vary active-triad amplitudes or phases so that `S` and its
material rate move while independent shell coordinates enforce fixed `q,D` and `C=0`.

## Replay

From the repository root, restore each `*.py.txt` file to the same basename without `.txt` in a
temporary directory. Restore `scipy_init.py.txt` as `scipy/__init__.py` and
`scipy_optimize.py.txt` as `scipy/optimize.py`; this minimal stub satisfies an unused import in
the frozen `b21_scout` helper. The multiprocessing searches require an execution context that
permits `ProcessPoolExecutor`.

The systematic runs were:

```text
PYTHONPATH=<temporary-directory>:tests .venv/bin/python <temporary-directory>/b26_three_shell_orientation_scout.py --workers 12 --points 101 --wave-min 2 --wave-max 10 --energies 10 50 200 1000 --one-energies 36 --five-energy 540 --output <temporary-directory>/b26_three_shell_orientation_scout.json
PYTHONPATH=<temporary-directory>:tests .venv/bin/python <temporary-directory>/b26_three_shell_orientation_scout.py --workers 12 --points 61 --wave-min 2 --wave-max 8 --energies 10 50 --one-energies 500 2000 10000 --five-energy 540 --output <temporary-directory>/b26_three_shell_high_one.json
PYTHONPATH=<temporary-directory>:tests .venv/bin/python <temporary-directory>/b26_twist_shell_scout.py --workers 12 --points 61 --phases 32 --wave-numbers 3 4 --energies 1000 5000 --one-energies 10000 50000 --five-energy 540 --output <temporary-directory>/b26_twist_shell_scout_small.json
PYTHONPATH=<temporary-directory>:tests .venv/bin/python <temporary-directory>/b26_twist_shell_scout.py --workers 12 --points 51 --phases 24 --wave-numbers 3 4 --energies 1000 5000 --one-energies 2000 5000 10000 --five-energy 5000 --output <temporary-directory>/b26_twist_shell_five5000.json
PYTHONPATH=<temporary-directory>:tests .venv/bin/python <temporary-directory>/b26_twist_shell_scout.py --workers 12 --points 51 --phases 24 --wave-numbers 3 4 --energies 1000 5000 --one-energies 2000 5000 10000 --five-energy 20000 --output <temporary-directory>/b26_twist_shell_five20000.json
PYTHONPATH=<temporary-directory>:tests .venv/bin/python <temporary-directory>/b26_c_shell_scout.py --workers 12 --points 81 --wave-numbers 2 3 --energies 10 50 200 --one-energies 42 500 2000 --two-energy 40 --output <temporary-directory>/b26_c_shell_scout_small.json
PYTHONPATH=<temporary-directory>:tests .venv/bin/python <temporary-directory>/b26_b_shell_moduli_scout.py --workers 12 --t-points 41 --angle-points 49 --wave-numbers 3 --energies 72 --one-energies 19600 22400 24696 27440 --five-energies 4400 --output <temporary-directory>/b26_b_shell_moduli_small.json
```

The final frozen B21-b source was rerun after its optional arguments were added. It reproduced the
archived JSON byte-for-byte with SHA-256
`8e4b2970f2aa215cb881e2a70247b8c2646074759d3fef0f83f757a16d9d1101`.

The continuous manifold probe uses

```text
PYTHONPATH=<temporary-directory>:src:tests .venv/bin/python <temporary-directory>/b26_shell_manifold_search.py
```

and writes its output to `/tmp/b26_shell_manifold_search.json`; copy that file to the temporary
directory before comparing it with the frozen artifact.

`SHA256SUMS` authenticates every frozen source and output in this directory.
