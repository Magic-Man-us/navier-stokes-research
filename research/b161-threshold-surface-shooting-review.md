# B161 threshold-surface shooting independent final review

Date: 2026-08-30

Status: `GO`

Scope: independent hostile review of the exact division-free threshold theorem,
the two exact B159 threshold seeds, and the bounded observational ETDRK2 shooting
matrix. Two independent final-byte reviews returned `GO` after the mathematical
and evidence-integrity defects described below were repaired. This review
promotes the exact algebra and local threshold geometry only. The floating rows
remain sampled observations with no theorem effect.

## Final reviewed bytes

| Artifact | SHA-256 |
| --- | --- |
| [`src/ns_persistence/experiments/threshold_surface_shooting.py`](../src/ns_persistence/experiments/threshold_surface_shooting.py) | `a9ab345328f0c2487d4aec7a0543511af385c174ad65505698ec55511cdf61e8` |
| [`tests/test_b161_threshold_surface_shooting.py`](../tests/test_b161_threshold_surface_shooting.py) | `c7a0df75cf6f3924100ae058199772570f740f1b8e39b8954e831191fce70dd3` |
| [`research/b161-python-design.md`](b161-python-design.md) | `abb3f75cb5d9567083d5106cf49dabb31a5a66bfb7ef9c3487802e75ccb3c571` |
| [`research/b161-python-findings.md`](b161-python-findings.md) | `1ed805ff1ccf6d099e03076d86368805670d05c86fa36738a3b32c34e3186f72` |

The final aggregate and subordinate digests are

```text
source-lock ledger: a7d2f8b5c63c4126a68bafcf9d38b6bc3a75bd8e408f9545653bff991c854bbc
B159 predecessor:   f63069a6fa107f4def410c1872afe5255251346fe49a5d53d7eb3197ab50a6f6
theorem:             f681269b51b8304cec6de0b61d95c09f28426e5b6cb973d5aa663d87b7d698e9
base profile:        75ca5b61f5863d4adb03865727f0c808a35c9dc15b9fc815bff84de378300322
mixture profile:     b4337b6829230fc5aaa12342f09e70465f408a583465ebc29477b3ea3d8ed2c8
mathematical:        4b2aa724823be32a5df58b34724fef6a3e71aacbf1bc0d363a2ed929a1c4f136
certificate:         d6ad0adb09982e0baf016d2be2c4632e13ac7bcdbe7b857912629eaf644e829e
```

The eight observational run digests, in profile, grid, then timestep order,
are

```text
daf3c7d3325668d15f96415ce6e64bf8c206dde2314921edfa191a8302bab8ea
68f88a2035e219ebdd239166cb2e826049fa2ec36212b78aa3e91d4d947fc593
b479623ff6fbed667fb9418faa9ffa3d59fae1aab3c1dbccae3e2a280a914ddc
ec44ed0bd9c613b3412e9ef77bb0802272a3a80fd71f167ec8ee97c16e641445
e3a0afd939e7fe52c5ec5d92050428540bb7960c7ab2bd41df3650508cced3f2
3c0442eadae0c40734e87d480428114bc6d44df77b2fa99aaa3bd44b9763e850
c1dcaed6539a20dc7c567b601239de44b3c5e39446c3fa0d036717aa425c6f01
070d1a276ede2f0b0cc7f1b7cd84a9cb3023c1908379fc34ff29551d67420171
```

## Review and repair history

The first hostile review generation was bound to

| Artifact | Initial SHA-256 |
| --- | --- |
| Module | `88c54090b72c2550c7420bf2f87ba2b17de940d9491742d12d23325e71ea7ba1` |
| Test | `5c4d34b96733452e70368e6498512985b4626c4e785aaa53d0fe842c99055241` |
| Design | `b8a48e737998f2d30bfa1538666aeceb6aabe551776e8880e298590feb6cf257` |
| Findings | `2ccd9a4c11b453fcf50b19267063d0f5af4c5133e52fea819c7011a958312349` |

Passing focused tests did not promote that generation. Independent review
found four mathematical statement defects and two integrity defects.

### Mathematical findings and repairs

1. The normalized curvature identity omitted `nu^2`. The old display
   `E''(c*)/c*^2=...` was valid only after silently setting `nu=1`. The final
   profile ledger and both research records state

   ```text
   E''(c*)/(nu^2*c*^2)=q4*(d/s)^2+q3*(d/s)+q2.
   ```

2. The viscosity-scaling sentence referred to an undefined lowercase `q`.
   B161 defines uppercase `Q=E E''-2R^2`. The final theorem states that `sigma`
   and `b` are invariant under `u_nu(t)=nu*u_1(nu*t)`, while `Q` and `M` scale
   as `nu^6`.

3. The spatial-dilation law did not state the domain of the dilation factor.
   The final theorem identifies same-torus dilation and requires `n` to be a
   positive integer before asserting

   ```text
   b_n(t)=n^-6*b(n^2*t).
   ```

4. The original prose conflated two different directions. The regular-value
   conclusion comes from the amplitude derivative

   ```text
   dR/dc|c*=nu*d*c*>0,
   ```

   while dynamical transversality of the full PDE vector field comes from

   ```text
   dR(u(t))/dt|t=0=E''(c*)>0.
   ```

   The final schema, builder, truth ledger, design, and findings give these
   conclusions separate fields and separate explanations. Neither conclusion
   assumes that the finite Fourier support is invariant under the PDE.

The independent final-byte mathematical reviewer recomputed the corrected
statements, matched all four final artifact hashes, and returned `GO` with all
four findings closed.

### Integrity findings and repairs

1. The public certificate builder used `lru_cache`. After one successful
   build, a later call could return the cached certificate without rechecking
   source locks. A targeted falsifier showed the cached call succeeding after
   source-lock state mutation even though a direct lock check rejected it. The
   final `build_b161_threshold_surface_shooting_certificate` has no public
   cache. It calls `_validate_source_locks` before predecessor construction on
   every invocation.

2. Observational digests used five-significant-digit buckets, but the models
   previously stored unquantized floats. A maximum-`b` value and an event
   endpoint could therefore be changed within one bucket while strict model
   validation, the run digest, and the top certificate digest all remained
   unchanged. The final `_build_run` canonicalizes every stored observational
   float before model construction. `ShootingRunLedger.reconstructs_run`
   independently requires every scalar and bracket endpoint to equal its
   canonical five-digit value before accepting the bucket digest.

The independent final-byte integrity reviewer reran both attacks against the
final bytes. A repeated build with mutated source-lock state failed immediately
with `source lock drifted`. A `maximum_sampled_b` mutation by a factor of
`1+1e-8` failed as a noncanonical observational float. An `M=0` bracket-endpoint
mutation by the same factor failed as a noncanonical endpoint. That reviewer
also returned `GO`.

## Exact theorem promoted by B161

For a smooth periodic Navier--Stokes solution, define

```text
sigma=log(E/E0),
R=E',
b=nu^3*R/[gamma*E0*E^2*(1+sigma)],
Q=E*E''-2*R^2,
M=(1+sigma)*Q-R^2.
```

Direct differentiation, using `sigma_dot=R/E`, gives the division-free
identity

```text
b_dot=nu^3*M/[gamma*E0*E^3*(1+sigma)^2].
```

It is valid on `E>0`, `E0>0`, and `1+sigma!=0`, including at `R=0`. At the
initial threshold `R=0,E=E0`, it reduces to

```text
b=0,
b_dot=nu^3*E''/(gamma*E0^3).
```

A zero of `M` is only a stationary point of `b`. It is not automatically a
maximum or minimum.

On either exact B159 ray,

```text
R(c)=rho*s*c^3-nu*d*c^2,
c*=nu*d/(rho*s),
dR/dc|c*=nu*d*c*>0.
```

The exact profile rows are

```text
base:
(e,s,d;q4,q3,q2)=(72,8,152;1600,-80,336),
rho*c*/nu=19,
E''(c*)/(nu^2*c*^2)=576416;

translated/dilated mixture:
(e,s,d;q4,q3,q2)
 =(72,728/125,11096/25;5349056/3125,-4528/25,17808/5),
rho*c*/nu=6935/91,
E''(c*)/(nu^2*c*^2)=10279747048864/1035125.
```

Thus each seed is a regular point of the threshold functional in the finite
Fourier space and in `H^m`, `m>=4`. Positive exact curvature separately proves
that the full Navier--Stokes vector field crosses the threshold outward at the
seed. The exact theorem does not restrict the subsequent solution to the seed
support.

## Bounded numerical evidence

The observational scout converts the exact threshold fields to the repository
Fourier normalization and uses Cox--Matthews ETDRK2 with the 25-term
small-argument recurrences. Every nonlinear input, stage, and accepted state is
projected through the strict componentwise mask

```text
3*abs(k_i)<N,  i=1,2,3.
```

The fixed matrix contains both profiles at

```text
N in {14,26},
dt in {1e-4,5e-5},
T=0.01.
```

The exact initial production is used as `R(0)=0` in the first diagnostic
sample. The independently recomputed floating residual is not serialized as
exact. It must satisfy the named absolute and relative buckets before the run
is accepted.

All eight rows remained finite at sampled times. The four base rows had maximum
sampled `b` between `2.4109e-11` and `2.4355e-11`, with one sampled `M=0`
bracket between approximately `t=.0082` and `.0087`. The four mixture rows had
maximum sampled `b` between `3.7940e-13` and `4.2200e-13`, with one sampled
`M=0` bracket between approximately `t=.0016` and `.0019`. Every row records the
exact initial `R=0` point and no sampled `b=1` bracket.

These are discrete brackets between accepted samples. They do not prove a
continuous sign, an actual extremum, or the absence of an event between
samples. The grid and timestep changes are visible observational comparisons,
not error bounds.

## Provenance, canonicalization, and mutation gates

The executable owns 30 source locks. A fresh-process test enumerates 17 local
Python source paths in the complete import closure. The test owns the final
module and both research records without a recursive self-hash.

All stored observational scalars are canonical at five significant digits:
the timestep and final time, initial curvature values, maximum time, all
extrema, final values, and every endpoint in every `M=0`, `R=0`, and `b=1`
bracket. Since validation accepts only the canonical representative of each
bucket, the observational digest binds the actual stored values. The top
certificate digest then binds the mathematical digest and the ordered eight
run digests.

The mutation suite additionally rejects

- a coordinated theorem mutation with a refreshed theorem digest;
- a coordinated exact-profile mutation;
- promotion of a false truth flag through strict JSON validation;
- a coordinated observational mutation admitted at the run owner but not by
  the independent top certificate digest;
- source-byte or fresh-import-closure drift.

A fresh-process test reconstructed identical certificate and run digests under
the current default environment and a one-thread BLAS environment.

## Final verification gates

The final bytes passed four separately scoped gates.

| Gate | Focused pytest | Static and formatting gates | Additional evidence |
| --- | --- | --- | --- |
| Writer | `15 passed in 49.20s` | Green | maximum RSS `93,136 KB` |
| Root independent | `15 passed in 50.08s`, `50.21s` wall | Ruff check, Ruff format check, and strict Mypy green | maximum RSS `92,568 KiB`, `884%` CPU, no swap |
| Independent mathematical reviewer | `15 passed in 61.54s` | Ruff and strict Mypy passed | four mathematical findings closed, hashes matched, no edits |
| Independent integrity reviewer | `15 passed in 53.13s` | Ruff and Mypy passed | all three targeted falsifiers rejected, hashes matched, no tracked edits |

The two final-byte reviewers independently returned `GO`. The root and writer
gates were separate executions, not reused reviewer output.

No different-machine or genuinely different numerical backend reconstruction
was run. The reproducibility evidence is limited to fresh processes and thread
settings on the current machine and installed backend. The full repository test
suite was not run for this packet.

## Exact nonclaims

The exact B161 result proves a division-free derivative identity, two exact
regular threshold points, local regular threshold hypersurfaces near those
points, and outward full-PDE dynamical transversality at time zero. It does not
prove support-restricted Galerkin invariance.

The numerical rows have no theorem effect. In particular, B161 proves no
threshold-surface exit beyond the exact local derivative, reachable logarithmic
contact, action bound, trajectory tube, endpoint bound, lifespan, uniqueness,
continuation, global regularity, arbitrary-data regularity, or Clay-problem
solution. It does not prove continuous signs or extrema between sampled times.

Subject to exactly these boundaries, the final promotion verdict is `GO`.
