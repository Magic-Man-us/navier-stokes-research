# B157 B122 spacetime resource pilot hostile review

Date: 2026-08-30

Status: `GO`

Scope: independent mathematical, source-provenance, executable-boundary,
mutation, and resource audit of the bounded B157 packet. This review includes
no physical `N=2304` or `N=3072` allocation, physical center or adjoint run,
trajectory enclosure, endpoint theorem, lifespan result, uniqueness result,
continuation result, regularity result, or Clay claim.

## Final reviewed bytes

| Artifact | SHA-256 |
| --- | --- |
| [`src/ns_persistence/experiments/b122_spacetime_resource_pilot.py`](../src/ns_persistence/experiments/b122_spacetime_resource_pilot.py) | `d3af98e8da019205dde7e31c5880c1cefec4889a2f957dc4c2b892dc15c23a80` |
| [`tests/test_b157_b122_spacetime_resource_pilot.py`](../tests/test_b157_b122_spacetime_resource_pilot.py) | `9913c620063f500d1e370ec1a08c2a7bb5f4c8ee4ffb21ff234135715df9ea7f` |
| [`research/b157-python-design.md`](b157-python-design.md) | `a178db22a1b64138b519376d9cd693f4c411aa81640fbfa13aa22d24b3be2d7e` |
| [`research/b157-python-findings.md`](b157-python-findings.md) | `e90e41c92ddb5c9a87746ad0b7506e8b2497d86d34a5116b3ea034515b1f0c3c` |

The final executable reconstructs

```text
mathematical digest:
41ddd97d9f3cbc1b704e2f688ced1b92f947e7796a308eb7be819626f14df6f9

34-row upstream source-lock digest:
78e6e496b379a5afd09528c0a68f24e1832dcef3435a59518e6df630f64b9033
```

The stable final-state and kernel digests are

```text
canonical N=6 final state:
aea56f93f2842163c3e2613e9e3e19527dbd8d574007aaabedccea255b634a92

FFT kernel oracle:
5b888f8149f7999e2618df35ffb33f08621f441d4b9a467c0f1f2734eeb35ad4

direct kernel oracle:
6631e78681a82d12c88af5d41e9a07c4dea17e88fa4a1521e52e6d913b28fbba
```

## Hostile-review generations

The final GO was not inferred from the first passing implementation. Two
successive byte generations remained `NO-GO` under independent hostile review.

| Generation | Module | Test | Design | Findings | Verdict |
| --- | --- | --- | --- | --- | --- |
| Initial | `b298fb9d58dafc1eeab6834b224b47377597b700e84b26a5d06d1610c546017c` | `d71c2165428aca9ce0734ab87acd10cd4036a9f9b1036d243f5dceacf1a04176` | `bf9de278cb5bed81ace3207fbc8a650a6cb462d82fac2245da25ec410cb69554` | `8c79a3a4c493699978e1e7904937c6e2f43732afc94291a3de5871adb0dbb7fb` | `NO-GO` |
| First repair | `9448a230f3f0f29aa89a573e81b934f889ee44921b4c6762aa94ddf8b9eac374` | `8626fa4731554395e2ed9e8f78ea77c15fee4146ada3dfd55f42758daf682a33` | `cce70255af93446882f514e117b012938c952a3137aa423f63e7ef10afbe6249` | `f239e950229955b46145ff032d13d4fc814a9d9fbc0175dff29a46d2da971089` | `NO-GO` |
| Final code, before document-lock refresh | `d3af98e8da019205dde7e31c5880c1cefec4889a2f957dc4c2b892dc15c23a80` | `10518ac05c80032ddf1473fb9ea61c84e646b935b9a43f4452dcc0ea3ab3d27b` | `ad48c211271deac8f84fc3b6c4ddf4ad69a13c8af61d75549fffc1a0b943f22e` | `5c886d4245e9126414f737bcfdb2af18926fffffd90637abca79f643be969e7e` | Code clean; byte refresh required |
| Final hash-bound packet | `d3af98e8da019205dde7e31c5880c1cefec4889a2f957dc4c2b892dc15c23a80` | `9913c620063f500d1e370ec1a08c2a7bb5f4c8ee4ffb21ff234135715df9ea7f` | `a178db22a1b64138b519376d9cd693f4c411aa81640fbfa13aa22d24b3be2d7e` | `e90e41c92ddb5c9a87746ad0b7506e8b2497d86d34a5116b3ea034515b1f0c3c` | `GO` |

### Initial `NO-GO`

The first generation had three concrete defects.

1. The public schema admitted even grids through `N=64`. For `N=64`, the
   retained axis has 43 coordinates, so the packed real state dimension is

   ```text
   3 blocks * 3 components * 43^2 sites * 2 real coordinates = 33282.
   ```

   One dense real Jacobian therefore required

   ```text
   33282^2 * 8 = 8861532192 bytes = 8.253 GiB,
   ```

   before any rejecting resource gate. The same generation sampled `/proc`
   only before and after the run while calling the larger endpoint value a
   peak. It could miss transient arrays and worker threads.
2. Several hostile mutation tests used `model_dump()` followed by strict
   Python validation. An unmodified payload already failed because exact
   rationals had serialized to strings. The intended digest, pairing, and
   pilot mutations were therefore not being tested.
3. `PhiEvaluation` checked the branch and term count but did not reconstruct
   `phi1` or `phi2`; arbitrary positive outputs could be revalidated.

The first repair restricted the declared schema, renamed the resource value to
the larger of two endpoint observations, added valid JSON mutation baselines,
and froze the Phi outputs, kernel errors, resource ranges, final state, and
canonical duality pairings.

### First-repair `NO-GO`

The first repair still had two executable-boundary defects.

1. `SmallGridPilotConfig` used literal canonical fields, but the public builder
   did not revalidate an existing instance. An unchecked

   ```python
   canonical.model_copy(update={"grid_size": 64})
   ```

   reached `_run_small_grid` with `grid_size=64`, recreating the 8.253-GiB
   Jacobian path. This was reproduced with the runner mocked, so the hostile
   check itself allocated no large array.
2. The claimed complete local Python import closure omitted package
   initializers and the modules eagerly loaded through them. A fresh
   interpreter loaded 25 repository Python modules, while the lock union
   covered only 11.

The final module now calls

```text
SmallGridPilotConfig.model_validate(config, strict=True)
```

before source replay, `/proc`, or array work. A forged `N=64` copy fails at
`grid_size`; neither the resource probe nor `_run_small_grid` is reached. The
final source manifest also freezes the exact fresh-interpreter census of 25
repository modules. The module locks the other 24 source files, and the test
locks the B157 module without recursive self-locking.

## Final exact and mathematical verification

The final bytes independently reconstruct the transformed lattice

```text
g1=(-46,9,0),                   |g1|^2=2197,
g2=(9,46,0),                   |g2|^2=2197,
g1 dot g2=0,
k(a,b,n)=(-46a+9b,9a+46b,n),
|k(a,b,n)|^2=2197(a^2+b^2)+n^2.
```

The inverse lattice calculation sends

```text
(14,34,0) -> k0=(-338,1690,0),
|k0|^2=2970344.
```

Leray projection of `e_x` at `k0`, followed by the real-Hermitian half,
gives

```text
g_k0=(-25i/52,-5i/52,0),
g_-k0=conj(g_k0),
[g,u(T4)]_R=-Im u_(k0,x)(T4).
```

There is no missing sign, factor of two, Fourier-volume factor, or Hermitian
partner. The exact B56 replay also recovers

```text
launch support=44,
planar support=40,
shear support=4,
support Q(P0,P0)=462,
four linearized grade counts=(40,40,40,40),
Q(S0,S0)=0 after Leray projection,
maximum launch lattice coordinate=754.
```

The floating diagnostic uses

```text
B(left,right)=P_L[left cross curl(right)].
```

With coefficient-to-physical `ifftn(norm="forward")`, physical-to-coefficient
`fftn(norm="forward")`, and curl multiplier `i*k`, the FFT path has the exact
repository convolution sign and normalization. The direct oracle performs
literal signed-coordinate addition, curl, and output Leray projection without
calling an FFT. On `N=6`, the retained coordinates are `{-1,0,1}`; pair sums
lie in `[-2,2]` and cannot wrap modulo six into the retained set. The two
ordered mixed terms agree to the frozen errors

```text
maximum absolute error=7.940933880509066e-23,
relative L2 error=1.1271531020704296e-22,
tolerance=1e-12.
```

The center evolution uses the B122 equations

```text
N_p=B(p,p),
N_b1=B(p,b1)+B(b1,p),
N_b2=B(p,b2)+B(b2,p).
```

The ETDRK2 stage, accepted update, and differentiated tangent update have the
correct heat factors and chain rule. The 25-term small-argument recurrences for
`Phi1` and `Phi2`, including equality at `lambda*h=1/8` and `lambda=0`, are
correct. Positive shear grades are paired with the right negative-grade
Hermitian reflection, and all 16 ordered defect-grade pairs lie in grades
`-4,...,4`.

The final synthetic replay gives

```text
N=6,
steps=16,
horizon=1/10000,
step size=1/160000,
retained sites=9,
packed real dimension=162,
center nonlinear evaluations=32,
dense tangent-column evaluations=2592,
terminal tangent pairing=-9.49665849310885e-06,
initial adjoint pairing=-9.496658493108838e-06,
absolute duality defect=1.1858461261560205e-20.
```

The reverse pass uses the literal transpose of a basis-built dense real
Jacobian. The pairing agreement is therefore a useful packing, stage-order,
and reverse-traversal check, but it is deliberately treated as tautological
algebraic wiring evidence rather than validation of the absent physical
matrix-free adjoint.

## Final source, mutation, and code verification

The module rehashes 34 upstream artifacts. They include the B155/B156
contracts, B122/B123/B56 proof and test inputs, and all 24 repository source
dependencies in the isolated import manifest. The test owns 37 lock rows:
those 34 rows plus the B157 module, design, and findings. Every row matched the
final bytes.

An isolated subprocess imports B157 in a fresh interpreter, enumerates every
loaded `.py` file under `src/ns_persistence`, and requires exact equality with
the 25-path manifest. It separately requires all 24 paths other than B157
itself to appear in the frozen source-lock set.

The strict Pydantic boundaries were challenged with valid unmodified JSON
baselines before mutation. The final tests reject coordinated changes to

- the mathematical digest;
- source and exact ledgers;
- both kernel error scalars;
- raw resource arithmetic and the B155 projected ranges;
- both Phi outputs;
- final-state digest and duality pairings;
- allocation authorization and theorem truth flags.

The forged-config test installs forbidden resource and runner callbacks and
confirms that neither is called. The launch-mutation test injects a safe
resource snapshot, so it does not make an unintended live `/proc` observation,
and confirms that a changed B56 coefficient fails at the launch digest before
the small-grid runner.

Static verification on the final module and test also passed Ruff and strict
mypy.

## Final resource verification

The exact base-array arithmetic is

| Grid and grade radius | Plane bytes | Center bytes | Adjoint bytes | Center plus adjoint |
| --- | ---: | ---: | ---: | ---: |
| `N=2304, M=4` | 84,934,656 | 764,411,904 | 2,293,235,712 | 3,057,647,616 |
| `N=3072, M=6` | 150,994,944 | 1,358,954,496 | 5,888,802,816 | 7,247,757,312 |

These are raw plane counts, not complete FFT workspace, stage, checkpoint,
allocator, or backend bounds. The B155 `30--50 GiB, 6--14 h` and
`50--75 GiB, 18--36 h` values remain explicitly labeled unbenchmarked contract
ranges. Sixteen pilot steps give the exact ceiling multiplier `125` to a
2,000-step target.

The live Linux probe checks process-tree PSS, the largest one-process RSS at
each observation, process-tree swap, live threads, and host `MemAvailable`
before and after the canonical small run. The ledger stores only the larger of
the two endpoint PSS observations and makes no continuous-peak claim. Passing
this small endpoint gate does not authorize either physical grid.

## Executed verification

The final hash-bound focused command was

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
PYTHONPATH=src:tests \
.venv/bin/pytest -q tests/test_b157_b122_spacetime_resource_pilot.py
```

Result:

```text
............                                                             [100%]
12 passed in 5.60s
```

No physical grid, large Jacobian, SciPy/DUCC physical backend, or physical
matrix-free adjoint was allocated or run during this review.

## Verdict and truth boundary

`GO`: no actionable mathematical, source-lock, code-boundary, mutation,
resource, or truth-label defect remains in the final reviewed bytes.

This GO means only that the exact B122 input mechanics, bounded `N=6`
diagnostic dataflow, source provenance, strict mutation gates, raw resource
arithmetic, and endpoint resource checks are executable and internally
consistent. It does not validate the physical SciPy/DUCC backend, implement or
validate the physical matrix-free adjoint, compute the physical B122 center or
target, enclose a center or adjoint trajectory, prove a residual budget or
endpoint bound, prove existence or uniqueness through `T4`, prove
continuation, prove global or arbitrary-data regularity, or solve the Clay
Navier--Stokes problem.
