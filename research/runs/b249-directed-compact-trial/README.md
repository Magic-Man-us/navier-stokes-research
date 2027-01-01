# B249 exact-dyadic compact trial

`b249-trial.npz` is the canonical exact trial archive.  It stores block-scaled
int16 real and imaginary numerators, power-of-two scale exponents, and the
ordered mode list.  `b249-report.json` is the strict checkpoint binding those
bytes to the B249 representation theorem, nondirected survival replay, analytic
preflight, and negative scope flags.

Rebuild the report while replaying the full binary64 finite-head calculation:

```bash
OPENBLAS_NUM_THREADS=32 OMP_NUM_THREADS=32 \
  .venv/bin/python -m ns_persistence.certification.b249_exact_dyadic_trial \
  --replay research/runs/b249-directed-compact-trial/b249-report.json
```

Validate the artifact with

```bash
OPENBLAS_NUM_THREADS=32 OMP_NUM_THREADS=32 \
  .venv/bin/pytest -q tests/test_b249_exact_dyadic_trial.py
.venv/bin/ruff check \
  src/ns_persistence/certification/b249_exact_dyadic_trial.py \
  tests/test_b249_exact_dyadic_trial.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/b249_exact_dyadic_trial.py \
  tests/test_b249_exact_dyadic_trial.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/b249_exact_dyadic_trial.py \
  tests/test_b249_exact_dyadic_trial.py
```

Canonical identities:

```text
proof SHA-256
ab9d0ac9c11dc4a7e55a3e8643acae26f8dde8d5033732936d15bfd73b86966c

source SHA-256
028ec5822816872bd7bc8c043972b931e213ac08f22e58da69be320cb4057d8f

test SHA-256
d6339373911b43b25a76b4c9e792fc710f4bd816aee504e3f3cf69e65f695a0f

trial archive SHA-256
cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688

payload SHA-256
071608afcd7bf06769b0564da2d65c98f75dc32425860ab3b3425711db02d1b7

report SHA-256
c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043
```

The exact 86,628,830-byte archive decodes to a 271,616 by 153 unnormalized
trial with dyadic entries.  Its complete ambient census lies in
`|n|<=132`, `|m|<=512` outside the eight-dimensional B233 low space; 215,072
rows are nonzero and 56,544 are exact zeros.  The nonzero-mode list has
SHA-256 `366dbd7d5029347c58135ba024926ee890fe96618d857a2cc410151bbb5bb6be`.
Its repository-owned nondirected replay has metric Gershgorin floor
`0.8224523960614185` and sampled lower minimum `1.3245012774002082e-10`,
passing the `1.2e-10` survival gate.

Nine focused tests, including the full repository-owned replay, pass in 28.42
seconds with 8,947,140 KiB peak RSS and zero process swap.  The replay still
uses binary64 FFT, BLAS, solve, and eigensolve.  Its executable B233, B234,
B235, B241, and B245 dependencies and the B245 report/payload are sealed.  The
unpersisted complex64 predecessor and its measured transition to the archive
remain explicitly unsealed historical reconnaissance.  B249 does not prove
exact injectivity, directed positivity, adjoint-kernel absence,
Navier--Stokes regularity, or a Clay result.

After the repair audit, the complete B233--B249 chain passes all 158 tests in
235.93 seconds (`3:56.28` wall), with 19,547,720 KiB peak RSS and zero process
swap.  A second hostile review returned GO after independently reproducing the
nonzero-support hash, dependency identities, B247 formulas, convolution sign,
report bytes, and scope boundary.
