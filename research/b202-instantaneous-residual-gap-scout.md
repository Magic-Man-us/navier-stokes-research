# B202 research record: instantaneous residual-gap scout

## Question

B198 pays for spectral-centroid growth with centered Fisher action.  B201
rewrites the remaining gap as a square.  B202 asks whether the instantaneous
Cauchy quotient

```text
rho = C^2/(4 E A_c V)
```

might obey a uniform `rho <= kappa < 1` on NSE states.  Such a gap would improve
every upward toll from `2 log q` to `2 log(q)/kappa`.  Conversely, a positive
nondegenerate state with `rho=1` would defeat any positive B201 square-residual
episode constant after the exact ray tuning recorded in the proof.

## Exact reduction

The proof in `proofs/b202-instantaneous-residual-gap-reconnaissance.md` identifies
`rho` as a squared Hilbert-space cosine.  It also shows:

- equality is the nonlinear eigenstate equation
  `N=beta(L-E/H)u`, `beta>0`;
- every positive nondegenerate equality state has strict stretching `S>0`;
- such an equality state cannot be strictly homochiral;
- all positive amplitudes of one fixed shape have the same `rho`;
- at amplitude `a/nu=4V/C`, the B201 square-residual/log-rise ratio is exactly
  `2(1-rho)/rho`.

The numerical objective is therefore `rho` itself.  Nonlinear-eigen alignment
is retained as an observational cross-check, not folded into the optimizer.

## Pinned states

The source byte-locks and reconstructs the frozen B192 and B196 source and
pilot artifacts, B185's ETDRK2 `phi`-array source used by the B196 replay, and
the shared spectral implementation.  All six input files are verified before
any B192/B196 reconstruction begins.  It uses their physical side-`2*pi`,
unit-viscosity Fourier normalization without inserting any hidden volume
factor.  Both the repository nonlinear path and an independently spelled-out
`P(u cross omega)` path are evaluated.

| State | `rho` | nonlinear-eigen alignment |
|---|---:|---:|
| B192 `lambda=1.5`, `N=48` | 0.010584793205429472 | 0.0106219020608628 |
| B192 `lambda=2`, `N=48` | 0.010801456614997736 | 0.01083842279858625 |
| B196 fine trajectory, `t=0` | 0.010584793205429472 | 0.0106219020608628 |
| B196 fine trajectory, final time | 0.1866561849214257 | 0.19727562786360148 |

These values do not suggest instantaneous saturation, although the B196 rise
shows that trajectory evolution can materially change the quotient.

## Deterministic finite search

The search family has eight positive representative helical modes and their
Hermitian partners:

```text
(1,0,0), (0,1,0), (0,0,1), (1,1,0),
(1,0,1), (1,1,1), (2,1,0), (2,1,1).
```

Their span has rank three.  Every share remains positive, so every searched
field is genuinely three-dimensional and multishell, although the dedicated
seeds approach a single-shell Beltrami boundary.  The `N=20` grid satisfies
`6*bandwidth < N`, so the strict `abs(k_i)<N/3` mask retains the entire
quadratic convolution of this bandwidth-two family.

The frozen schedule is:

- 512 deterministic projective shapes;
- 48 logarithmic near-single-shell bifurcation seeds with off-shell energy
  from `10^-1` through `10^-6`;
- eight best starts, each followed by 512 deterministic local proposals;
- eight deterministic thread workers;
- direct recomputation of the winning nonlinear diagnostics.

The best state came from initial candidate 281 and local restart rank 2:

```text
rho                                      = 0.44710800655332616
nonlinear-eigen alignment                = 0.4474059567490321
a/nu                                     = 102.24458419813416
(log x)'/nu                              = 0.10707721374100831
B201 square residual density/nu          = 0.26482251845302474
B201 square residual / log-rise          = 2.473192093824564
primary/direct maximum relative error    = 0
```

No declared candidate reached the predeclared `rho>=0.9` near-saturation gate.
This is a bounded numerical NO-GO for this family and optimizer only.  It is
not evidence for a universal gap over arbitrary Fourier support.

## Reproducibility

From the repository root:

```bash
.venv/bin/python -m ns_persistence.experiments.instantaneous_residual_gap_scout \
  --root . \
  --output research/runs/b202-instantaneous-residual-gap-scout/b202-pilot.json \
  --workers 8
.venv/bin/pytest -q tests/test_b202_instantaneous_residual_gap_scout.py
.venv/bin/ruff check src/ns_persistence/experiments/instantaneous_residual_gap_scout.py \
  tests/test_b202_instantaneous_residual_gap_scout.py
.venv/bin/ruff format --check src/ns_persistence/experiments/instantaneous_residual_gap_scout.py \
  tests/test_b202_instantaneous_residual_gap_scout.py
.venv/bin/mypy --strict src/ns_persistence/experiments/instantaneous_residual_gap_scout.py \
  tests/test_b202_instantaneous_residual_gap_scout.py
```

The focused suite includes an exact abstract residual calculation, amplitude
and orientation checks on an actual Fourier shape, serial/thread determinism,
dependency and payload mutations, copied-root B185 deletion and harmless-byte
mutation failures, a hard-coded pilot digest, and a full fresh byte replay.

## Strict conclusion

The exact algebra identifies a sharp next obstruction: either prove a uniform
gap from the nonlinear eigenstate equation, or find a positive nondegenerate
solution/near-solution.  This pilot found neither.  It proves no trajectory
existence beyond standard local smooth evolution, no history estimate, no
continuation theorem, no all-data regularity result, and no Clay result.
