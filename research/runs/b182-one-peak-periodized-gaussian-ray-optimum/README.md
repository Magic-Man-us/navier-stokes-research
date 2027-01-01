# B182 evidence: one-peak kinetically compatible algebraic contact

## Certified result

“One-peak” means one periodized Euclidean packet per fundamental cell, not a
proved unique spatial maximum. The primitive-mode certificate excludes only
nontrivial isotropic integer replication `T_nU(x)=U(nx)`; it does not exclude
anisotropic replication.

B182 has two exact layers.

1. A zero-image-error existence theorem uses the sealed compact positive-
   stretching profile and localized critical scaling to prove that some
   one-chart torus bubble has `Xi_D>1`.
2. A concrete periodized Gaussian at `lambda=10^7` has fully rational
   infinite-image tail bounds. It satisfies

```text
Xi_D>1,
Xi_H=Theta E/H>136,
10^-14<Theta<1.
```

The unique implicit `z_*>0` with `(1+z_*)exp(-z_*)=Theta` obeys `z_*<100`.
At `u_*=c_theta V_lambda`, the reference `E_ref=E_*exp(-z_*)` gives an exact
algebraic `F=0` contact and

```text
E_ref/H(u_*)=Xi_H/(1+z_*)>136/101>1.
```

This passes the actual scalar kinetic-energy budget. It does not construct a
preimage, trajectory, or first contact.

## Evidence design

The source locks the sealed B181 source, proof, certificate, and summary, plus
the compact positive-stretching and localized critical-scaling proofs. It
reparses B181 through local strict models and rehashes every B181 summary
artifact. It imports no B181 implementation.

The exact eager package execution closure remains fourteen modules. B182 locks
those bytes separately and promotes its own source through the B182 summary.
The tests observe a literal fresh `python -B -m ... build` subprocess and
require exactly those fourteen modules plus B182.

Independent test-side polynomial algebra reconstructs `W`, `curl W`, both
gradients, all four Euclidean moments, coefficient majorants, the rational
image tails, `q_D`, `q_H`, the `Theta` interval, the implicit-root bound, and
the primitive Fourier gate. Hostile JSON mutations are independently re-signed
without passing through production models before the final strict boundary.

## Sealed inputs

```text
B181 commit: 1724501e0632746f82e92af7d80a609271f6ce8f
B181 tag: breakthrough-181-kinetic-contact-exclusion
B181 source:  ce715f4f40d6e4e88f31379bb83ebfafa8d0fe21e2989d25df7b454a60db84ef
B181 proof:   23af65f1d04d0172f2f2dfa0adde82ab53f85cd6b632c6927224ed6cd490d8e7
B181 cert:    c370c6c09732abb46c2a1a835f140dd962c9b0bc4ad056a7ccd3dc0f7e9ace2d
B181 summary: 33f6a8245d16db2a3378e6e7a389259d1e38c4bee410b046160d6d7960a32c08
compact profile proof: d1217c83020ec91e55c8213c77373feeedfc9867021da412239a0e738674dbed
critical scaling proof: 884d912f994870fcaae1ddc7f8b7e0511064ed3040947a0e83ff7200decfa7f4
```

## Rebuild

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.periodized_gaussian_ray_optimum \
  build . \
  research/runs/b182-one-peak-periodized-gaussian-ray-optimum/b182-one-peak-periodized-gaussian-ray-optimum.json

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.periodized_gaussian_ray_optimum \
  summary . \
  proofs/b182-one-peak-periodized-gaussian-ray-optimum.md \
  research/b182-one-peak-periodized-gaussian-ray-optimum.md \
  research/runs/b182-one-peak-periodized-gaussian-ray-optimum/README.md \
  research/runs/b182-one-peak-periodized-gaussian-ray-optimum/b182-one-peak-periodized-gaussian-ray-optimum.json \
  research/runs/b182-one-peak-periodized-gaussian-ray-optimum/b182-summary.json
```

## Verification

```bash
PYTHONDONTWRITEBYTECODE=1 uv run pytest -p no:cacheprovider -q \
  tests/test_b182_one_peak_periodized_gaussian_ray_optimum.py
PYTHONDONTWRITEBYTECODE=1 uv run pytest -p no:cacheprovider -q \
  tests/test_b181_kinetic_contact_exclusion.py \
  tests/test_b182_one_peak_periodized_gaussian_ray_optimum.py
uv run ruff format --check \
  src/ns_persistence/certification/periodized_gaussian_ray_optimum.py \
  tests/test_b182_one_peak_periodized_gaussian_ray_optimum.py
uv run ruff check \
  src/ns_persistence/certification/periodized_gaussian_ray_optimum.py \
  tests/test_b182_one_peak_periodized_gaussian_ray_optimum.py
uv run mypy \
  src/ns_persistence/certification/periodized_gaussian_ray_optimum.py \
  tests/test_b182_one_peak_periodized_gaussian_ray_optimum.py
```

## Truth boundary

Verdict:

```text
EXACT_ONE_PEAK_PERIODIZED_GAUSSIAN_KINETICALLY_COMPATIBLE_ALGEBRAIC_CONTACT_ONLY
```

No forward preimage, reachability, trajectory, first contact, contact
derivative sign, continuation, blowup, regularity, or Clay result is certified.
