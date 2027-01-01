# B170 exact canonical-center replay

This directory contains the direct ordered-triad stretching scan and the
strictly validated exact center-bridge certificate. No executable is tracked.

From the repository root, compile and replay the release scan:

```bash
g++ -std=c++20 -O3 -DNDEBUG -Wall -Wextra -Wconversion -Werror \
  research/runs/b170-canonical-center/b170-direct-triad-scan.cpp \
  -o /tmp/b170-direct-triad-scan-release
/tmp/b170-direct-triad-scan-release \
  research/runs/b168-directed-tail/b168-rho12-fixed-coefficients.txt
```

The independent undefined-behavior build is:

```bash
g++ -std=c++20 -O0 -g -fsanitize=undefined -fno-sanitize-recover=all \
  -Wall -Wextra -Wconversion -Werror \
  research/runs/b170-canonical-center/b170-direct-triad-scan.cpp \
  -o /tmp/b170-direct-triad-scan-debug
/tmp/b170-direct-triad-scan-debug \
  research/runs/b168-directed-tail/b168-rho12-fixed-coefficients.txt
```

Both outputs must match `b170-directed-triad-scan.json` byte-for-byte. Rebuild
the certificate with:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m ns_persistence.certification.stationary_center_bridge \
  research/runs/b166-radial-newton/b166_rho16_parameters.json \
  research/runs/b166-radial-newton/b166_rho32_parameters.json \
  research/runs/b168-directed-tail/b168-rho12-fixed-coefficients.txt \
  research/runs/b170-canonical-center/b170-directed-triad-scan.json \
  /tmp/b170-canonical-center-bridge.json
```

The replayed certificate must match `b170-canonical-center-bridge.json`.
Resource measurements are observations, not mathematical premises. B170 does
not certify the exact residual, a stationary root, NSE regularity, or the Clay
problem.
