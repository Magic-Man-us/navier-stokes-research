# B250 exact trial coercivity

B250 proves two independent exact rank statements for the sealed B249 trial.
A 153 by 153 dyadic minor has nonzero determinants over three Gaussian finite
fields.  Separately, exact signed-integer accumulation of four weighted Grams
and a frozen dyadic congruence prove

```text
lambda_min(U^* D_Q U) > 21,808,271.
```

`b250-preconditioner.npy` stores the 153 by 153 Gaussian-integer
preconditioner as interleaved little-endian int64 real and imaginary planes.
`b250-report.json` binds that artifact, the B249 dependencies, the exact Gram
hashes and norm caps, the modular witnesses, the coercivity calculation, and
the negative scope boundary.

Rebuild the report:

```bash
.venv/bin/python -m \
  ns_persistence.certification.b250_exact_trial_injectivity \
  research/runs/b250-exact-trial-injectivity/b250-report.json
```

Run the focused gates:

```bash
.venv/bin/pytest -q tests/test_b250_exact_trial_injectivity.py
.venv/bin/ruff check \
  src/ns_persistence/certification/b250_exact_trial_injectivity.py \
  tests/test_b250_exact_trial_injectivity.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/b250_exact_trial_injectivity.py \
  tests/test_b250_exact_trial_injectivity.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/b250_exact_trial_injectivity.py \
  tests/test_b250_exact_trial_injectivity.py
```

Canonical identities:

```text
proof
e787429616854d3534d72deba1b66408a81b0b82886f3aa4310fd5b3384a52f1

source
3ee1d64a9cd3aaf1c9b5c3d6a9a1921a1c0707f08f7556d1d4c1309012095b93

test
df9efe0858c46161683752ea1ba2807d4ed11b74ccea456ab75cb39ecc32baf5

preconditioner
97f7b50bed70ba01a19cafc408021b18482d1b14f65db4957a599e6ba11ac972

payload
6d1eb6934adad9b50449566cbd5c1ebad5e69e081afc3c714796cb48c32e9336

report
4199cd56bb3247333b1b09afa875eeb8921df0ee13ce555143223ff0d11a71ef
```

The exact Gram hashes are

```text
G_0  769b9265eaccffc9aab80dd5cbfd4b3eafc0ea911fe35d22b8633c59c7710d09
G_n  72170439b19630e5587495ef57b2deca19b0d24101e0501d906f7cb4ff0be52d
G_m  cce7db0c65395cef4b78b447748c452a7b444f0d49e4a8b599a2a9a20d522c1a
G_D  f4d9e41ebfd42a2157d78f7f8bafbe8200232efe9c131923a0271c9aed2e4e8c
all  22bd48c7c3ef3c2b60fdaaf00500d80675e0da4c869e233efd19c625110a4d33
```

Two independent hostile reviews returned GO.  One reproduced exact entries
with Python integers; the other recomputed all four matrices using a separate
997-row subchunk schedule and rebuilt the congruence.  Both verified the
int64 overflow proof, direct diffusion identity, norm ceilings, modular
determinants, exact lower bound, hashes, and scope.

Eleven focused tests pass in 13.25 seconds.  The certificate intentionally
uses the Unix `fork` multiprocessing context and is scoped to the current
Linux runtime.  B250 does not direct the finite-head action or source cross,
certify the final 8 by 8 lower matrix, decide the full adjoint kernel, or prove
Navier--Stokes regularity or the Clay problem.

The adjacent B249--B250 gate passes all 20 tests in 42.83 seconds.  The full
B233--B250 integration gate passes all 169 tests in 251.57 seconds (4:11.94
wall time), averages 1,463% CPU, reaches 19,539,164 KiB peak resident memory,
and uses zero swaps.  Ruff and formatting pass for the B250 source and test,
and strict mypy reports no issues in 363 source files.
