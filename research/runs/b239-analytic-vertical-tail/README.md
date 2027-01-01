# B239 exact analytic vertical tail

This directory contains the exact rational certificate for the B234 infinite
heat-profile action outside the B238 signed 8192 vertical grid.

## Result

For every nonzero input supported in `|n|<=13`, `|m|<=128`,

```text
||1_{s>=4096 or s<=-4097} L_beta u||_2 / ||u||_2
    < 5773 / 10^156
    < 1 / 10^152.
```

The certificate uses no floating-point arithmetic. It does not enclose the
resolved difference between the infinite analytic operator and the 96-term
binary64 sampled operator used by B238.

## Reproduction

From the repository root:

```bash
uv run pytest -q tests/test_b239_analytic_vertical_tail.py
uv run ruff check src/ns_persistence/certification/b239_analytic_vertical_tail.py tests/test_b239_analytic_vertical_tail.py
uv run ruff format --check src/ns_persistence/certification/b239_analytic_vertical_tail.py tests/test_b239_analytic_vertical_tail.py
uv run mypy --strict src/ns_persistence/certification/b239_analytic_vertical_tail.py tests/test_b239_analytic_vertical_tail.py
sha256sum research/runs/b238-vertical-cutoff-replay/b238-report.json
```

The persisted certificate must equal
`build_b239_analytic_vertical_tail_certificate()` byte for byte after Pydantic
parsing. The source B238 report must have SHA-256
`029d28b5232553ff8ee1f15c85b6c85dbae01aafb97c14488eb1b05daaa10a26`.

The full derivation is in
`proofs/drafts/b239-analytic-vertical-tail-boundary.md`; implementation notes
are in `research/b239-analytic-vertical-tail-certificate.md`.
