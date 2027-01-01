# B130 linearized rigorous integrator audit: permanent hostile review

Date: 2026-08-29

## Frozen scope

| artifact | SHA-256 | bytes / lines | disposition |
| --- | --- | ---: | --- |
| scratch audit source | `fd850fe7f23a9287ea7f5a31e54f0057fa8bd7cbd22ec16decb254134c8cacf3` | 54,239 / 1,213 | exact bytes reviewed |
| `research/b130-linearized-rigorous-integrator-audit.md` | `21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943` | provenance/path promotion | mathematical substance unchanged |
| reviewed scratch replay | `caa3b3154cf52c9d4d873a56f32d3d0b1fc07e54e5cf1b1502251595485b6df1` | 20,446 / 497 | exact bytes reviewed and executed |
| `tests/test_b130_linearized_rigorous_integrator_audit.py` | repository certificate | Pydantic-v2 adaptation | locks this audit/review and replays the exact proof payload |
| prior hostile review, checklist only | `cba7859397c94870530900c6eeff8a2716531d45d168634bc687151107313201` | not an authority | its three findings were re-tested |

The scratch audit and replay hashes were recomputed before and after the hostile review and
remained byte-identical. The permanent audit changes only the declared replay path and promotion
provenance shown above. No mathematical clause was changed. No dependency was installed, and no
integration array or trajectory was launched.

## Verdict

**GO.** I found no remaining mathematical, source-scope, replay, arithmetic, or
truth-boundary defect in these frozen bytes. The three defects from the prior
review are completely repaired:

1. the replay is now independent of B56/B96 implementation helpers and is
   fail-closed against its declared exact payload;
2. the dense-resource result is consistently restricted to a fully resident
   full-array dense-binary64 representation; and
3. the heat-table quantiles now use and reproduce the stated conventional
   nearest-rank rule.

`GO` applies to B130 as a source/applicability audit, its exact obstruction
lemmas, and its conditional theorem packet. It is **not** a trajectory
certificate. B130 does not prove existence of the B56 solution to `T35` or
`T4`, the endpoint error `<3`, B95 entry, global continuation, or any Clay
Millennium conclusion.

## 1. Exact replay and source locks

During the hostile review, the frozen scratch replay was run under CPython `3.14.3`:

```text
env PYTHONDONTWRITEBYTECODE=1 \
  ./.venv/bin/python \
  /tmp/b130_replay.py
```

It exited zero and emitted schema
`b130-independent-preflight-replay-v2` and the frozen canonical-payload digest

```text
12b2e48eb252ef61cdadbc42b794911651e68f1e90717a1781388bccf5c918e2
```

with DLT diagnostic values inside all four declared open intervals:

| endpoint | exponent | base-ten logarithm |
| --- | ---: | ---: |
| `T35` | `3142.5496927600404463...` | `1364.4243284336613601...` |
| `T4` | `3359.5269346342243786...` | `1458.6563472782066285...` |

All ten primary-source locks and all eight permanent repository-input locks in
B130 lines 62--97 and replay lines 28--83 were independently recomputed and
matched. In particular, the governing TeX bytes remained:

```text
DLT manuscript_v3.tex  71eda97b4b93968db0db34f6389d5c5f257c8ee7d2049bf9a70d472b75bda903
CL  main.tex            8172ee9ff6c325173a202e5b39784382bfaad062ef50a943ff91ee13348274e4
1902 setup.tex          6079cf21594fa1a9129463ce80c7f5163baf857f88fdf34dbbf6cea4fed886ce
1902 estimates.tex      6384a5ca93c1a7e61fe605ee86553ee513780a6023ee0bceb83463a6a393cbd6
```

The cited extracted `Introduction_v2.tex` has SHA-256
`fba7ed6dddd2fae8e5cb77e17ba5f52e342578e15c12a3fe562f7f3c1179c0f3`;
hashing that member directly from the locked 1902 source tar produced the same
digest. Thus the memory-prohibition quotation is also tied to the locked source
archive.

### Prior finding 1 closure: replay independence and fail-closed behavior

The repaired replay uses only Python standard-library modules (lines 1--9). It
contains the literal 44-mode Gaussian-rational field (lines 85--194) and imports
no repository code. Its literal-field digest is frozen as
`090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4`;
an adjacency reconstruction from the independently locked B96 path reproduced
44 modes and that same digest.

The script now fails closed on:

- all 18 input hashes before any computation (lines 229--236 and 372--373);
- launch count/digest and horizontal width (lines 375--385);
- determinant membership, determinant values, normalized minors, and gcd
  (lines 387--400);
- word counts, nearest-rank 90th percentiles, and primitive depths
  (lines 402--420);
- all four width-754 coefficient rows and the exact rational norm lower bound
  (lines 422--438);
- dense byte arithmetic (lines 440--450);
- declared Decimal diagnostic intervals (lines 324--365); and
- a sorted, whitespace-fixed, ASCII JSON payload against the frozen final digest
  (lines 368--369 and 452--487).

The final digest payload contains only exact integers, strings, lists, and
mappings; it contains no binary floats or Python `repr`. Set-derived values are
sorted or reduced to exact membership/count predicates before serialization.
The Decimal values are diagnostics checked against explicit open intervals and
are intentionally not presented as exact mathematical constants. The command's
`PYTHONDONTWRITEBYTECODE=1` closes the prior bytecode-write ambiguity, and code
inspection found no file-write operation in the replay.

## 2. Fourier/Leray algebra and exact B56 witnesses

For

```text
kappa(a,b,m)=a(-46,9,0)+b(9,46,0)+m(0,0,1),
```

direct expansion gives
`|kappa|^2=2197(a^2+b^2)+m^2`. The Euclidean norm of the physical Leray
projector is one. Each of the two symmetric divergence-form convolution terms
is bounded by `|kappa(K)||u_P|_2|v_R|_2`; the factor `1/2` therefore cancels the
two norm contributions. B130 (3.1)--(3.3) follows with no missing component
factor.

The literal launch independently reproduced:

```text
44 signed modes,
40 signed nonhorizontal generators,
maximum Gamma half-width 754,
width-coefficient squares 1960000/81 and 409600/81,
coefficient magnitudes 1400/9 and 640/9.
```

Both determinant pairs are members of the field. Their physical determinants
are `331281236` and `120670225`; division by `2197` gives `150788` and `54925`,
whose gcd is one. This proves that the horizontal launch subgroup is the whole
Gamma-coordinate `Z^2`; the vertical mode `(0,0,1)` closes the third coordinate.

For `v=(754,-52)` and `w=(-52,-754)`, expansion gives

```text
|r.v|^2+|r.w|^2=571220(p^2+q^2),  r=(p,q).
```

The hostile threshold comparison is exact:
`2*571220-2*753^2=8422>0`. Together with the unit-row case, this proves the
coordinate-invariant width lower bound for every `GL(2,Z)` change. Because the
two witness coefficients have magnitudes at least `640/9`, the narrow-rectangle
trace obstruction does not depend on a lucky basis choice.

## 3. Banach spaces, trace conversion, and B95 scope

The launch word length is finite because the generator set is finite,
symmetric, and generates `Z^2`; it is subadditive. Consequently

```text
zeta_(a,b,m)=eta^ell(a,b)(1+|m|)nu_v^|m|
```

is submultiplicative. The weighted `ell^1` sum of the finite-dimensional
transverse fibers is complete. For `eta>1` and `nu_v>1`, the inequality
`|kappa_h(h)|<=K_G ell(h)` supplies a positive horizontal analytic radius and
the vertical exponential supplies a positive vertical radius.

The Fourier--Chebyshev factor two gives exact domination at both slab endpoints;
no interpolation factor is omitted. If weights change, the exact interface
constant is `sup_K zeta_new/zeta_old`, and B130 correctly declares analytic
weight strengthening invalid without a separate tail certificate.

For the full signed Hermitian endpoint error,

```text
A(e)<=||e||_W,
D(e)<=||e||_W,
R(e)<=eta^-1||e||_W<=||e||_W.
```

Thus the single strict bound `<3` implies the preferred locked B106 large-AD
boxes: `D<3<10` and `R<3<82/25` at `T35`, or `R<3<183/50` at `T4`. B130 states
this only as an endpoint implication conditional on separately validated
existence; it does not claim the bound has been computed.

## 4. DLT applicability and quantitative bounds

The source scope is reported accurately. DLT `manuscript_v3.tex` lines 142--154
state a scalar PDE and an even/cosine presentation, while lines 219--238 restrict
the output derivative to `q=2p in {0,2}`. Lines 294--372 define the scalar
sequence spaces. The paper's statement that a system extension should be
straightforward is not a theorem for signed complex finite fibers. B130
therefore requires new `q=1`, Hermitian, transverse-fiber, and Leray proofs.

The cited evolution theorem at DLT lines 624--673 has the finite, tail, and two
coupling hypotheses and the strict `kappa>0` gate stated in B130. The tail
semigroup and integral equation at lines 1179--1218 and 1245--1270 retain the
full tail linearization. The finite fundamental matrix is on the freely chosen
small projection `m`, while the center cutoff is `N`; the concrete source
example `N=(4,4,4)`, `m=(2,1,1)` is at line 2725. Therefore no theorem forces
the dense DLT fundamental matrix to have the B56 numerical-center width.

For the proposed NSE extension, direct heat maximization gives

```text
C_infinity=(2e xi)^(-1/2),
||exp(t Delta)||_(W_-1 -> W)<=(2et)^(-1/2),
```

and the retained factor
`exp(-(1-xi)Lambda_*t)`. These are exact algebra, explicitly not a verbatim DLT
application.

The exact coefficientwise launch lower witness recomputed as

```text
70597306918629442069778/35814341567146293
 =1971202.1449918470588... .
```

Each summed real/imaginary component is below the corresponding complex
Euclidean vector norm, and all B130 weights are at least one. A full-slab center
within radius `<3` therefore has `C_bar>1971199.144991847...`, hence
`g(C_bar)>3942398`.

The rational lower-bound chain in B130 (6.10) is independently exact. Using its
declared elementary inequalities gives base-ten exponents

```text
1045956669/875000 =1195.3790502857... at T35,
1116919833/875000 =1276.4798091428... at T4.
```

For retained damping, putting `y=sqrt(delta)` turns the exponent into
`-Ay^2+By`. In the interior case its maximum is `B^2/(4A)`, and minimization over
`xi` gives

```text
pi^2 g(C_bar)^2/(2e Lambda_*).
```

The conservative necessary cutoff implications and the diagnostic
`5.311878...e6` threshold are consistent. B130 expressly does not elevate this
one-slab/simple-tail failure into a no-go for all adaptive DLT schedules.

## 5. CL applicability and the wrapping obstruction

CL `main.tex` lines 120--164 assume a scalar Fourier multiplier problem and a
scalar product nonlinearity. Lines 274--315 define the signed
Fourier--Chebyshev `ell^1` algebra and column norm. Lines 349--362 give the
Newton--Kantorovich hypotheses; B130 correctly flags the source's literal `Y_0`
versus `Y` notation defect rather than silently relying on it. Lines 453--470
give the finite/tail column constants, and lines 2293--2310 restrict the
constant `15.71` to `mu>=3000`.

The published NSE application at CL lines 2370--2469 is scalar 2D vorticity.
Lines 2471--2475 explicitly distinguish the open 3D global problem, and lines
2726--2733 describe the demonstrated 2D computation. B130 correctly requires a
new finite-fiber velocity/Leray theorem and does not cite this application as a
3D result.

The first-slab obstruction is exact. CL's `beta_(k,0)=b_k` is at lines 252--267,
its center is supported on the same rectangle as `A_0` at lines 368--432, and
its residual bound contains

```text
Y_2=sum_(|k|_infinity>N_1) omega_(k,0)|b_k|
```

at lines 764--816. Thus `N_1<754` omits a launch coefficient of norm at least
`640/9`, so endpoint trace domination and `Y>=Y_2` both force the first full
scalar radius above `640/9`.

The repaired multi-step argument is noncircular. For the same next-slab center,
let

```text
G=(DF)^-1 L^-1 J.
```

The successful source gate includes injectivity of `A` and
`||I-A DF||<=Z_1<1`; hence `DF` is invertible. The exact linearized solution
`G delta` has left trace `delta`, so
`||G delta||_FC>=||delta||_W`. Therefore

```text
||A L^-1 J delta||=||A DF G delta||
 >=(1-Z_1)||G delta||_FC
 >=(1-Z_1)||delta||_W,

p=||A L^-1 J||>=1-Z_1.
```

CL lines 3054--3093 propagate the prior radius through a nonnegative bound
`Y_bound=R+p r_old`. The full radii inequality, not an asymptotic approximation,
then gives

```text
(1-Z_1)r_new>Y_bound>=p r_old>=(1-Z_1)r_old,
```

and hence `r_new>r_old`. This proves the stated no-go only for the declared
full-slab scalar-ball restart. A heat-damped analytic center, correlated or
mode-resolved endpoint enclosure, or other new propagation theorem remains
outside its scope.

### Prior finding 2 closure: exact dense scope

CL says `A_0` is a finite matrix on `I^N` (lines 405--424), but it does not
mandate a dense resident serialization. The repaired B130 now states this
distinction in its executive verdict, Sections 4.3, 7.3, 11--13, and the outcome
name itself:

```text
DirectDenseCoreResourceNoGo.
```

The result applies only when the implementation declares one fully resident
full-array dense-binary64 matrix. Streamed, factorized, hierarchical, implicit,
or certified block representations are repeatedly classified **UNDECIDED** and
assigned new induced-norm, tail, time, and process-tree obligations. There is no
remaining source-algorithm no-go overclaim.

## 6. Word depths, quantiles, and resources

An independent reconstruction from the separately locked B96 launch reproduced
the exact word counts

```text
40, 759, 8057, 54969, 261727, 933059.
```

For every depth 2 through 6, direct subset checks confirmed that the exact-depth
set contains every earlier set. Meet-in-the-middle membership independently
gave primitive depths 8 for `(0,1)`, 10 for `(1,0)`, 6 for `(1,1)`, and 8 for
`(1,-1)`, with the same depths for their negatives. B130 correctly labels this
as reachability/support delay, not nonvanishing or coefficient control.

### Prior finding 3 closure: quantiles

The repaired function uses `ceil(p*n)-1` exactly (replay lines 296--298). An
independent sort of the nonzero physical eigenvalues reproduced every 90th
percentile:

| depth | nonzero count | nearest-rank 90th percentile |
| ---: | ---: | ---: |
| 1 | 40 | `1,254,970,340` |
| 2 | 758 | `2,413,404,500` |
| 3 | 8,056 | `3,909,715,290` |
| 4 | 54,968 | `5,862,830,714` |
| 5 | 261,726 | `8,444,059,650` |
| 6 | 933,058 | `11,739,999,050` |

The minima and maxima also reproduced, including the depth-six low-heat portal
`4394` and maximum `45178932240`. The table is explicitly a diagnostic.

The full-launch dense arithmetic independently recomputed to

```text
H=1509^2=2,277,081,
8H^2=41,480,783,044,488 bytes
    =37.726552404354... TiB
    =301.812419234833... * 128 GiB,

S=5H=11,385,405,
8S^2=1,037,019,576,112,200 bytes
    =943.163810108853... TiB
    =0.921058408309... PiB
    =7545.310480870830... * 128 GiB.
```

At the explicitly session-diagnostic `m=1066`, the five-grade value is
`3765.248038093159... TiB =3.677000037200... PiB`. The depth 3--6 dense values
are `0.0118080150...`, `0.5496241939...`, `12.4602634112...`, and
`158.3610533054...` TiB. These values prove only the declared resident-full-array
resource rejection.

## 7. Conditional Volterra packet

Expanding the mild equation about a prescribed non-feedback center gives
exactly

```text
(I-K_c)e=g+B(e,e).
```

The derivative-loss heat bound integrates to
`beta_h=sqrt(2h/e)`. The two cross terms in `K_c` give kernel coefficient
`M=sqrt(2/e)C_c`. The `n`-fold convolution of `t^-1/2` has the exact simplex
factor

```text
[M Gamma(1/2)sqrt(h)]^n/Gamma(n/2+1).
```

Consequently the displayed positive series is finite for finite `C_c,h` and
bounds `(I-K_c)^-1`. With `Y=R_c rho` and `Z=R_c beta_h`, the conditions
`Y+Zr^2<=r` and `2Zr<1` give a self-map and a strict contraction on the declared
closed radius-`r` ball. The uniqueness assertion is correctly limited to the
mild solution satisfying that ball bound.

No residual, infinite tail, grade resolvent, or radii inequality for the B56
center is supplied. The proposed grade-resolved refinement is consistently
called new theorem design and is assigned explicit outward-enclosure
obligations. There is no circular validation gate.

## 8. Final theorem and truth-boundary audit

Every positive conclusion has one of the following exact scopes:

- algebraic Fourier/weight/trace identities;
- exact launch-lattice, reachability, coefficient, or resource arithmetic;
- a no-go for a specifically declared sufficient constant or implementation;
- a primary-source applicability classification; or
- a conditional contraction theorem whose numerical hypotheses remain open.

The document explicitly lists the unproved residual, evolution, tail, adaptive
schedule, existence, endpoint, B95, global, and arbitrary-data obligations at
lines 1195--1210. It ends by saying that the evidence selects a research
direction and does not certify a trajectory or solve Navier--Stokes. I found no
quantifier that crosses that boundary.

## Verification record

Read-only checks performed:

```text
sha256sum on both frozen artifacts, the prior review, all ten primary inputs,
and all eight locked repository inputs

env PYTHONDONTWRITEBYTECODE=1 <locked-venv-python> <scratch-b130-replay>

nl -ba / sed on the full B130 audit, full replay, DLT/CL/1902 primary TeX, and
locked B56/B95/B106/B113/B88 inputs

independent Fraction/Decimal/integer recomputations of the determinant/index,
width inequality, norm witness, rational DLT exponents, dense bytes, TiB/PiB
ratios, word-set containment, primitive depths, and nearest-rank heat table
```

No full Navier--Stokes solve, integration array, allocation, benchmark,
dependency installation, repository edit, commit, or tag was performed.
