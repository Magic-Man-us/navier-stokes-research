# B88 Phase 1B direct fine-cross preflight v2

## Terminal result

`KernelPass`

The frozen 2560^2 x 30 binary64 kernel computed only

`Q(P0,S0) = P0 x curl(S0) + S0 x curl(P0)`.

P0 was inverted on the 2560^2 transformed horizontal lattice, S0 was inverted
on the 30-point vertical line, and the three direct physical cross components
were transformed forward on 2560^2 x 30. No P-P product entered the floating
path.

## Exact and structural gates

- U0 support: `44`
- P0 support: `40`
- S0 support: `4`
- full exact nonlinear support: `622`
- exact P-P support: `462`
- fine retained P-P control census: `414`
- exact Q support: `160`
- retained Q support: all `160`
- Q vertical bands: `{-2,-1,1,2}`
- exact B(S0,S0): zero
- exact nonzero-vertical part of B(U0,U0): exactly Q
- P0 contains only `m=0`
- S0 contains only horizontal-zero modes in velocity component one
- strict mask: `3*abs(a)<2560`, `3*abs(b)<2560`, `3*abs(m)<30`
- exact input Hermitian, mean-zero, and physically divergence-free
- ordered pair-sum alias checks: `1936`
- retained pair-sum checks: `1718`
- inclusive-boundary forgery rejected
- noncanonical modular-wrap forgery rejected
- wrong transformed-coordinate projector forgery detected
- exact Q digest:
  `1bbe779371f9982abafd5916b11bf9bf5585ab1d339478a0f8deb34b47233ea6`
- P0 digest:
  `60fb6d5c8f2891e0e993127957015c143ecda5baf45062999dcad5230e8d29b9`
- S0 digest:
  `f2da0024ae8329d6f11d483118858ec2a94de99bdb1cfeb5b282d233e4dadb8e`
- P-P control digest:
  `48badcf56beeb5e7b7dac7d935a7f8f0a3bfa4d3142631119f5029c78d8c683d`

## Raw candidate metrics

These metrics were serialized before the Pydantic gate model was constructed.
The gated model then accepted the identical values.

- binary64 gate: `3.637978807091713e-12` (`2^-38`)
- reference L2: `8856690265.310022`
- FFT exact-support L2: `8856690265.310024`
- full target output L2: `8856690265.310024`
- exact-support error L2: `2.268238079402671e-06`
- full target error L2: `3.2347104722087983e-06`
- global relative L2 error: `3.6522790967169153e-16`
- maximum mode error: `9.990270677040044e-07`
- maximum mode error/reference maximum: `3.57655369417488e-16`
- maximum per-mode relative error: `4.302241917517908e-15`
- reference maximum mode norm: `2793267354.915197`
- reference minimum mode norm: `56715.44184671903`
- exact-zero complement maximum norm: `1.564117609165391e-07`
- exact-zero complement modes above gate: `0`
- exact-zero complement bitwise-nonzero modes: `55362970`
- output mean before zero: `2.032283142813002e-12`
- output mean/reference maximum: `7.275648495432697e-22`
- output Hermitian maximum: exactly `0`
- output divergence maximum: `0.0009765625036379788`
- output divergence relative: `6.183131404218938e-18`
- wrong-projector relative error: `0.6414430902829802`
- FFT Q digest:
  `76764b83eaeefa3518a570c33bd0b9e1368b6d0510fb0b74dd932967a75e9ac9`
- exact-zero complement digest:
  `9c5e4a70c18fda97e6074a38b5fcc1e2883bec3a73d383f1109b229f2354d797`
- wrong-projector digest:
  `9a0f833e4e937f57585893262c4ae841c072066425035f8f2adbf17d55827588`

The exact-zero complement scan covered the entire retained target complement,
including `m=0`. Its many bitwise-nonzero values are binary64 FFT residue; none
exceeded the frozen reference-scaled gate.

## Inverse-transform checks

- P inverse maximum imaginary: `8.149072527885437e-10`
- P-curl inverse maximum imaginary: `6.500974291165297e-06`
- S inverse maximum imaginary: `6.122378273916063e-17`
- S-derivative inverse maximum imaginary: `1.2274237331884345e-16`

Each inverse was checked against its own frozen relative Hermitian threshold
before products were formed.

## Resource evidence

- declared peak: `34846277632 B`
- 64 GiB cap: `68719476736 B`
- declared margin: `33873199104 B`
- host MemAvailable before allocation: `120720302080 B`
- process-record wall: `21.28007830772549 s`
- `/usr/bin/time -v` elapsed: `21.55 s`
- user/system CPU: `19.30 s / 2.24 s`
- maximum RSS: `14326604 KiB`
- `/usr/bin/time -v` swaps: `0`
- process VmSwap before/final: `0 KiB / 0 KiB`
- FFT workers: at most `32`
- wall guard: `1800 s`
- RLIMIT_AS: `64 GiB`
- NumPy: `2.4.3`
- SciPy: `1.18.0`

## Frozen files and provenance

- v2 script: `/tmp/b88_phase1b_cross_preflight_v2.py`
- v2 script SHA-256:
  `0de78614a9ad49fe2386594cc0c04723dcf96e864e075e48b9b8bfc59d29a8d2`
- preserved v1 combined-path script SHA-256:
  `ba5a99d443cff909624545d7e0eb878e662047f7f77468387e4b8f369234081f`
- promoted Phase 1A source SHA-256:
  `d1350bfc9034fe68b408bdbadc2bc3588a6f7050ad65c4106315f48305f64889`
- launch source SHA-256:
  `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d`
- exact convolution source SHA-256:
  `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346`

The script passed Ruff, format, static import, source locks, and its preallocation
ledger before the sole dense run. It was not edited afterward.

## Command

Run from the theorem repository:

```bash
PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 \
PYTHONPATH=local-dependencies:tests:src \
/usr/bin/time -v .venv/bin/python \
  /tmp/b88_phase1b_cross_preflight_v2.py
```

## Truth boundary

This is a one-evaluation binary64 kernel preflight for one exact frozen datum. It
shows that the direct split kernel reproduces all 160 exact Q modes and its
exact-zero retained complement within the frozen numerical gates. It is not an
interval enclosure, a truncation-tail estimate, a time integrator, a bridge to a
basin, an arbitrary-data theorem, or a regularity/Clay proof.
