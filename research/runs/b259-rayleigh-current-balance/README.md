# B259 exact Rayleigh current balance

Status: `PROVEN_ANSATZ_SCOPED`

Applies to Clay case: `NONE`

B259 is the terminal B-series checkpoint. No B260 is planned. The certificate
concerns the stationary modified equation

```text
F(v,beta)=N(v)-beta*(L-lambda(v))*v,  L=-Delta,
```

for one `y`-independent, zero-`e2` Hermitian horizontal poloidal pair and its
horizontal mean. This is a two-dimensional ansatz with no vortex stretching, not the
three-dimensional Navier--Stokes regularity problem.

## Certified exact gates

- the nonzero block has the sign
  `i*a*R_a*phi=beta*(D_a+lambda)*D_a*phi`;
- within the zero-`e2` poloidal subspace, the nonzero-mode scalar-curl reduction
  is equivalent to the solenoidal `e1,e3` velocity block because the determinant
  magnitude is `a^2+m^2>0`; no equivalence is claimed for a general
  `y`-independent solenoidal block with an `e2` component;
- the state-dependent Rayleigh quotient is real and its first variation in a
  nonzero horizontal block vanishes by Fourier orthogonality;
- the Hermitian-pair stress is `-2*a*J`, while the
  `Re(phi*exp(i*a*x))` convention gives `-a*J/2`;
- the current identity is evaluated on a nontrivial exact Fourier sample;
- the beta-cancelled pointwise constraint is derived without dividing by the
  shear;
- its integrated form is exactly the Rayleigh-quotient identity and supplies
  no frozen-`lambda` `a=2` exclusion or low-mode fraction bound;
- for `beta!=0`, exact `f^2` frequency arithmetic excludes an isolated-pair
  solution whose vertical streamfunction support has diameter at most two;
- the doubled-block Wronskian sign is reconstructed exactly;
- the endogenous shell-one Kolmogorov field passes the full projected
  stationary equation, while the external `Lambda=2` sentinel fails both the
  viscous and mean equations;
- the classical and piecewise-distributional exact-kernel boundaries are
  recorded separately from the unresolved near-kernel problem.

All arithmetic is integer or `fractions.Fraction`; the source imports neither
NumPy nor SymPy.

## Replay

From the repository root:

```bash
PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.b259_rayleigh_current_balance --write-report
.venv/bin/pytest -q tests/test_b259_rayleigh_current_balance.py
.venv/bin/ruff check \
  src/ns_persistence/certification/b259_rayleigh_current_balance.py \
  tests/test_b259_rayleigh_current_balance.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/b259_rayleigh_current_balance.py \
  tests/test_b259_rayleigh_current_balance.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/b259_rayleigh_current_balance.py \
  tests/test_b259_rayleigh_current_balance.py
```

The focused suite has 12 tests. It checks byte-identical report replay,
dependency hashes, exact sign and frequency sentinels, the full Kolmogorov
control, the external-`Lambda` failure, strict Pydantic tamper rejection, and
the terminal truth boundary.

## Frozen identities

| Artifact | SHA-256 |
|---|---|
| Plan | `7b9644b2e77f8a52c1359a64e6af1b770301d667dbeb2ac1b1bcc6c7e0152005` |
| Proof | `4e1dda1b2bd33bf0f36fd5d1eee91aa2b002a8ddb2f0e4926ed7f14d63ddc51b` |
| Source | `d2221a5e3cecde698d2a79a75fbe17be3a4e2cc03e5dda61ad46634437c8b8e2` |
| Tests | `e5960eb9635d78acdf339c7ff3d7c1bcc4d78349cb59a3ba9b6b71791ef4977e` |
| Payload | `2fa80411c7b86d9f5081d98f4326a49ae19cba0d0284a52831aa0c931856cfc6` |
| Report | `87b500f2247d9961be6dbbd8d73df77f72a6384d9a3aea839099947f83e5e217` |

## Boundary

The diameter-two result is for `beta!=0` and an isolated horizontal pair.
Cross-block
fields, beta-dependent near-kernels, coercivity, quantitative shell escape,
and general stationary roots remain unresolved. The artifact constructs no
trajectory, proves no three-dimensional regularity result, does not solve the
Clay problem, and makes no literature-novelty claim.
