# B178 instantaneous NSE transversality evidence

This directory freezes the exact direct six-row convolution/interval-LDL
replay and the strict certificate for instantaneous NSE non-tangency at the
sealed B175 stationary shape.

The matrix acts on the coefficient sequence
`wtilde_hat=sqrt(V)*w_hat`. Its output uses `ell2_seq`, not physical `L2` of a
formal scaled field. Parseval is applied only at the end:

```text
||sqrt(V)*R_hat||ell2_seq=||R||L2_physical.
```

The certified conclusion is

```text
inf_(a,alpha in R,c in R3)
  ||a*N(w)-nu*Lambda*w-alpha*w+c_dot_grad*w||L2 > nu/26
```

for every `nu>0`. This is instantaneous non-tangency only, not trajectory
control, blowup, NSE regularity, or a Clay result.

## Replay

From the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python \
  research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.py \
  research/runs/b166-radial-newton/b166_rho32_parameters.json \
  /tmp/b178-direct-transversality.json

cmp /tmp/b178-direct-transversality.json \
  research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.json

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.stationary_shape_nse_transversality \
  build . \
  research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.json \
  /tmp/b178-instantaneous-nse-transversality.json

cmp /tmp/b178-instantaneous-nse-transversality.json \
  research/runs/b178-instantaneous-nse-transversality/b178-instantaneous-nse-transversality.json

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.stationary_shape_nse_transversality \
  summary . \
  proofs/b178-instantaneous-nse-transversality.md \
  research/runs/b178-instantaneous-nse-transversality/README.md \
  research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.py \
  research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.json \
  research/runs/b178-instantaneous-nse-transversality/b178-instantaneous-nse-transversality.json \
  /tmp/b178-summary.json

cmp /tmp/b178-summary.json \
  research/runs/b178-instantaneous-nse-transversality/b178-summary.json

PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider \
  tests/test_b178_instantaneous_nse_transversality.py
```

The direct replay uses three deterministic `fork` workers for 128, 160, and
192 bits. It performs no FFT and no floating allowance. Inputs are parsed as
exact binary64 dyadics; convolution identities are exact; every matrix,
Gram, and LDL rounding is outward. The three interval matrices must nest.

The certificate independently re-hashes the rho32 input/parser, B170
normalization artifacts, sealed B175 artifacts, direct verifier, and direct
result before rebuilding its arithmetic.
