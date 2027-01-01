# B255 centered-source and residual audit run

## Result

B255 certifies the exact affine reformulation

```text
G = f + H
P_beta H = -f'Q  <=>  P_beta G = beta Df
Df = (3/2)(cos z + cos 2z)
```

At `beta=10^-8`, the centered source has exactly four coefficients,

```text
(beta Df)_(0,+-1) = (beta Df)_(0,+-2) = 3/400000000
||beta Df||_2 = 3/200000000 = 1.5e-8.
```

The audit separates two equations that the earlier response plan had not put
in one ledger:

```text
correction residual = N_str-beta D(G-f) = beta Df-P_beta G
full-field residual = N_str-beta DG     = -P_beta G.
```

Therefore an exact solution of the B233 forced correction equation leaves the
nonzero full-field residual `-beta Df`.

For the fixed complete B234 planar profile, `beta=10^-8`, `lambda=5/2`, and
arbitrary mean-zero `G in H2(T2)`, frozen streamwise stationarity requires
`P_beta G=0`. B252/B254 invertibility forces `G=0`. This excludes a nonzero
streamwise field throughout that `x`-independent 2D3C class.

The theorem does not cover a changed planar profile/operator, the
state-dependent spectral value, or `x`-dependent fields whose quadratic
interactions force the zero-`x` streamwise projection.

## Numerical reconnaissance

Binary64 block solves were used only to choose the next proof gate. Recentring
reduced the source norm from about `2.236e-4` to exactly `1.5e-8` and reduced
the smallest-cutoff response `L2` norm from about `1.01` to `0.0346`. It did
not remove the vertical `H2` cutoff growth: the centered response `H2` scout
rose from `28.92` at `(Ny,Nz)=(17,224)` to `59.33` at `(17,512)`.

No solver output is imported by the exact certificate. The full scout table
and resource measurements are in the B255 plan.

## Replay

From the repository root:

```bash
uv run python -m ns_persistence.certification.b255_centered_source_residual_audit
/usr/bin/time -v uv run pytest -q tests/test_b255_centered_source_residual_audit.py
/usr/bin/time -v uv run pytest -q tests/test_b254_frozen_streamwise_h2_inverse.py tests/test_b255_centered_source_residual_audit.py
uv run ruff check src/ns_persistence/certification/b255_centered_source_residual_audit.py tests/test_b255_centered_source_residual_audit.py
uv run mypy --strict src/ns_persistence/certification/b255_centered_source_residual_audit.py
```

The focused suite passes 7 tests in 0.25 seconds. The final proof-bound
B254--B255 chain passes 23 tests in 34.64 seconds (`35.13` seconds wall under
`/usr/bin/time`), with 249,404 KiB peak RSS and zero swaps.

## Frozen identities

```text
plan     d1ba760bbff2e4129fc4e6749076d89552f0e6b80695188395ff35a7c15280c8
proof    cdeb554717eacd377d843a98bcc2bd8f6a1c6a104fca0b434341da7ad020800b
source   fafccaebd3251caf1ebb44b5fcf384cfaf10ce83f84c40198c3cff5080ff94c3
test     545bfba2fef45770976f37343df2c7cce2211f4316858a6db2c6e931356e3164
payload  1c4029c18e2f09138f82c8a9f8fd91e127ad681c056b970536e1f3e426d9eebe
report   3e0ecf98aeb35463e2a7ba1eefc81360dd1ef47a462688e12049c8339c34dfba
```

One hostile review independently reconstructed every exact coefficient, norm,
dependency hash, and residual identity and returned GO. A second hostile
review first rejected the imprecise phrase “two-component” and an ambiguous
extra-channel escape. The theorem and schema were narrowed to the complete
fixed-profile `x`-independent 2D3C class, the full-vector and streamwise
state-dependent spectral corrections were separated, and a universal
binary64 claim was replaced by the observed-run statement. The corrected
bytes then received GO.

## Scope

B255 is an exact route audit and a real ansatz-scoped no-go. It is not a
source-response enclosure for the stationary problem because the complete
stationary source has not yet been assembled. It does not close the larger
state, solve the planar equations, construct a stationary root, control a
trajectory, prove Navier--Stokes regularity, solve the Clay problem, or claim
literature novelty.
