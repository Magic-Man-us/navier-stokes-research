# B253a frozen streamwise L2 inverse

## Result

B253a certifies a universal `L2` inverse bound for the current frozen
streamwise operator:

```text
||K_bin||                         <= 0.003453862079463207...
||K||                             <= 0.003453862083760804... < 1/200
||P_beta^-1||_(L2 -> L2)          <= 4.00530899192453e20 < 1e21
B242+B239 bridge                  < 5e-12
```

The result is exact. Decimals are display values for rational quantities in
the report.

## Construction

The three sealed B234 binary coefficient arrays are interpreted at common
dyadic exponent `-141`. The exact cyclic low-to-high coupling Gram uses common
exponent `-282` and denominator `36`. It removes the mean and all eight B233
low rows, retains collisions before taking the Gram, and uses B242's signed
vertical representative. In particular, `+4096` wraps to `-4096` and `-4097`
wraps to `4095`.

The exact Gram digest is

```text
4178631a8a6e50a5e60d09b1420feb617719fb6125cf0e6135d55bee8fdc6168
```

and its componentwise Gershgorin numerator is

```text
3337115671175788968084597416382833293977504987664659900319297756528935744579448494.
```

A minimal `2^-100` dyadic square-root bracket gives the binary coupling norm.
B242 supplies the retained-grid analytic bridge, while B239 supplies the
orthogonal exterior-output bridge. B252's exact accretivity floor and B233's
high-block inverse bound then give the maximum row sum of the symmetric
two-block inverse majorant.

## Reproduction

Run from the repository root:

```console
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  .venv/bin/python -m \
  ns_persistence.certification.b253_frozen_streamwise_l2_inverse

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  .venv/bin/pytest -q \
  tests/test_b253_frozen_streamwise_l2_inverse.py
```

The production build completed in 8.84 seconds with 186,756 KiB peak RSS.
The final focused replay passed all 10 tests in 9.18 seconds with 200,860 KiB
peak RSS. Both runs swapped zero times. Ruff and strict mypy pass.

An independent hostile review found that the first draft discarded two
Nyquist-crossing retained interactions. The corrected implementation wraps
them cyclically; 56 stored Gram components changed, though the displayed norm
digits did not. Nyquist mutation sentinels and the corrected canonical hash
are now frozen.

## Frozen identities

```text
source   bfa35f52ef5a3ec1e048f117a22c2b54a73c75277e051e99ccaeb0334fbc6b1f
test     02d400648c6f7102cb3c5e2f849fcdd4f4c54e4a847ed4a5a051230a240b2108
proof    6d0d3fb81089bb21b0ec9b290f12e276b6ed16f589f72fb8a9b436945608e6cb
plan     d795b68839491fd94f6b7ee9f9db16749f334e133d2bc3d17c03519f4cd1599e
payload  a081f308f51657308cd8d56f78fa9be46c729dc92ea65ef83a884af0eb0ec099
report   7d8f007cea09b209ec06482f9fd56321e515e528a964a83a206d65ce5c9ff5a8
```

## Scope

B253a certifies an `L2` operator inverse constant only. The sharper weighted
Gram, an `H2` inverse constant, a selected source, its explicit response, the
other stationary equations, a stationary root, a trajectory, regularity, and
the Clay problem remain open.
