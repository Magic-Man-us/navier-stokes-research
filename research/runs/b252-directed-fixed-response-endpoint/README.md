# B252 directed fixed-response endpoint

## Result

The frozen B251 response passes the B252 exact lower-matrix gate:

```text
verdict = DIRECTED_FIXED_RESPONSE_LOWER_BOUND_ABOVE_1E_MINUS_10
g = 193460646476343800501910129205097504416
u = 1152921511389654708
lambda_min(L_X) >= (g/u) 2^-100
                = 1.3237114512680098e-10
10^10 g - u 2^100
  = 473104818834304794112941110193121150570550689792 > 0
```

This proves that the current analytic profile's adjoint is invertible. Since
the frozen forward operator is its adjoint, every mean-zero `L2` source is
compatible and has a unique `H2` streamwise response. This run does not
construct that response, close the coupled stationary equations, control a
Navier--Stokes trajectory, or prove global regularity.

## Reproduction

Run from the repository root with BLAS worker counts fixed:

```console
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  .venv/bin/python -m \
  ns_persistence.certification.b252_directed_fixed_response_endpoint

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  .venv/bin/pytest -q \
  tests/test_b252_directed_fixed_response_endpoint.py
```

The strengthened-truth production replay completed in 8:44.39 wall time, used
8,465,300 KiB peak RSS, swapped zero times, and exited zero. The final
truth-bound test replay passed all 17 tests in 8:44.64 wall time with 8,479,668
KiB peak RSS and zero swaps.

## Auditable quantities

```text
exact diffusion exponent = -275
exact diffusion digest = 412089f8a282028d02b4d0e89cac09e87aa4aa2f418844c8314cb9280ece6fc7
final hull exponent = -100
finite-action width upper = 2.616077412240311e-17
analytic epsilon upper = 7.764108208033155e-14
payload SHA-256 = ccd4e5c0b76cc547b8609c48eb2fb84e5e15db2dd537705557af7772b0e8fd3a
```

Canonical artifact SHA-256 values:

```text
b252-preconditioner.npy  1078e5c486721df949fac86dd48115615af96d5525fab34934c06140b90c0652
b252-final-hull.bin      f90d2a9b48c093eedc45c7dffa34ff844f18aec46f0139efb0310823795253fb
b252-report.json         2c44c842ac946e84ba97158bc3ee247ccab0edad04a3c3f39edf834d9a74a661
```

The report model validates all dependency hashes, its frozen payload hash, the
exact lower-bound identity, the exact robustness-margin identity, and the
integer threshold comparison. The verifier separately checks both external
artifacts before doing the expensive replay. The test suite mutates the
payload, truth boundary, preconditioner, and final hull and requires each
mutation to fail closed. Hull generation precedes report publication, so the
build command can bootstrap a missing hull rather than requiring its output as
an input.
