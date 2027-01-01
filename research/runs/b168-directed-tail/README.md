# B168 directed tail-multiplier replay

This directory freezes the first exact B168 component. The primary report is
`b168-directed-tail-multiplier.json`; `b168-directed-input.json` records the exact dyadic,
support, algebraic-enclosure, and fixed-point inputs; and `b168-directed-grid-scan.json` records
the direct N24 scan.

From the repository root, regenerate the coefficient and root tables with

```bash
PYTHONDONTWRITEBYTECODE=1 uv run python \
  -m ns_persistence.certification.stationary_tail_multiplier \
  research/runs/b166-radial-newton/b166_rho16_parameters.json \
  /tmp/b168-directed-tail-replay
```

Compile and run the direct release scan with

```bash
g++ -std=c++20 -O3 -DNDEBUG -Wall -Wextra -Wconversion -Werror \
  research/runs/b168-directed-tail/b168-direct-scan.cpp \
  -o /tmp/b168-direct-scan-release
/tmp/b168-direct-scan-release \
  /tmp/b168-directed-tail-replay/b168-rho12-fixed-coefficients.txt \
  /tmp/b168-directed-tail-replay/b168-root24-table.txt
```

The independent debug/undefined-behavior replay is

```bash
g++ -std=c++20 -O0 -g -fsanitize=undefined -fno-sanitize-recover=all \
  -Wall -Wextra -Wconversion -Werror \
  research/runs/b168-directed-tail/b168-direct-scan.cpp \
  -o /tmp/b168-direct-scan-debug
/tmp/b168-direct-scan-debug \
  /tmp/b168-directed-tail-replay/b168-rho12-fixed-coefficients.txt \
  /tmp/b168-directed-tail-replay/b168-root24-table.txt
```

Both builds must emit bytes with SHA-256
`72c9d1d6698d467c03578c30310685e4a1a384c0fcad72e5433c294ef7fae280`, matching
`b168-directed-grid-scan.json`.

No executable is tracked. `b168-resource-measurements.json` records one host run and is not a
mathematical premise. `b168-summary.json` and `b168-environment.json` lock the tracked inputs,
sources, packages, and proof boundary. This evidence proves only the fixed rho12 N24 multiplier
bound; all stationary, coercivity, Ward, regularity, and Clay claims remain false.
