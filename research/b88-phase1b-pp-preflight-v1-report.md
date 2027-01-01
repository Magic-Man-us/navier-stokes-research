# B88 Phase 1B P-P kernel preflight: fail-closed stop

## Terminal outcome

The first frozen dense gate failed, so the packet stopped. The 4096^2 P-P run and
the 2560^2 x 30 cross run were not started.

- terminal status: `KernelMismatch`
- failing grid: horizontal `3200 x 3200`, singleton `k_z=0` axis
- reason: `vorticity component 0 is not Hermitian`
- process exit: `3`
- `/usr/bin/time -v` elapsed: `0:01.06`
- user/system CPU: `0.96 s / 0.09 s`
- maximum RSS: `1004056 KiB`
- `/usr/bin/time -v` swaps: `0`
- process `VmSwap` before/final: `0 KiB / 0 KiB`

This is a prototype-wrapper failure, not a P-P kernel comparison failure. The run
stopped before the vorticity inverses completed, before the physical cross
product, before the nonlinear forward FFT, and before the projector-forgery and
462-mode numerical comparison gates.

## Exact checks reached before allocation

The exact sparse split and strict-mask checks completed:

- full launch support: `44`
- `P0` support (`k_z=0`): `40`
- exact `B(P0,P0)` support: `462`
- retained by the old 2304 mask: `382`
- omitted by the old 2304 mask: `80`
- retained by the 3200 strict mask: `462`
- strict rule: `3*abs(a)<3200`, `3*abs(b)<3200`, `m=0`
- exclusive integer cutoff used by the dense code: `1067`, hence retained
  integer indices satisfy `abs(a),abs(b)<=1066`

The inherited exact-integrity function also completed its input Hermitian,
mean-zero, physical-divergence, strict-mask, pair-sum alias, inclusive-boundary
forgery, and noncanonical-wrap forgery checks. The physical-projector forgery is
part of the later comparison and was not reached.

## Failure diagnosis

The promoted Phase 1A `signed_axis(size)` implementation is correct for its
frozen even sizes, but the derived wrapper reused it with `size=1`. Its rule is
equivalent to:

```python
axis = arange(size)
axis[axis >= size // 2] -= size
```

For `size=1`, `size // 2` is zero, so the only vertical index is mapped from
zero to `-1`. The derived 2D wrapper therefore formed vertical curl terms with
`k_z=-1` even though every exact mode has `k_z=0`. That artificial derivative
breaks the vorticity Hermitian gate. The wrapper had patched singleton modular
indexing and wrapping, but not `signed_axis(1)`.

No rerun or post-failure patch was made because the packet required stopping on
the first failed frozen gate. A new packet may correct the singleton-axis adapter
by returning the exact array `[0]` for `size=1`, then freeze a new script hash
before any rerun.

## Frozen artifacts and source locks

- failed script: `/tmp/b88_phase1b_pp_preflight.py`
- failed script SHA-256:
  `01fc1db40e89cfe33fc3b913c4cf6fb43965411a06534fae1fbeceae8705a74e`
- promoted Phase 1A source:
  `research/b88-transformed-fft-preflight.py.txt`
- promoted source SHA-256:
  `d1350bfc9034fe68b408bdbadc2bc3588a6f7050ad65c4106315f48305f64889`
- launch source SHA-256:
  `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d`
- exact convolution source SHA-256:
  `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346`

The failed script passed its AST parse, Ruff check, and Ruff format check before
the dense run.

## Frozen budget and command

- declared peak: `21621112832 B`
- 64 GiB cap: `68719476736 B`
- declared margin: `47098363904 B`
- host `MemAvailable` before allocation: `120567398400 B`
- FFT workers: at most `32`
- wall guard: `1800 s`
- `RLIMIT_AS`: `64 GiB`

Command, run from the theorem repository:

```bash
PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 \
PYTHONPATH=local-dependencies:tests:src \
/usr/bin/time -v .venv/bin/python \
  /tmp/b88_phase1b_pp_preflight.py 3200
```

## Truth boundary

This packet establishes only that the exact split/support prechecks passed and
that the first dense prototype failed closed because of a singleton-axis adapter
defect. It does not validate either P-P grid, does not validate the cross kernel,
does not produce a trajectory, and does not advance a regularity or Clay claim.
