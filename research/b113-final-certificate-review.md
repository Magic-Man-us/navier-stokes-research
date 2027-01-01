# B113 permanent packet: independent hostile review

Date: 2026-08-29

## Verdict

**GO.  No actionable findings.**

The exact proof and executable are mutually consistent, the robust rational
gate closes, repository sources are locked before their first import, and the
success/failure certificate boundary fails closed.  The packet supports only
the frozen finite-center, instantaneous linear numerical-range claim stated in
the proof.

Reviewed bytes were stable before and after verification:

```text
b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde
proofs/b113-exact-tail-wavepacket-growth.md

bca9c15de65d749ebcdc2dadea62fef77569c36a6c49d972688b291b3dd3d446
tests/test_b113_exact_tail_wavepacket_growth.py
```

## Mathematical audit

The proof and executable use the same exact data:

```text
t*=1/168575810,
M=100000,
K_h=77910,
R=768,
L=1,
V=(58240399,664117652),
x*=(3838/4096,1104/4096,14/64) in units of 2*pi.
```

For `p=(B(alpha,beta),m)` with `B=[[-46,9],[9,46]]`, the polarization

```text
d_p=(V1,V2,-(p_h dot V)/m)
```

is exactly divergence-free.  Hermitian reflection produces a real field.
The `7087107`-mode positive cluster and its reflection have no zero mode, all
vertical grades satisfy `|m|>100000`, and

```text
max |p_h|^2=2197*2*768^2=2591686656<77910^2=6069968100.
```

The B96 center has vertical grades `{-2,-1,0,1,2}`, so the positive and
negative clusters cannot couple.  The exact `S2`/`S4` energy and dissipation
moments include every even box term; the omitted mixed moments are odd and
vanish.  The negative cluster doubles energy, dissipation, and stretching by
the same factor.

For each center mode, `wavepacket_weight` implements exactly

```text
C_k=sum_(p,p+k retained) d_(p+k)(k dot d_p).
```

Its vertical component has the correct `-first+second` signs and strictly
positive retained vertical denominators.  The phase sum is

```text
Im[C_k dot a_k exp(i k dot x*)]
 =-Re sum_p conj(q_(p+k)) dot [i(k dot q_p)a_k].
```

Thus the executable computes the stretching term with the same dissipative
convective sign as the proof.  The companion transport term is skew because
the center and wavepacket are periodic and divergence-free; Leray disappears
in the divergence-free pairing.

The interval engine is self-contained.  Exact rational operations, the Machin
arctangent enclosure, monotone first-octant sine/cosine bounds, all eight
octant transformations, range-reduced alternating exponential bounds, and
the equal/non-equal Duhamel branches are outward.  No binary64 value enters
the gate.

The success condition at executable lines 620--626 is the exact comparison

```text
lower(F_+)-D_+ > 3000000000 E_+.
```

The frozen exact reconstruction returns generator lower floor `3629766261`
and excess lower floor `629766261`.  These match proof equations (9)--(10).

## Provenance and schema audit

`build_certificate` calls `verify_source_locks` before adding the test root to
`sys.path` or importing the B96/exact center builders.  All 15 proof and direct
repository dependencies hash correctly.  The resulting source-lock digest is

```text
412850c05cd875db536c70988cf397e3ee3780182f8c3a4ca6c1cbb7f32871b6.
```

The builder then independently reconstructs the locked launch/rate-group
digests, 658-mode center support, and exact vertical grades.

The Pydantic-v2 outcome is a strict, frozen, extra-forbidden discriminated
union.  Success fields are literals or are reconstructed by its model
validator.  The failure variant cannot validate as success.  Mutations of the
status, support, cutoffs, counts, exact digests, strict gate, and nonclaims are
rejected.  The exact success path also freezes all lower/upper rational
digests, so a computational sign or moment mutation changes a locked value.

The deterministic `mathematical_digest` excludes wall time, maximum RSS, and
swap measurements.  Resource evidence lives in its own strict ledger.  The
CLI installs a 24-GiB address-space limit and 1800-second alarm, checks process
swap before and after, and serializes any caught failure as the failure variant.
The pytest boundary adds an independent subprocess timeout and validates the
raw JSON with the discriminated `TypeAdapter`.

## Verification

Commands and results:

```text
sha256sum proofs/b113-exact-tail-wavepacket-growth.md \
  tests/test_b113_exact_tail_wavepacket_growth.py
  -> declared hashes before and after

source-lock reconstruction
  -> 15 locks, digest 412850c0...71b6

.venv/bin/ruff check tests/test_b113_exact_tail_wavepacket_growth.py
  -> all checks passed

.venv/bin/ruff format --check tests/test_b113_exact_tail_wavepacket_growth.py
  -> already formatted

env MYPYPATH=src .venv/bin/mypy --strict \
  tests/test_b113_exact_tail_wavepacket_growth.py
  -> success, no issues

/usr/bin/time -v .venv/bin/pytest -q \
  tests/test_b113_exact_tail_wavepacket_growth.py
  -> 33 passed in 87.27 s
  -> wall 1:27.39, user 89.13 s, system 0.10 s
  -> maximum RSS 241376 KiB, swaps 0, exit 0

git diff --check -- proofs/b113-exact-tail-wavepacket-growth.md \
  tests/test_b113_exact_tail_wavepacket_growth.py
  -> clean
```

The first targeted mypy invocation without the repository's `MYPYPATH=src`
reported an import-stub environment error in a transitive predecessor.  The
canonical repository-path invocation above passed; this was not a B113 typing
defect.

## Truth boundary

The certificate proves one instantaneous positive numerical-range direction
for the frozen linearization about the finite B96 first-Picard center.  It
does not prove an eigenvalue, semigroup growth over an interval, reachability
of the direction, nonlinear perturbation growth, a trajectory enclosure,
B95 entry, continuation, blowup, arbitrary-data or global regularity, or a
Clay result.
