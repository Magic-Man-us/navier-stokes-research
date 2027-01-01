# B212 research record: compensated-stress inequality scout

## Design before execution

B212 numerically tests, but does not prove, the proposed blockwise estimates

```text
|ell Pi_h N(h)| <= C_s ||h||_L2 ||DN(v0)h||_Hs,  s in {1,2},
```

for `v0=(cos(z)+cos(2z))e1` and streamwise frequency `xi != 0`.
The experiment owns only finite Fourier matrices and their deterministic
recomputation.  It does not treat the exact `xi=0` kernel.

For one representative horizontal block `(xi,eta)`, Hermitian reconstruction
supplies the conjugate block `(-xi,-eta)`.  Each vertical coefficient is
expanded in an explicit orthonormal toroidal/poloidal divergence-free basis.
For input vertical modes `-N,...,N`, the output band is enlarged to
`-N-2,...,N+2`; no convolution row is truncated. The finite matrices are:

```text
R = Hermitian Reynolds-stress form,
G_s = A* W_Hs A,
A = the full projected DN(v0) convolution into the enlarged output band.
```

The target quotient is

```text
sup_c |c* R c| / sqrt((c*c)(c*G_s*c)).
```

For every positive scale `t`, its arithmetic-geometric representation is the
absolute generalized eigenvalue problem

```text
R c = lambda (t I + t^-1 G_s)c.
```

This follows from
`2 sqrt(a b) = inf_(t>0) (t a + b/t)`, after which the suprema over `c` and
`t` commute. The exact finite-dimensional supremum equals the supremum over
`t>0` of `2|lambda|`. B212 samples and locally refines this scalar scale; therefore
the reported witness is a numerical lower bound, not a certified supremum.
It also records the Cauchy--Schwarz operator upper bound
`||G^-1/2 R||_2`.

Finite direct sums need no separate optimizer: blockwise Cauchy--Schwarz
shows their constant is the maximum of their component constants.

## Executed grid

The rectangular scan used

```text
xi  = 1,2,4
eta = 0,1,2,4,8,16,32
N   = 8,16,32,64,128
```

for both `s=1` and `s=2`. The targeted `(xi,eta)=(1,0)` ladders then continued
through `N=256,512` for both output norms. All 512-cutoff diagnostics used the
complete 2050-dimensional input and 2058-dimensional output matrices.

## Result: H1 retains a critical-layer growth signal

The targeted lower-bound ladder is:

| `N` | retained lower ratio | maximizing scale |
|---:|---:|---:|
| 8 | 0.860495240 | 1.277982205 |
| 16 | 0.971256046 | 0.666670217 |
| 32 | 1.054062520 | 0.537284958 |
| 64 | 1.123109993 | 0.438412655 |
| 128 | 1.180957650 | 0.358052153 |
| 256 | 1.228110579 | 0.292477285 |
| 512 | 1.266360731 | 0.238968452 |

The final rectangular step, `64 -> 128`, grows by `1.05151`. It is the only
horizontal ladder whose final-step factor exceeds the declared `1.01` tail
signal. Extending to 512 confirms that the rise was not only an
under-resolution transient, but it still does not establish divergence.

Three deliberately elementary fits make that ambiguity explicit:

| model | full-sample RSS | prediction of 512 fitted only through 256 | relative error |
|---|---:|---:|---:|
| `C_inf-a N^-p` | 1.5192e-5 | 1.264367 | 0.157% |
| `a+b log N` | 3.8710e-3 | 1.323288 | 4.495% |
| `a N^p` | 6.6991e-3 | 1.353975 | 6.919% |

The bounded fit has `C_inf=1.42922` and `p=0.299` on this finite ladder. It
wins both displayed diagnostics, but a finite three-parameter fit is not an
asymptotic bound. The artifact freezes
`finite_model_comparison_decides_asymptotics=false`.

## Result: H2 stabilizes on the scanned grid

For `(xi,eta)=(1,0)`, the `H2` lower ratios are

```text
N=8       0.291016961
N=16      0.301851348
N=32      0.306408561
N=64      0.308827166
N=128     0.310042165
N=256     0.310658415
N=512     0.310968495
```

Across every scanned horizontal block, the largest `64 -> 128` factor is
`1.003934`; no `H2` ladder reaches the `1.01` tail signal. The eta tails are
especially flat: at `xi=1`, the final ratios are `0.208980` for `eta=2`,
`0.0907042` for `eta=4`, `0.0295288` for `eta=8`, `0.00845825` for `eta=16`,
and `0.00226995` for `eta=32`.

The `256 -> 512` factor is only `1.000998`. A bounded-limit fit gives
`C_inf=0.311086`, exponent `p=1.077`, full-sample RSS `1.31e-7`, and a
leave-512-out relative prediction error of `0.0595%`. As in the `H1` fit,
these finite numbers do not prove the asymptotic model.

This is numerical support for changing the analytic target from `H1` to
`H^s`, `s>3/2`; it is not a frequency-uniform coercivity theorem.

## Rank and conditioning audit

Every scanned `xi != 0` matrix had strictly positive `G_s` eigenvalues, so the
finite exact-kernel quotient is the identity. A detected nonpositive direction
is a hard failure; the implementation never silently applies an inverse on a
kernel.

One hostile rerun caught an audit defect before the `H2`, `N=512` artifact was
accepted. A conventional tolerance proportional to the largest eigenvalue
mislabeled five positive directions as a numerical kernel. At that cutoff the
smallest eigenvalue is `1.382213`, while the largest is `2.457861e11`; the
global tolerance was `7.16`, larger than genuine low-energy eigenvalues. The
corrected audit tests positivity directly, retains the full matrix, and records
both extreme eigenvalues. Cholesky factorization provides an independent
positive-definiteness gate in every scale solve.

## The 512 witness and independent replay

The maximizing 512 witness is poloidal to floating precision. In windows of
radius `pi/24` around the two simple zeros `z=pi/3,5pi/3`, it places:

- `18.64%` of input `L2` energy;
- `83.28%` of vertical-derivative energy;
- its derivative-energy peak within `0.001790` radians of a simple zero.

Only `7.78e-5` of its input `L2` energy lies at `|n| >= N/2`; this is a
resolved cusp-like concentration rather than a vector living only on the
cutoff modes.

An independent 8192-point physical reconstruction gives stress
`0.3024464975270171`, while the Hermitian Fourier form gives
`0.3024464975270175`, relative error `1.84e-16`. Parseval replays the input
norm exactly at stored precision and the output `H1` norm-squared to
`8.64e-15` relative error. The direct enlarged-band application of `A`
agrees with its matrix application to `1.47e-15` relative error.

## Behavior and evidence matrix

| Behavior | Risk | Evidence |
|---|---:|---|
| Basis is divergence free and orthonormal | high | direct coefficient audit |
| `A` includes every `n+-1,n+-2` output | high | enlarged-band direct replay |
| `R` is Hermitian and matches Reynolds stress | high | matrix/direct witness comparison |
| Scale formulation reconstructs its witness | high | generalized eigenvector ratio |
| Random search cannot exceed the retained witness | medium | fixed-seed samples |
| Resolution and horizontal-frequency trends are explicit | high | deterministic ladders |
| `H1` and `H2` use the requested Fourier weights | high | same `R,A`, separately rebuilt `G_s` |
| Physical witness has the reported critical-layer location | high | oversampled FFT reconstruction |
| Payload cannot claim a theorem | high | frozen Pydantic truth boundary |

## Explicit non-goals

No floating result is an inverse theorem, a uniform infinite-frequency bound,
an infinite-support branch exclusion, a continuation result, or a solution of
the Navier--Stokes regularity problem.

## Falsifiable next gate

The numerical gate is now sharp enough to choose the analytic target:

1. Prove or falsify a blockwise `H^s`, `s>3/2`, compensated estimate with
   constants tracked uniformly in `(xi,eta)`. The proof must use the Reynolds
   form itself, not a false scalar coercivity estimate for every Rayleigh mode.
2. If the `H1` endpoint remains relevant, replace dense diagonalization with a
   sparse/banded generalized eigensolver and continue the `(1,0)` ladder to
   `N=1024,2048`. A continued rise would reject the finite bounded-fit story;
   a plateau would still be evidence rather than proof.
3. Only after an analytic uniform estimate exists should it be inserted into
   the nonlinear eigenstate equation and tested against the exact horizontal
   stress identity.

## Reproduction

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -m \
  ns_persistence.experiments.compensated_stress_inequality_scout \
  --output research/runs/b212-compensated-stress-inequality-scout/b212-pilot.json \
  --h2-output research/runs/b212-compensated-stress-inequality-scout/b212-h2-pilot.json \
  --workers 16

OPENBLAS_NUM_THREADS=16 OMP_NUM_THREADS=16 .venv/bin/python -m \
  ns_persistence.experiments.compensated_stress_inequality_scout \
  --targeted-output \
  research/runs/b212-compensated-stress-inequality-scout/b212-h1-targeted.json

OPENBLAS_NUM_THREADS=16 OMP_NUM_THREADS=16 .venv/bin/python -m \
  ns_persistence.experiments.compensated_stress_inequality_scout \
  --h2-targeted-output \
  research/runs/b212-compensated-stress-inequality-scout/b212-h2-targeted.json

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/pytest -q \
  tests/test_b212_compensated_stress_inequality_scout.py
.venv/bin/ruff check \
  src/ns_persistence/experiments/compensated_stress_inequality_scout.py \
  tests/test_b212_compensated_stress_inequality_scout.py
.venv/bin/mypy --strict \
  src/ns_persistence/experiments/compensated_stress_inequality_scout.py \
  tests/test_b212_compensated_stress_inequality_scout.py
```
