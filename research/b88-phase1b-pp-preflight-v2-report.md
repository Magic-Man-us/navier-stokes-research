# B88 Phase 1B P-P preflight v2

## Outcome

Both independently started 2D3C P-P grids passed every frozen gate.

| Grid | Status | `/usr/bin/time` wall | Peak RSS | Swaps | Process VmSwap |
|---|---|---:|---:|---:|---:|
| 3200^2 | `KernelPass` | 2.52 s | 1,220,368 KiB | 0 | 0 KiB before/final |
| 4096^2 | `KernelPass` | 3.48 s | 1,942,100 KiB | 0 | 0 KiB before/final |

The v1 failure artifacts remain byte-identical. V2 makes exactly one additional
adapter repair: `signed_axis(1)` returns the exact `int64` array `[0]`; every
other size delegates to the SHA-locked promoted implementation.

## Exact support and forgery gates

Both grids independently established:

- full launch support: 44
- P0 support: 40
- exact B(P0,P0) support: 462
- old 2304-mask retained support: 382
- prior omitted support recovered here: 80
- current strict-mask retained support: all 462
- exact input Hermitian, mean-zero, and physically divergence-free
- pair-sum alias check: 1,600 ordered pairs
- inclusive-boundary forgery rejected
- noncanonical modular-wrap forgery rejected
- transformed-coordinate projector forgery detected
- output Hermitian maximum: exactly 0 on both grids
- exact P-P digest:
  `48badcf56beeb5e7b7dac7d935a7f8f0a3bfa4d3142631119f5029c78d8c683d`
- prior-80 digest:
  `2e80a7908a6b3fa62b6e5a1923e93dd7f26d02bf5a7c4481f83a397fe4d1f67f`

## 3200^2 metrics

- strict rule: `3*abs(a)<3200`, `3*abs(b)<3200`, `m=0`
- exact-support reference L2: `821731249081852.2`
- exact-support FFT L2: `821731249081852.4`
- exact-support error L2: `0.19631373133510666`
- full retained error L2: `1.3804822904969936`
- global relative L2 error: `1.6799681064088197e-15`
- maximum mode error/reference maximum: `2.5656148591805966e-16`
- maximum per-mode relative error: `3.6080550169085993e-10`
- exact-zero maximum mode norm: `0.25972313397861396`
- exact-zero modes above the frozen gate: `0`
- divergence relative: `1.358067353911783e-16`
- physical-projector forgery relative error: `1.0459732395184551`
- FFT exact-support digest:
  `c49f27d7476164aa23782fbe3d12919d565a2883dc86ae2d69e985222e412d15`
- exact-zero/noise digest:
  `b76c8c378253a2226838764a527d57d78b6ff62b849677f9384ab371fe544174`
- declared peak/margin: `21621112832 B / 47098363904 B`
- process-record wall: `2.3955631079152226 s`

## 4096^2 metrics

- strict rule: `3*abs(a)<4096`, `3*abs(b)<4096`, `m=0`
- exact-support reference L2: `821731249081852.2`
- exact-support FFT L2: `821731249081852.6`
- exact-support error L2: `0.38147059371896236`
- full retained error L2: `1.4885223396778122`
- global relative L2 error: `1.8114466759551714e-15`
- maximum mode error/reference maximum: `4.75772797763078e-16`
- maximum per-mode relative error: `3.6401042836731403e-10`
- exact-zero maximum mode norm: `0.38400704120780604`
- exact-zero modes above the frozen gate: `0`
- divergence relative: `1.5908789002966602e-16`
- physical-projector forgery relative error: `1.0459732395184551`
- FFT exact-support digest:
  `62201a34e3be2b59f948fbed6b3e85f6b9bf3364a6784f74a50d257ae43b10f8`
- exact-zero/noise digest:
  `48a14690c4a4c01c9c1ef5744e93e1635510c7ccd79400175bb728994b6a17fa`
- declared peak/margin: `23085449216 B / 45634027520 B`
- process-record wall: `3.355688752606511 s`

The maximum per-mode relative error is governed by the smallest exact mode; the
global and reference-scaled gates remain near binary64 roundoff and pass the
frozen `2^-38` threshold.

## Files, locks, and commands

- v1 script SHA-256:
  `01fc1db40e89cfe33fc3b913c4cf6fb43965411a06534fae1fbeceae8705a74e`
- v1 failure report SHA-256:
  `b849063026c3c1b2eccd6579d75011ba4e24cb9ef2e9fb98177c8cdc49d6a502`
- v2 script: `/tmp/b88_phase1b_pp_preflight_v2.py`
- v2 script SHA-256:
  `51049b4b2b93deb4904c86d5207100e68d1cb97b59b4eba86bd6adbd7cf5fdee`
- promoted Phase 1A SHA-256:
  `d1350bfc9034fe68b408bdbadc2bc3588a6f7050ad65c4106315f48305f64889`
- launch source SHA-256:
  `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d`
- exact source SHA-256:
  `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346`

Both runs used the same environment and differed only in the final size token:

```bash
PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 \
PYTHONPATH=local-dependencies:tests:src \
/usr/bin/time -v .venv/bin/python \
  /tmp/b88_phase1b_pp_preflight_v2.py 3200
```

The second command replaced `3200` with `4096`.

## Truth boundary

These are one-time kernel preflights for the exact frozen P0 datum. They do not
validate time integration, truncation tails, an enclosure, arbitrary data, or a
regularity/Clay claim.
