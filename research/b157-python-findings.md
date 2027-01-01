# B157 Python findings: bounded B122 spacetime resource pilot

Date: 2026-08-30
Status: proven
Scope: executable preallocation and synthetic-dataflow findings only; the
physical B155/B156 pilot and every theorem consequence remain open

## Result

The bounded B157 packet is implementable without guessing the B122 nonlinear
kernel and without allocating either proposed physical grid. The exact source
and launch boundary, terminal covector, strict dealiased transform convention,
heat-factor recurrence, rotational kernel, ETDRK2 tangent path, deterministic
resource schema, and Linux process-tree gates are executable together.

The canonical mathematical digest is

```text
41ddd97d9f3cbc1b704e2f688ced1b92f947e7796a308eb7be819626f14df6f9
```

Runtime resource samples and elapsed nanoseconds are deliberately excluded
from that digest. The final state, direct convolution, and FFT oracle outputs
have separate stable binary digests.

## TDD evidence

The initial public skeleton was importable and raised `NotImplementedError`.
The first focused run was intentionally red:

```text
env PYTHONPATH=src:tests .venv/bin/pytest -q \
  tests/test_b157_b122_spacetime_resource_pilot.py

1 failed in 0.28s
```

After implementation, the first complete replay reached only the deliberately
unfrozen mathematical-digest validator. After adding the independent direct
convolution output to the ledger, the final pre-freeze replay reported

```text
41ddd97d9f3cbc1b704e2f688ced1b92f947e7796a308eb7be819626f14df6f9.
```

No `N=2304` or `N=3072` array was allocated during either run.

The hostile-repair RED was also observed before the repaired evidence existed:

```text
ImportError: cannot import name 'EXPECTED_KERNEL_MAXIMUM_ABSOLUTE_ERROR'
```

The repaired tests validate their unmodified JSON baselines before mutation
and assert the specific owning location and message.

## Exact replay

The executable independently recovers:

```text
g1=(-46,9,0),       g2=(9,46,0),       g1 dot g2=0,
|g1|^2=|g2|^2=2197,
|k(a,b,n)|^2=2197*(a^2+b^2)+n^2,
launch support=44, planar support=40, shear support=4,
max launch horizontal coordinate=754,
support Q(P0,P0)=462,
four DN(P0) grade-oracle counts=(40,40,40,40),
Q(S0,S0)=0 after Leray projection.
```

All sealed exact digests match B122. The target is

```text
k0=(-338,1690,0)=k(14,34,0),
|k0|^2=2970344,
g_k0=(-25i/52,-5i/52,0),
g_-k0=conj(g_k0).
```

This exact physical reconstruction is kept outside the synthetic grid state.

## Independent kernel oracle

The synthetic `N=6` mixed-grade oracle compares

```text
B(p,b1)+B(b1,p)
```

through two independent paths: NumPy pseudospectral multiplication and direct
coefficient convolution. Each produces six nonzero coefficients. The observed
errors are

```text
maximum absolute error = 7.940933880509066e-23,
relative L2 error      = 1.1271531020704296e-22,
acceptance tolerance   = 1e-12.
```

The complete output digests are

```text
FFT:    5b888f8149f7999e2618df35ffb33f08621f441d4b9a467c0f1f2734eeb35ad4
direct: 6631e78681a82d12c88af5d41e9a07c4dea17e88fa4a1521e52e6d913b28fbba.
```

This establishes the small diagnostic kernel's rotational sign, ordered mixed
terms, coordinate mapping, and Leray projection on the selected oracle. It
does not validate a physical SciPy/DUCC implementation.

## Canonical small-grid replay

For `N=6`, the strict mask retains `a,b in {-1,0,1}`. The 16-step pilot uses

```text
T=1/10000,        h=1/160000,
retained sites=9,
packed real dimension=162,
center nonlinear evaluations=32,
dense tangent-column evaluations=2592.
```

The final-state digest is

```text
aea56f93f2842163c3e2613e9e3e19527dbd8d574007aaabedccea255b634a92.
```

The representative replay observed

```text
terminal tangent pairing = -9.49665849310885e-06,
initial adjoint pairing  = -9.496658493108838e-06,
absolute defect          = 1.1858461261560205e-20.
```

Initial and final zero, strict-mask, Hermitian, and transverse gates pass. The
complete 16 ordered shear-grade pairs populate only output grades `-4,...,4`.

The dense transpose result is intentionally interpreted as an algebraic wiring
check. Since the reverse operator is literally the transpose of the dense
forward Jacobian built by basis application, agreement is expected. It does
not validate the missing physical matrix-free adjoint.

## Resource findings

Exact base-array arithmetic gives:

```text
N=2304, M=4: center+adjoint = 3,057,647,616 bytes,
N=3072, M=6: center+adjoint = 7,247,757,312 bytes.
```

These values omit FFT workspaces, stage buffers, checkpoint storage, allocator
overhead, and compiled-backend effects. They therefore cannot replace the
physical preallocation pilot. The B155 ranges remain unbenchmarked inputs, not
measurements.

The process-tree probe is operational. Only the before and after endpoints are
recorded; the code does not claim continuous sampling. The public builder
checks the first live snapshot before the small allocation and the second
afterward. Deterministic injected snapshots exercise the unit boundary, while
one isolated test exercises the live `/proc` probe. Runs must set one-thread
numerical backend limits for the deterministic thread gate, for example:

```text
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1.
```

These variables must be set before the Python interpreter starts. Without that
environment, the observed OpenBLAS worker count correctly
exceeded the 30-thread gate and the certificate rejected the run. With the
limits applied, the representative pre-freeze full builder completed in about
5.6 seconds with maximum RSS about 129 MiB. The promotion run must supply the
definitive current-byte timing.

The public small-grid schema now accepts only
`(grid_size,step_count)=(6,16)`. In particular,
`N=64` is rejected before allocation, so the diagnostic cannot accidentally
construct its 33,282-dimensional dense Jacobian. The B155 projected resource
ranges are ordered and frozen to their declared endpoints, both Phi values are
recomputed from their inputs, and both kernel error scalars are frozen as
independent evidence. The two canonical duality-pairing scalars are likewise
frozen at the owning small-grid ledger rather than relying only on the top
digest.

The builder now strictly revalidates existing config instances before source
replay, `/proc`, or array work. A hostile unchecked copy carrying `N=64` is
rejected at `grid_size`. An isolated fresh-interpreter census reconstructs all
25 loaded repository Python modules; the module locks the other 24 and the test
locks the B157 module itself. The launch-mutation test uses injected safe
snapshots, leaving exactly one explicit test that reads live `/proc`.

## Stop and next action

B157 is a green preallocation/dataflow packet, not authorization to launch the
physical pilot. The next action is an independent review of the source locks,
kernel oracle, process-tree policy, SciPy/DUCC physical implementation plan,
matrix-free adjoint formula, workspace census, and checkpoint schedule. Only a
separately authorized 16-step physical pilot may then allocate `N=2304`.

Nothing in B157 computes a physical target or supplies interval evidence. All
trajectory, residual-budget, endpoint, lifespan, uniqueness, continuation,
global-regularity, arbitrary-data, and Clay flags remain false.
