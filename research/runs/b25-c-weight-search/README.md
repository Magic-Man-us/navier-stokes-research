# Breakthrough 25 C-weight search evidence

This directory freezes the exploratory programs and machine-readable outputs used
to test the additional-`C` common-fiber strategy.  The programs retain their
original discovery form as `*.py.txt`; they are evidence, not production modules,
and therefore do not silently enter the repository's Python lint and type gates.

## What was tested

- `b25_polarization_c_pool_v2.json` records 93,504 phase/polarization states,
  including 46,622 with positive stretching, and 268 approximate common
  `(q,S,D,C)` groups containing 550 states.
- `b25_exact_phase_collisions.json` replays all 550 states with exact rational
  arithmetic and retains all 268 groups, with maximum multiplicity four.
- `b25_exact_phase_rates_all.json` evaluates the full `3K` nonlinear rates on
  every exact collision.  There are 259 groups with `C>0`, nine with `C<0`, and
  none with `C=0`.
- `b25_four_shell_c_zero.json` records 676,000 fresh four-shell states, 325,642
  with positive stretching, and no `C=0` candidate modulo 1,000,000,007.
- `b25_full_polarization_zero.json` exhausts all 524,288 `b`/`d` polarization
  codes.  Every denominator is valid, and none has `C=0` modulo the same prime.
- `b25_phase_slice_scout_100.json` records 4,900 phase circles and 78,400 field
  evaluations.  The 160 sign-crossing circles occur only in families `b` and
  `d`; exact algebraic replay shows their fixed rates cannot form the required
  positive circuit.

These are bounded null results, not an impossibility theorem.  They eliminate
the sampled families and motivate the next search: a shell-energy family on
`C=0` with variable-sign `r_D` at fixed normalized `(S,D)`.

## Replaying the discovery programs

Create a temporary directory and copy each `*.py.txt` file to the same basename
without `.txt`.  Keeping all sources together preserves the imports of
`b21_scout` and `b23_polarization_fibers`.  From the repository root, set
`PYTHONPATH=src:tests:<temporary-directory>` and run:

```text
python <temporary-directory>/b25_polarization_c_pool.py --workers 12 --sample-cap 20000 --output <temporary-directory>/b25_polarization_c_pool_v2.json
python <temporary-directory>/b25_exactify_phase_collisions.py --input <temporary-directory>/b25_polarization_c_pool_v2.json --output <temporary-directory>/b25_exact_phase_collisions.json
python <temporary-directory>/b25_exact_phase_rates.py --input <temporary-directory>/b25_exact_phase_collisions.json --output <temporary-directory>/b25_exact_phase_rates_all.json --workers 12 --minimum 2
python <temporary-directory>/b25_four_shell_c_zero.py --workers 12 --per-target 4000 --seed-base 60000000 --output <temporary-directory>/b25_four_shell_c_zero.json
python <temporary-directory>/b25_full_polarization_zero.py --workers 12 --names b d --output <temporary-directory>/b25_full_polarization_zero.json
python <temporary-directory>/b25_phase_slice_scout.py --workers 12 --codes-per-name 100 --angles 16 --output <temporary-directory>/b25_phase_slice_scout_100.json
```

The symbolic and rational-root programs replay the two exact algebraic phase
crossings documented in `proofs/additional-C-weight-fiber-reduction.md`.  Their
CLI arguments are listed by running the restored source with `--help`.

`SHA256SUMS` authenticates every frozen source and output in this directory.
