# Independent hostile review: B123 triangular preflight contract

Date: 2026-08-29

## Verdict: REVISE -- do not implement or launch this schema

The contract contains a mathematically correct FFT convention, strict
dealiasing rule, ETDRK2 formula, Richardson divisor, tick schedule, and
coarse/fine lattice census.  It is nevertheless not launchable as written.
Its required checkpoint payload provably exceeds its hard disk cap, its
temporal acceptance rule permits two non-equivalent normalizations, its
payload/Merkle lifecycle is not canonical, its B122 provenance is stale, and
the requested CPython/SciPy environment is not present in the locked project.

More importantly, the exact vertical-band center proposed after this contract
uses the same three stored grade blocks while absorbing every output in
`|n|<=2`.  For the intended center-quality/source-entry experiment, that
makes the triangular run scientifically superseded even after mechanical
repairs.  The triangular evolution can remain a separately labelled control
experiment for interpreting linearized shear transport, but it should not
consume the main 10--24 hour launch budget.

Reviewed bytes:

```text
d159fc0695ffb4f8709991cc20ca6ef2c8ff940ab7616c7dc941c8d93debb73b
  /tmp/b123_triangular_preflight_contract.md
37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82
  proofs/b122-2d3c-linearized-shear-recenter.md
ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55
  tests/test_b122_2d3c_linearized_shear_recenter.py
186d8b751f038cc162c39b5dce1c1274812a3f8b8cc0885a35dd21ebb592bcd2
  /tmp/b122_hostile_review.md
b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d
  research/b122-2d3c-linearized-shear-recenter-route.md
cd5a77a5d7a909e5af1510981a9d49ce95adcbd4a8e4415a877a7ab58f093579
  /tmp/b122_route_hostile_review.md
```

The first digest matches the externally supplied contract digest.  All six
bytes were unchanged at the end of this review.

## 1. The exact band center supersedes the triangular center

Let `E2` denote the orthogonal projection onto vertical grades `-2,...,2` and
evolve

```text
c_t=Delta c+E2 Q(c,c),        c(0)=U0.
```

If `c=E2 c`, then `Q(c,c)` has vertical grades only in `-4,...,4`.  Therefore

```text
c_t-Delta c-Q(c,c)=-(I-E2)Q(c,c),
```

and the correction source is `+(I-E2)Q(c,c)`, supported only in
`{-4,-3,3,4}`.  Hermitian reflection means the numerical state still stores
only grades `0,+1,+2`, exactly the same nine complex component arrays as the
triangular contract.

At launch,

```text
Q(U0,U0)=Q(P0,P0)+2Q(P0,S0)+Q(S0,S0).
```

The first term has grade zero, the second has grades `+/-1,+/-2`, and B122
proves the last term is Leray-projected zero.  Hence the band-complement
source is exactly zero at launch.  An independent exact-rational replay gave

```text
|supp Q(U0,U0)|=622,
grade counts -2:40, -1:40, 0:462, 1:40, 2:40,
|supp (I-E2)Q(U0,U0)|=0,
high-source digest=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.
```

The new evolution is not a cosmetic change to B123.  Grade zero receives
opposite-grade interactions, grades one and two receive low-band nonlinear
interactions, the diagnosed source becomes only the grade-three/four
complement, and the old `DN(p)b` signed-transfer decomposition is no longer
the state equation.  Its exact oracles, nonlinear transform census, temporal
diagnostics, source rows, and scientific labels must all change.  A B123-v2
contract should be designed before any expensive run.  It must separately
own the analytic well-posedness premise for the band system; this review does
not infer a continuum trajectory theorem from the finite floating scheme.

## 2. The 24 GiB disk gate makes completion impossible

The strict masks retain

```text
coarse axis count  2133,  coarse sites 4,549,689,
fine axis count    2731,  fine sites   7,458,361.
```

Section 11 requires every checkpoint state coefficient stream for both grids.
For 15 checkpoints, nine complex components, and only the retained sites,
this is

```text
15*9*(4,549,689+7,458,361)=1,621,086,750 complex coefficients.
```

Raw complex128 values alone occupy `24.156074971 GiB`, already above the
`24 GiB` hard cap.  The contract additionally requires each real and imaginary
float to be serialized as sixteen hexadecimal characters.  Those two fields
alone occupy at least

```text
1,621,086,750*32=51,874,776,000 bytes=48.312149942 GiB,
```

before record framing, indices, chunk metadata, attempts, diagnostics, or the
resource stream.  Section 14's `<16 GiB` estimate counts approximately
`9.152 GiB` of raw coarse states but omits approximately `15.004 GiB` of raw
fine states and the mandatory hex expansion.

This is not merely an estimate: under the required uncompressed encoding and
the rule that missing chunks cause `PayloadIntegrityFailure`,
`CandidateLedgerComplete` cannot be emitted without first triggering
`ResourceGateFailure`.  Repair by choosing and freezing one exact fixed-width
binary or deterministic compressed record format, then recomputing a
worst-case disk bound.  Uncompressed hex needs a cap comfortably above
`48.313 GiB` plus framing; uncompressed binary needs a cap above
`24.157 GiB` plus all other payloads.  A measured cap such as 64 GiB is not
certified by this review; it must be justified against the final byte grammar.

## 3. B122 provenance is stale and not an approval chain

The contract locks the repaired route note but only the old hostile review
that reviewed pre-repair route SHA `a0317183...` and returned `REVISE`.  The
permanent B122 theorem/test and their final independent `GO` review now exist,
but none is a frozen B123 input.  The contract consequently allows a launch
whose declared scientific provenance explicitly contains no approval of the
repaired construction.

Replace the route-only authority with, or augment it by, these exact inputs:

```text
37e42f9c...  proofs/b122-2d3c-linearized-shear-recenter.md
ba34ddb0...  tests/test_b122_2d3c_linearized_shear_recenter.py
186d8b75...  final B122 hostile review
```

The final review currently lives in `/tmp`; a long-lived run contract must
either archive those exact bytes at a stable path or declare and validate an
external immutable artifact.  An absolute `/tmp` dependency is not durable
across reboot or cleanup.

## 4. The claimed temporal-normalization cancellation is false

Section 7 says temporal acceptance may use either the positive stored block
or the complete Hermitian pair because a common factor cancels.  The
`max(1,...)` absolute floors prevent that cancellation.  For the grade-two
launch coefficient `2/9`, the initial scales are

```text
                 stored positive       complete +/- pair
L2               2/9                   sqrt(2)*2/9
H1               4/9                   sqrt(2)*4/9
A1               2/3                   4/3
```

The stored `L2/H1/A1` floors are all one, while the complete-pair `A1` floor
is `4/3`; numerator and relative terms also acquire their Hilbert or Wiener
pair factors.  Two implementations permitted by the prose can therefore
accept different steps and produce different state bytes.

Freeze one convention.  The narrow repair is to define all nine temporal
error ratios on the stored blocks only and reserve pair-normalized quantities
for reporting.  The same convention must be explicit for spatial `delta` and
`eta`; there the prose should require the reported full-pair norms rather than
leaving `Z(b_n)` implicit.

## 5. The canonical payload is not canonical yet

Several byte-level choices remain free:

- chunks are only bounded by `at most 64 MiB`, so different valid boundaries
  give different roots;
- the exact leaf and parent domain-tag bytes are absent;
- coefficient records have an order but no byte grammar, framing, or exact
  section/subsection order;
- empty-section roots and the relationship between chunk roots, section
  roots, and the final tree are not defined;
- canonical JSON does not define whether coefficient streams themselves are
  JSON, line records, or fixed-width records;
- the zero checkpoint is written as `0`, while the fraction rule implies
  `"0/1"`.

Freeze exact tag bytes, a versioned record grammar, length framing, exact
`64 MiB` chunks except the final chunk of each named stream, empty-root
behavior, odd-node duplication at every named tree level, section order, and
the zero-rational encoding.

The sampler/manifest ordering is also circular.  The resource stream is a
Merkle leaf, but the sampler must remain alive until after both that leaf and
the terminal manifest are fsynced.  If it appends another required sample
after the resource leaf is frozen, the manifest root is stale; if it stops
recording, the meaning of “remain alive” and the one-second interval gate is
undefined.  Use an explicit terminal resource sample, then stop and join the
sampler, fsync the closed resource stream, build the Merkle root, and finally
fsync the terminal manifest.  Alternatively define a separate, unrooted
two-phase envelope, but do not call it part of the complete rooted stream.

Early failures have a related ambiguity.  A source or environment mismatch
occurs before later required leaves exist, while missing leaves nominally
cause the higher-priority `PayloadIntegrityFailure`.  Define a minimum
terminal payload and canonical empty/absent-section representation for every
failure phase so the priority list can be executed without two contradictory
statuses.

## 6. The requested runtime is not provisioned in the actual project

The active project environment is CPython `3.14.3` with NumPy `2.4.3` and
Pydantic `2.12.5`; SciPy is absent.  `pyproject.toml` and `uv.lock` do not
declare SciPy.  `/usr/bin/python3.12` is CPython `3.12.3` but also has no
SciPy.  The only locally observed cached SciPy 1.18.0 archive is tagged
`cp314-cp314-manylinux`, not CPython 3.12.  Thus the requested
CPython-3.12/SciPy-1.18 execution cannot currently be launched from the
repository's locked dependency graph.

This is repairable before launch, as the contract anticipates future
environment hashes, but it is a present launch blocker.  Add a reproducible
runner environment/lock containing the exact interpreter, NumPy, SciPy,
Pydantic, DUCC/pocketfft extension, and executable/extension hashes.  Either
provision an exact CPython 3.12 SciPy wheel or version the schema for the
already cached CPython 3.14 build.  Do not silently select whichever
interpreter `uv run` happens to resolve.

The host itself matches the broad capacity premise: 32 logical CPUs on a
Ryzen 9 9950X, about 123 GiB usable RAM with about 110 GiB available during
review, and about 1.6 TiB free disk.  Host swap was in use, but the contract's
gate is correctly process-tree swap, not host-wide swap.

## 7. The evolving source builder lacks a nonzero exact oracle

The launch oracle `Q(S0,S0)=0` is a cancellation case.  It cannot detect a
wrong cross-grade factor, duplicated ordered pair, or wrong evolving
grade-pair aggregation.  `Q(P0,P0)` owns a same-grade kernel and the `DN`
oracles own the linearization factor, but neither certifies the all-16
ordered-pair builder used for a later nonzero `Q(b,b)`.  Merely recording that
all ordered pairs were visited does not certify their weights.

Add a small mixed-grade exact rational field whose projected quadratic output
is nonzero.  Compare every output and its exact-zero complement, and require
rejecting mutations for a missing pair, duplicate pair, cross-pair factor,
grade-sign reconstruction, and source Leray projection.  The band-center
revision needs the analogous oracle for both the retained `E2` part and the
grade-three/four complement.

## 8. FFT mathematics is sound, but array ownership is incomplete

With SciPy's `norm="forward"`, inverse FFT reconstructs the direct Fourier
sum and forward FFT returns product coefficients with the required `1/N^2`
normalization.  No extra torus or `N^2` factor is needed.  The strict mask
`3|a|<N`, `3|b|<N` correctly prevents quadratic wraparound into retained
modes.

The contract does not, however, specify the logical-to-array map, physical
sample ordering, or canonical lattice traversal.  Freeze, for example,
`i=a mod N`, `j=b mod N`, the sign of the inverse-transform exponential, and
lexicographic logical iteration over the retained signed coordinates.  Until
then the required “horizontal wrap index” mutation and coefficient streams
are not uniquely implementable.

The 27-transform nonlinear census is correct if “transform” means a scalar
component transform and the six physical `p,curl(p)` component transforms are
reused by both linearized blocks.  A batched SciPy call can perform multiple
component transforms, so the contract should distinguish component-transform
count from Python call count.  Its 10--24 hour estimate is properly labelled
unbenchmarked and is not a capacity certificate.

## 9. ETDRK2, ticks, and smaller schema repairs

The displayed coefficients are correct for `L=-lambda`:

```text
Phi1=(1-exp(-lambda h))/lambda,
Phi2=(exp(-lambda h)-1+lambda h)/(lambda^2 h).
```

The `lambda=0` limits, unextrapolated two-half-step candidate, and divisor
three are correct for second order.  All 15 checkpoints map to integral,
strictly increasing, even ticks from zero through `4,000,000,000`, so every
shortened full step admits two integer half steps.

For deterministic implementation, spell out the small-`z` recurrences

```text
Phi1/h = sum_(j>=0) (-z)^j/(j+1)!,
Phi2/h = sum_(j>=0) (-z)^j/(j+2)!,
```

including whether the first sub-`2^-58` term is included, what “four terms”
counts, and the exact equality behavior at `z=2^-10` and the 18-term cap.

Finally consolidate the repeated `live threads = 30` statement into one
run-definition field and define it as the sum of `/proc/<pid>/task` counts
over the process tree, including the main and sampler threads.  Define output
disk allocation as the recursive sum of `st_blocks*512` under one frozen
output root, define which descriptors count as “open output files,” and use a
monotonic clock for the wall limit.  These are not mathematical defects, but
without them two conforming samplers can produce different gate decisions.

## 10. Minimum disposition

Do not repair and run triangular B123-v1 as the main experiment.  Create a
new band-center contract that:

1. locks the permanent B122 proof, test, and final review;
2. evolves the exact `E2`-projected band system on the same `0,+1,+2`
   storage and diagnoses only `(I-E2)Q(c,c)`;
3. replaces the triangular oracles, transfer rows, transform census, and
   scientific labels with band-system equivalents;
4. fixes the normalization, nonzero source oracle, FFT index map, canonical
   byte grammar, early-failure payload, and sampler finalization defects;
5. provisions and freezes the actual SciPy environment; and
6. derives a disk cap from the final exact encoding before launch.

The promotable conclusion is narrow: the present document is a thoughtful
preflight draft with correct core spectral/time-stepping algebra, but it is
neither a deterministic executable contract nor a feasible ledger under its
own resource cap.  No numerical run and no PDE/regularity claim follows.

## Bounded evidence commands

```text
sha256sum /tmp/b123_triangular_preflight_contract.md \
  proofs/b122-2d3c-linearized-shear-recenter.md \
  tests/test_b122_2d3c_linearized_shear_recenter.py \
  /tmp/b122_hostile_review.md

sha256sum tests/test_b56_attenuated_two_scale_launch.py \
  proofs/b96-first-picard-entry-frontier.md \
  tests/test_b96_first_picard_entry_frontier.py \
  proofs/b119-nonlinear-projection-graph.md \
  tests/test_b119_nonlinear_projection_graph.py \
  research/b122-2d3c-linearized-shear-recenter-route.md

.venv/bin/python -c 'import importlib.util,platform; import numpy,pydantic; \
print(platform.python_version(),numpy.__version__,pydantic.__version__, \
      importlib.util.find_spec("scipy"))'

uv run python -c 'import sys; sys.path.insert(0,"tests"); \
import test_b122_2d3c_linearized_shear_recenter as b122; \
import test_finite_support_clean_edge_obstruction as exact; \
u0,_,_=b122._datum(); q=exact._nonlinear(u0); \
high={k:v for k,v in q.items() if abs(k[2])>2}; \
print(len(q),len(high),b122._field_digest(high))'
```
