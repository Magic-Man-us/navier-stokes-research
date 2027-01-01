# B256 horizontal-mean source-provenance run

## Result

B256 certifies the exact zero-streamwise-frequency stationary identity for

```text
v=G(y,z)e1+q(y,z)+w(x,y,z),  q=(0,V,Q),  Pi_x w=0:

P_0 G = R_w + beta(lambda(v)-5/2)G,
R_w=(Pi_x N(w))_1=-Pi_x(w.grad(w1)).
```

For the B233/B255 centered response `P_0 G=beta D_0 f`, stationarity therefore
requires

```text
R_w + beta(lambda(v)-5/2)G = beta D_0 f.
```

Incompressibility exposes the required source as a Reynolds-flux condition:

```text
Pi_(x,y) R_w = -d_z Pi_(x,y)(w1*w3),
Pi_(x,y)(w1*w3)
  = -(3 beta/2)sin(z) -(3 beta/4)sin(2z) + constant.
```

Thus the positive-frequency flux coefficients must be exactly `3 i beta/4`
at vertical frequency one and `3 i beta/8` at frequency two. If the entire
nonzero-`x` remainder has `w3=0`, its horizontal-mean streamwise source is
zero and it cannot supply this target.

The exact support ledger also shows that the B218+B220 packet, even after
adjoining B219's conditional selected-support ledger, has no fully horizontal
mean streamwise output. B219 did not prove existence of a global periodic
correction; the certificate does not say that it did.

Inside B214's `1/10` ball, B217 gives

```text
|lambda(v)-5/2| <= 67/162,
||G||_2 <= 11/10.
```

Consequently the spectral correction is at most `737|beta|/1620`, while the
missing source has norm `3|beta|/2`. The projected residual obeys

```text
||Pi_(x,y) R_str||_2 >= 1693|beta|/1620.
```

At the frozen `beta=10^-8`, this is exactly
`1693/162000000000 > 10^-8`. The audited support family therefore cannot
embed the centered response in a stationary state in that ball.

## Replay

From the repository root:

```bash
uv run python -m ns_persistence.certification.b256_horizontal_mean_source_provenance
uv run pytest -q tests/test_b256_horizontal_mean_source_provenance.py
uv run ruff check src/ns_persistence/certification/b256_horizontal_mean_source_provenance.py tests/test_b256_horizontal_mean_source_provenance.py
uv run mypy --strict src/ns_persistence/certification/b256_horizontal_mean_source_provenance.py tests/test_b256_horizontal_mean_source_provenance.py
/usr/bin/time -v uv run pytest -q tests/test_b254_frozen_streamwise_h2_inverse.py tests/test_b255_centered_source_residual_audit.py tests/test_b256_horizontal_mean_source_provenance.py
```

The focused B256 suite passes 7 tests in 0.21 seconds. The final adjacent
B254--B256 chain passes 30 tests in 34.74 seconds (`35.25` seconds wall under
`/usr/bin/time`), with 249,848 KiB peak RSS and zero swaps. Ruff and strict
mypy pass on the B256 source and test.

## Frozen identities

```text
plan     fd2a61252689d6220bfd4fd5532d41bc2d96f0999db06a21e6424542fbf05e1a
proof    77d82700809a3065fb56bf55313345bcd566fb1578288d3cebcef8d02494b099
source   e278900ee0ae04579d10841fd6bee12daeb379474561f09573903ffae856b588
test     c3f513ef43db9815f5ce396bf21da9a6be107acf0e17f8bf9643356351646a5a
payload  4afcf0db0df79ea574a46bf9e3cf16732f47e57bfc8266fcdb98a868d8dcdb67
report   05986c347205007f7be2627102316cb871baeaa9c4f03b52fb6ba1fb9aabb355
```

Two independent hostile reviews rejected earlier wording that implied a
constructed B219 correction and a broader response exclusion. The proof,
plan, schema, and report were narrowed to B218+B220 plus B219's conditional
selected-support ledger. Both reviewers returned GO on the final hashes.

## Scope and next gate

B256 is an exact source-provenance identity and an audited-support no-go. It
does not exclude arbitrary poloidal extensions, construct the required flux,
solve the state-dependent stationary system or planar equations, construct a
root, control a trajectory, prove Navier--Stokes regularity, solve the Clay
problem, or claim literature novelty.

B257 reverses the workflow: first factor the exact target correlation with a
real divergence-free poloidal field, then enumerate every quadratic output
before attempting closure. A successful factorization is only a source
construction, not a stationary root.
