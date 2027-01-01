# B130 primary-source audit: rigorous integration for the exact B56 datum

Date: 2026-08-29
Status: source and theorem applicability audit; no trajectory computation
Repository mutation: none in the audited scratch derivation

Promotion provenance: the mathematical text below was independently reviewed at scratch
SHA-256 `fd850fe7f23a9287ea7f5a31e54f0057fa8bd7cbd22ec16decb254134c8cacf3`.
This permanent artifact changes only replay paths and provenance. Its Pydantic-v2 certificate is
`tests/test_b130_linearized_rigorous_integrator_audit.py`; the reviewed standalone replay remains
identified by its frozen scratch hash below.

## 1. Executive verdict

There is a mathematically credible validated-integration route to the missing
B56-to-B95 bridge, but neither audited paper can be invoked verbatim. The two
finite-dimensional constructions have materially different resource profiles.
If CL includes the B56 launch width in its source rectangle, a declared fully
resident dense-binary64 representation of its finite matrix is impossible on
this host. If it omits that width, it inherits a source scalar radius above
`640/9` that its multi-step wrapping formula cannot decrease. Streamed,
factorized, hierarchical, or implicit certification of the wide finite matrix
is not resource-falsified here; it needs new induced-norm, tail, time, and
process-tree bounds. DLT instead separates a large numerical center from a much
smaller dense fundamental-matrix core and is not subject to the narrow-rectangle
wrapping obstruction.

The decisive classifications are:

| route | published theorem on exact 3D velocity NSE | analytic extension | source-faithful finite algorithm at B56 width | B130 verdict |
| --- | --- | --- | --- | --- |
| Duchesne--Lessard--Takayasu (DLT), arXiv:2402.00406v2 | **NO**: scalar, cosine/even presentation, output derivative order `q in {0,2}` | vector/Hermitian/divergence-free/Leray is routine finite-fiber algebra; signed complex Fourier and `q=1` require a rewritten theorem/proof | **CONDITIONAL GO**: dense `Phi/Psi` only on a freely chosen small low-mode core `m`; a larger numerical center `N` and its tail can be sparse/FFT | **REVISE; run the exact tail/coupling preflight before implementation** |
| Cadiot--Lessard (CL), arXiv:2502.20644v1 | **NO**: scalar general theorem; its NSE application is scalar 2D vorticity | signed Fourier and first derivatives are already native; a finite-fiber, matrix-output Leray version needs a rewritten theorem/proof | **NO-GO for the declared direct implementation**: a fully resident dense-binary64 width-`>=754` matrix exceeds host memory; a smaller rectangle starts above `640/9` and the source scalar wrapping radius cannot decrease. Implicit wide-matrix certification remains undecided | **REVISE analytically; two declared implementations fail, while implicit wide representations require new bounds** |
| sparse launch-word-graded Volterra/Fourier--Chebyshev hybrid derived below | not a source theorem | genuinely new, but it has a short exact core identity and finitely enumerable obligations | avoids a dense spatial inverse; feasibility not yet demonstrated | **GO only to a small scalar/grade preflight and theorem implementation** |

The weakest result worth targeting is not a long generic trajectory theorem. It
is this datum-specific bridge:

> For either `T35=7/20000000` or `T4=1/2500000`, prove existence of the exact B56
> solution through that endpoint and prove, around the locked B106 first-Picard
> center `c`, the single full-tail bound
> `||u(T*)-c(T*)||_{W}<3`, where `W` is the coefficient space defined in Section
> 5 and controls one vertical derivative.

That one strict norm bound implies all three preferred B106 remainder bounds:
`A(w)<3`, `D(w)<3<10`, and `R(w)<3<82/25` at `T35` (or
`R(w)<3<183/50` at `T4`). The locked B106 implication then enters the locked B95
basin. This is the weakest complete certificate I found. **None of its missing
validated-integration inequalities is currently proved.**

Any proposed **fully resident dense-binary64** finite inverse whose center must
contain the full B56 launch should be rejected before allocation. Even discarding
vertical grades, vector components, Hermitian bookkeeping, Chebyshev time
coefficients, and interval endpoints, horizontal half-width 754 requires a scalar
dense array of 37.7266 TiB, 301.8 times a 128 GiB host. The five-grade scalar
array lower bound is 0.9211 PiB. This is an exact
`DirectDenseCoreResourceNoGo` for that declared representation, not for every CL
representation of the wide source rectangle. CL's narrow source rectangle fails
instead by its nondecreasing scalar wrapping radius. Neither result is a NO-GO
for DLT's smaller fundamental projection. Streamed solves and certified
factorized/hierarchical/implicit CL representations remain unclassified.

## 2. Primary sources and byte locks

All source claims below were checked against the downloaded primary-source
bytes, not abstracts or secondary summaries.

| source | local location | SHA-256 |
| --- | --- | --- |
| DLT PDF, arXiv:2402.00406v2 | `/tmp/arxiv-2402.00406v2.pdf` | `94b18969627c5ac286d5856619446604610309d55b83685ec1caa29ad39e1175` |
| DLT arXiv source archive | `/tmp/arxiv-2402.00406v2.tar` | `4a0a3c63829660a404de7590ac06a5dfd0250b62a3e1866c10d8bd4946fa958a` |
| DLT main TeX | `/tmp/arxiv-2402.00406v2-src/manuscript_v3.tex` | `71eda97b4b93968db0db34f6389d5c5f257c8ee7d2049bf9a70d472b75bda903` |
| CL PDF, arXiv:2502.20644v1 | `/tmp/arxiv-2502.20644v1.pdf` | `0633971711c1a1db4345766f6ebbfdc7211bb61c6f51b0c11ed9d56f542d5197` |
| CL arXiv source archive | `/tmp/arxiv-2502.20644v1.tar` | `a52dd8a34a12879dce83b8535088be28cee52644b8acf4c89d95d7d2fb2e35c9` |
| CL main TeX | `/tmp/arxiv-2502.20644v1-src/main.tex` | `8172ee9ff6c325173a202e5b39784382bfaad062ef50a943ff91ee13348274e4` |
| van den Berg--Breden--Lessard--van Veen PDF, arXiv:1902.00384v1 | `/tmp/arxiv-1902.00384v1.pdf` | `97e81647e108b8d73122c5e0c9fdc11da3ed291abb724519eab7f9ad74a05d29` |
| 1902.00384 source archive | `/tmp/arxiv-1902.00384v1.tar` | `a86f148d362f1c5c752cce954f98fd434ec44baff9af3a315e7d2ea07657c0ae` |
| 1902.00384 `setup.tex` | `/tmp/arxiv-1902.00384v1-src/setup.tex` | `6079cf21594fa1a9129463ce80c7f5163baf857f88fdf34dbbf6cea4fed886ce` |
| 1902.00384 `estimates.tex` | `/tmp/arxiv-1902.00384v1-src/estimates.tex` | `6384a5ca93c1a7e61fe605ee86553ee513780a6023ee0bceb83463a6a393cbd6` |

Primary URLs: `https://arxiv.org/abs/2402.00406`,
`https://arxiv.org/abs/2502.20644`, and
`https://arxiv.org/abs/1902.00384`.

The third source is directly useful but limited: it proves that vector-valued
Fourier convolution, divergence-free closed subspaces, reality symmetry, and a
finite-matrix-plus-diagonal-tail Newton proof can be handled for 3D NSE periodic
orbits. It is **not** an IVP integrator and does not supply the DLT/CL tail theorem
needed here. Its own introduction says its actual 3D implementation was
memory-prohibitive (`Introduction_v2.tex`, lines 40--52).

Locked local inputs consulted:

| input | SHA-256 |
| --- | --- |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `proofs/b95-lattice-shear-wiener-basin.md` | `29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e` |
| `proofs/b106-intermediate-handoff-frontier.md` | `22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea` |
| `proofs/b113-exact-tail-wavepacket-growth.md` | `b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde` |
| `tests/test_b113_exact_tail_wavepacket_growth.py` | `bca9c15de65d749ebcdc2dadea62fef77569c36a6c49d972688b291b3dd3d446` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `research/b88-transformed-fft-preflight-report.md` | `3859412290e04fa078297bbd3265bdc8d572b260aecebe45f7ffc32bf710aaad` |

The changing B127 contract scratch was read only. Because it is a concurrent
`/tmp` artifact rather than a promoted theorem artifact, no byte lock is claimed
for it and facts taken only from it are labeled **current-session diagnostic**.

The exact audit computations were independently and fail-closed replayed from the
standalone scratch program with SHA-256
`caa3b3154cf52c9d4d873a56f32d3d0b1fc07e54e5cf1b1502251595485b6df1`.
The permanent strict certificate is executed with:

```text
uv run pytest -q tests/test_b130_linearized_rigorous_integrator_audit.py
```

The independently reviewed scratch replay emitted digest
`12b2e48eb252ef61cdadbc42b794911651e68f1e90717a1781388bccf5c918e2`.
The replay contains an independent literal 44-mode Gaussian-rational B56 field;
it imports no B56/B96 builder or private digest helper. Before use it hash-locks
all ten primary-source files and all eight permanent repository inputs listed
above. It verifies the launch digest, determinant-witness membership,
width/magnitude rows, index, word counts/depths, nearest-rank heat quantiles,
resource values, rational norm lower bound, and declared Decimal intervals for
the DLT diagnostics. A versioned, sorted canonical JSON grammar is checked
against the frozen replay digest; Python `repr` is not an authority. The
displayed environment prevents import bytecode writes, and the replay itself
writes no files.

## 3. Exact B56 Fourier formulation and finite-fiber algebra

Use Gamma coordinates `K=(a,b,m)` and the physical wave vector

```text
kappa(K)=a(-46,9,0)+b(9,46,0)+m(0,0,1),
Lambda_K=|kappa(K)|^2=2197(a^2+b^2)+m^2.
```

The B95 source proves the basis identities, uniqueness of these coordinates,
the physical spectral gap, and invariance (`b95...md`, lines 90--125). It is
essential that all heat, derivative, and Leray multipliers use `kappa(K)`, not
`K`. The B88 negative check measured relative error `1.045980519...` when the
transformed coordinate was incorrectly used in the Leray projection
(`b88...report.md`, lines 104--115).

For `K != 0`, define the transverse fiber and Leray multiplier

```text
E_K={z in C^3 : kappa(K) dot z=0},
P_K=I-kappa(K) kappa(K)^T/Lambda_K.
```

Set `u_0=0` and impose Hermitian reality `u_{-K}=conj(u_K)`. In divergence form,
the symmetric quadratic term has the exact coefficient estimate

```text
Q(u,v)_K=-(i/2)P_K sum_{P+R=K} div_K(u_P tensor v_R+v_P tensor u_R),

|Q(u,v)_K|_2
 <= |kappa(K)| sum_{P+R=K}|u_P|_2 |v_R|_2.                (3.1)
```

The apparent factor two cancels by relabeling the second ordered convolution.
This is exactly the B95 estimate (`b95...md`, lines 151--165). Consequently, if
`zeta` is any submultiplicative scalar mode weight and

```text
||u||_zeta=sum_K zeta_K |u_K|_2,
||f||_{zeta,-1}=sum_K zeta_K |f_K|_2/max(1,|kappa(K)|),
```

then

```text
||Q(u,v)||_{zeta,-1} <= ||u||_zeta ||v||_zeta,            (3.2)
||DQ(c)h||_{zeta,-1} <= 2||c||_zeta||h||_zeta.            (3.3)
```

This avoids a spurious factor 3 or 9 from componentwise absolute values. The
price is that finite block operator norms must be weighted column sums of
induced Euclidean fiber norms, rather than scalar absolute column sums.

Heat, `P_K`, and `Q` preserve the Gamma lattice, the transverse fibers, the mean
zero condition, and Hermitian reality. These are closed real subspaces. One may
either restrict the fixed-point theorem to them, or prove uniqueness in the
full complex space and use invariance under conjugate reflection. The latter
strategy is carried out for 3D NSE periodic orbits in arXiv:1902.00384v1:
`setup.tex` lines 22--50 give the convolution derivative identity, lines
263--323 define the weighted vector space and closed divergence-free subspace,
and lines 548--552 recover divergence and reality by invariance and uniqueness.
Thus the finite-component and constraint part is routine. It still must be
written into an IVP theorem; it cannot be cited as though the scalar DLT/CL
statement already contains it.

## 4. The rectangular-width obstruction and exact dense preflight

### 4.1 The launch generates the full Gamma lattice

An independent replay of the literal B56 builder reconstructed 44 modes: 40
nonhorizontal grade-zero modes and the four vertical shear modes
`(0,0,±1),(0,0,±2)`. Every physical mode had integral Gamma coordinates. The
maximum was

```text
max_K max(|a|,|b|)=754.
```

The launch horizontal subgroup is all of the horizontal Gamma lattice. A short
integer witness uses these two pairs of launch modes:

```text
det[(-35152,-4394),(-9038,-10554)] = 331281236
                                      =2197*150788,
det[(-17576,-2197),(-15379,-8788)] = 120670225
                                      =2197*54925,
gcd(150788,54925)=1.
```

Since every launch mode already lies in Gamma and the normalized minors have
gcd one, the index of the generated horizontal subgroup inside Gamma is one.
The vertical launch contains `(0,0,1)`. Therefore no coarser invariant
sublattice can contain the full launch.

### 4.2 No unimodular coordinate change shrinks the rectangular width

Two launch coordinates are

```text
v=(754,-52),              w=(-52,-754).
```

For any nonzero integer row `r=(p,q)`, direct expansion gives

```text
|r dot v|^2+|r dot w|^2=571220(p^2+q^2).                  (4.1)
```

If both absolute values were at most 753 and `p^2+q^2>=2`, the left side would
be at most `2*753^2=1134018`, whereas the right side would be at least
`2*571220=1142440`, a contradiction. If `p^2+q^2=1`, the two absolute values
are 754 and 52 in some order. Hence every nonzero integer row has launch width
at least 754. The rows of every `GL(2,Z)` coordinate change are nonzero integer
rows, so every rectangular Gamma-coordinate representation has half-width at
least 754. The current basis attains the lower bound.

This disposes of a tempting but false resource escape: the large coordinate is
not an unlucky lattice basis.

### 4.3 Predeclared scalar dense-core preflight

Before constructing a fundamental matrix or approximate inverse, evaluate the
single scalar

```text
rho_dense(m)=8*((2m+1)^2)^2/(128*2^30).                   (4.2)
```

This deliberately counts only one horizontal grade, one real scalar per site,
one binary64 number per matrix entry, no Chebyshev coefficients, no interval
endpoints, and no components. It is therefore a lower bound for a declared
explicit fully resident dense-binary64 finite matrix required to contain the
full launch. Predeclare:

```text
rho_dense>1  => DirectDenseCoreResourceNoGo.
```

At full-launch rectangular half-width `m=754`,

```text
H=(2*754+1)^2=2,277,081,
8H^2=41,480,783,044,488 bytes=37.726552 TiB,
rho_dense(754)=301.812.
```

Thus even the intentionally undercounted explicit scalar array cannot be
resident on this host. With the five signed grades used by the current B127
model,

```text
S=5H=11,385,405 site-grades,
8S^2=1,037,019,576,112,200 bytes=943.163810 TiB
     =0.921058 PiB=7545.31*(128 GiB).
```

At the **current-session diagnostic** B127 coarse `m=1066`, there are
`4,549,689` horizontal sites and `22,748,445` five-grade sites. One binary64
scalar fully resident dense matrix is `3,765.248 TiB` (`3.677 PiB`). Components, transverse
degrees of freedom, Hermitian interval storage, and CL time coefficients only
increase these numbers.

This scalar preflight falsifies the declared fully resident dense-binary64 CL
implementation when its source rectangle contains every launch mode. It also
falsifies a DLT implementation that uses the same explicit representation and
unnecessarily sets its fundamental projection equal to the full
numerical-center width. It does not falsify DLT with `m << N`, nor a streamed,
factorized, hierarchical, or implicit CL representation. Those CL alternatives
must certify induced column norms, tails, runtime, and process-tree memory by a
new argument before launch.

## 5. Exact Banach spaces and endpoint traces

### 5.1 A launch-word/vertical Wiener space

Let `G` be the 40 signed nonhorizontal B56 launch generators in horizontal
Gamma coordinates. Define the word length

```text
ell(h)=min{d>=0 : h=g_1+...+g_d, each g_j in G},
ell(0)=0.
```

Section 4 proves that `G` is finite, symmetric, and generates `Z^2`, so `ell`
is finite and

```text
ell(h+h') <= ell(h)+ell(h').                               (5.1)
```

For `eta>=1` and `nu_v>=1`, define

```text
zeta_(a,b,m)=eta^ell(a,b) * (1+|m|) * nu_v^|m|,            (5.2)

W_(eta,nu_v)={Hermitian mean-zero u_K in E_K:
              sum_K zeta_K |u_K|_2 < infinity}.            (5.3)
```

Both `(1+|m|)nu_v^|m|` and `eta^ell` are submultiplicative,
so `zeta_(K+L)<=zeta_K zeta_L`. Weighted `ell^1` over finite-dimensional
Euclidean fibers is complete. Equations (3.2)--(3.3) follow.

For `eta>1,nu_v>1`, this norm also implies a positive physical analytic radius.
Indeed, if `K_G=max_{g in G}|kappa_h(g)|`, then
`|kappa_h(a,b)|<=K_G ell(a,b)`, hence
`eta^ell>=exp((log eta)|kappa_h|/K_G)`. The vertical factor is already
exponential. Heat is diagonal and does not alter the weight.

The polynomial factor `(1+|m|)` is not decorative: it is exactly what turns the
B95 `D` endpoint trace into a bounded functional.

### 5.2 Fourier--Chebyshev slab space

For a slab `[t_j,t_{j+1}]`, write

```text
u_K(t)=U_(K,0)+2 sum_(n>=1) U_(K,n) T_n(theta_j(t))
```

and define

```text
||U||_FC=sum_K zeta_K (|U_(K,0)|_2
                       +2 sum_(n>=1)|U_(K,n)|_2).          (5.4)
```

This is the vector-fiber counterpart of CL's space. Since `|T_n|<=1`,

```text
sup_t ||u(t)||_W <= ||U||_FC.                              (5.5)
```

At the right endpoint, the exact evaluation is

```text
gamma_+(U)_K=U_(K,0)+2 sum_(n>=1)U_(K,n),
||gamma_+(U)||_W<=||U||_FC.                               (5.6)
```

The left endpoint uses `(-1)^n` and has the same norm. This is the exact slab
interface conversion; no interpolation constant is missing.

If slab weights change, the exact conversion factor is

```text
C_(j->j+1)=sup_K zeta^(j+1)_K/zeta^j_K.                   (5.7)
```

It is finite when weights are frozen or weakened. Increasing either analytic
weight without a separate stronger endpoint-tail certificate gives `C=infinity`
and is invalid.

### 5.3 B95 trace conversion and the one-number bridge target

For any endpoint error `e=u-c`, triangle inequality and (5.2) give

```text
A(e)=sum_m |e_(0,0,m)|_2              <= ||e||_W,
D(e)=sum_m |m||e_(0,0,m)|_2           <= ||e||_W,
R(e)=sum_((a,b)!=(0,0)) |e_(a,b,m)|_2 <= eta^-1||e||_W
                                             <=||e||_W.   (5.8)
```

The sums here are over the full signed Hermitian sequence. A reduced-storage
implementation must restore the exact pair factors before reporting the norm.

B106 proves preferred full-remainder boxes (`b106...md`, lines 230--280): at
`T35`, `(A(w),D(w),R(w))<(3,10,82/25)` suffices, and at `T4`,
`(3,10,183/50)` suffices. Therefore either strict certificate

```text
||u(T*)-c(T*)||_W < 3                                    (5.9)
```

implies the relevant preferred box. Combining only already locked implications,
(5.9) plus validated existence to `T*` would enter B95. This reduces the
endpoint evaluator to one exact norm radius, although retaining separate
`A/D/R` intervals may yield a much easier numerical proof.

## 6. Route A: DLT semigroup/evolution operator

### 6.1 What the source actually proves

DLT treats the scalar class

```text
u_t=(lambda_0+lambda_1 Delta+lambda_2 Delta^2)u+Delta^p N(u),
p in {0,1}, q=2p in {0,2}.
```

This is explicit at `manuscript_v3.tex` lines 142--154 and 219--238. The authors
say a systems extension "should be rather straightforward" but identify
computational cost as the main limitation (line 148). They use an even cosine
presentation, while saying odd and general periodic cases can be adapted (line
154). Their coefficient algebra and derivative-lost spaces are at lines
294--372.

The core evolution theorem (`manuscript_v3.tex`, lines 624--673) assumes finite,
tail, and coupling bounds

```text
W_m,q, W_infinity,q, bar_W_infinity,q, doublebar_W_infinity,q,
E_(m,infinity), E_(infinity,m)
```

and requires

```text
kappa=1-W_m,q*doublebar_W_infinity,q
          *E_(m,infinity)*E_(infinity,m)>0.               (6.1)
```

It then gives the explicit 2-by-2 comparison-matrix bound in lines 666--672.
The tail heat estimate is (`manuscript_v3.tex`, lines 1179--1218)

```text
||exp(tL_tail) Q psi||
 <= C_infinity t^-gamma exp(-(1-xi)|mu_*|t)||psi||,
C_infinity=(gamma/(e xi))^gamma
   sup_tail |k|^q/|mu_k|^gamma.                           (6.2)
```

Multi-step endpoint coupling is explicit at lines 1700--1806. Each slab's
linearized evolution can be validated independently, making cost additive in
the number of slabs (lines 1743--1764), but endpoint errors still propagate
through the lower-triangular coupling.

### 6.2 Exact `q=1` extension

For NSE heat, `mu_K=-Lambda_K=-|kappa(K)|^2`. Taking `q=1` and
`gamma=1/2` in the algebra underlying (6.2) gives the exact finite constant

```text
sup_K |kappa(K)|/Lambda_K^(1/2)=1,
C_infinity=(1/(2e xi))^(1/2).                             (6.3)
```

Equivalently, for the derivative-lost space from Section 3,

```text
||exp(t Delta)||_(W_-1 -> W) <= (2et)^-1/2,               (6.4)

||exp(t Delta)D||_tail
 <=(2e xi)^-1/2 t^-1/2 exp(-(1-xi)Lambda_* t),            (6.5)
```

where `Lambda_*=min_(K outside F)Lambda_K`. These follow by maximizing
`x exp(-xi x^2 t)`. Thus first-order derivative loss is analytically compatible
with DLT's smoothing mechanism.

It is nevertheless not a verbatim application. The published PDE restricts
`q` to 0 or 2, its cosine formulation uses real scalar coefficients and even
output derivatives, and its finite/tail construction must be rewritten for
signed complex modes, Euclidean vector fibers, and the matrix multiplier
`P_K`. This is a routine extension in mathematical idea, not a citation-free
substitution.

### 6.3 The dense DLT core is not forced to contain the launch

DLT explicitly forms

```text
C^(m)(t,s)=Phi(t)Psi(s),   Psi=Phi^-1,
```

where `Phi` is the full `m_1...m_d` dimensional fundamental solution matrix
(`manuscript_v3.tex`, lines 773--800), and validates all its columns (lines
795--1032). The induced `ell^1` bound is the maximum weighted absolute column
sum of that full matrix (lines 788--791). Convolution sparsity in
`DQ(c(t))` does not make the fundamental matrix sparse: repeated paths fill it,
and the published norm certificate requires every column.

But the source distinguishes the numerical-center cutoff `N` from the smaller
fundamental projection `m`. Its 3D Swift--Hohenberg example uses `N=(4,4,4)`
and `m=(2,1,1)` (`manuscript_v3.tex`, line 2725). More importantly, its tail
equation is not a free heat equation: Theorem 3.7 solves the full infinite-tail
linearization

```text
c_inf(t)=exp((t-s)L_inf)Q psi_inf
 + integral exp((t-r)L_inf)(I-Pi_m)Q DN(bar a(r))c_inf(r) dr
```

and bounds its evolution (`manuscript_v3.tex`, lines 1245--1270). High launch
modes may therefore live in the finite numerical center and analytic tail while
`Phi/Psi` is formed only on a small low-mode core. The large center still needs
sparse/FFT residual evaluation and interval storage, but Section 4's dense
matrix lower bound does not apply to DLT unless one sets `m=N`.

Therefore the resource classification is:

```text
DLT theorem extension: REVISE.
DLT with m=N at B56 width and a fully resident dense-binary64 Phi/Psi:
DirectDenseCoreResourceNoGo.
DLT with a small low-mode m and sparse/FFT center N: not resource-falsified.
```

A sparse Krylov action on selected vectors would not certify the required
maximum column norm. A matrix-free interval resolvent or a positive block
comparison theorem would be a new proof and algorithm if even the chosen low
core is too large. A streamed column-by-column realization of the source matrix
is not ruled out by the resident-byte count alone, but it must predeclare and
certify runtime, scratch memory, interval dependency, and the final maximum over
all columns.

### 6.4 Exact absolute-tail preflight: the published simple bound fails

The separation `m << N` removes the dense-memory obstruction, but it exposes a
severe quantitative obstruction in the source's absolute tail estimate. For
the vector quadratic convolution, (3.3) gives the DLT function

```text
g(C_bar)=2 C_bar,       C_bar=sup_t ||bar a(t)||_W.       (6.6)
```

A rigorous coefficientwise lower bound for the exact B56 launch is obtained by
summing the largest absolute component in each coefficient:

```text
||u_0||_W >= ||u_0||_(eta=nu_v=1)
 >= 70597306918629442069778/35814341567146293
 > 1971202.144991847.                                      (6.7)
```

The exact shear contribution is `22/9`; direct outward Euclidean summation gives
the sharper diagnostic nonhorizontal value `2077632.139577221122...`, but (6.7)
is the rational proof lower bound. Any center in a full-slab ball of radius
less than 3 therefore has `C_bar>1971199.144991847`.

For `q=1`, `gamma=1/2`, and `B(1/2,1/2)=pi`, the source's pointwise tail bound
is exactly

```text
W_tail(delta)=C_inf delta^(-1/2)
 exp[-(1-xi)Lambda_* delta+C_inf g(C_bar) pi sqrt(delta)],
C_inf=(2e xi)^(-1/2).                                    (6.8)
```

The ready-made uniform constants in Lemma 3.9 then discard the negative
exponential and use

```text
W_inf,1=C_inf exp[C_inf g(C_bar) pi sqrt(tau)].           (6.9)
```

(`manuscript_v3.tex`, lines 1450--1467). The smallest right side over
`0<xi<=1` occurs at `xi=1`. A high-precision evaluation using (6.7) gives
diagnostic base-ten logarithms `1364.42...` at `T35` and `1458.65...` at `T4`.
The following weaker displayed bounds are rationally certified: use `e<3`,
`pi>3`, `sqrt(T35)>59/100000`, `sqrt(T4)>63/100000`, `ln(10)<7/3`, and
`C_inf>2/5>e^-2`. They give

```text
W_inf,1 > 10^1195 at T35,
W_inf,1 > 10^1276 at T4.                                (6.10)
```

Thus the published simple one-slab tail constants are a **quantitative NO-GO**
for an ordinary binary64/128-GiB validation at either target. This is a
delimited statement about the source's explicit sufficient constants, not a
claim that the exact evolution operator is that large.

Retaining the damping instead gives the exact scalar preflight

```text
Theta_DLT(xi)=max_(0<=delta<=tau)
 [-A delta+B sqrt(delta)],
A=(1-xi)Lambda_*,       B=C_inf g(C_bar) pi.              (6.11)
```

Writing `y=sqrt(delta)`, its maximum is at
`y=min(sqrt(tau),B/(2A))` (with the evident `A=0` endpoint case). In the
interior case, minimizing the maximum over `xi` gives `xi=1/2` and

```text
min_xi Theta_DLT = pi^2 g(C_bar)^2/(2e Lambda_*).         (6.12)
```

Even the modest predeclared target `Theta_DLT<=1` would require, at the first
slab, a rigorously conservative `sqrt(Lambda_*)>4.73e6`; this follows already
from `pi>3`, `g>3942398`, and `sqrt(2e)<5/2`. The high-precision diagnostic is
`5.31e6`. For a rectangular finite core, the conservative bound requires both
a horizontal Gamma half-width above `100656` and a vertical cutoff above 4.73
million, because either omitted direction sets `Lambda_*`. Making that the
fully resident dense-binary64 `m` core gives an immediate
`DirectDenseCoreResourceNoGo`. This byte count alone does not rule out streamed
or implicit source-matrix certification at that cutoff. If `Lambda_*=9`, the
high-precision endpoint diagnostic `Theta_DLT<=1` instead puts the first slab
near or below `3.55e-14`; the exact retained-damping preflight (6.11), not this
rounded diagnostic, must set the actual gate. An adaptive
multi-step schedule could in principle use such a short initial layer and let
the center norm fall, so (6.10)--(6.12) do not prove a theorem-level no-go for
all DLT schedules. They do prove that a viability preflight must compute the
full schedule of (6.11), the off-diagonal couplings, and `kappa`; a single
T35/T4 slab with the published simple tail constants must be rejected.

B113 supplies an independent hostile check on any attempted dissipative
shortcut. At `t*=1/168575810`, vertical cutoff `M=100000`, and horizontal sector
`|k_h|<77910`, its exact divergence-free wavepacket has frozen linearized
energy growth greater than `3e9`. This does not contradict DLT, which permits
transient growth, and it does not prove propagator growth. It does rule out
replacing (6.8) by a uniformly contractive unweighted tail estimate at that
cutoff. A viable DLT revision must tolerate this transient growth or exploit a
certified signed/skew-aware evolution bound.

## 7. Route B: CL fully spectral Fourier--Chebyshev Newton--Kantorovich

### 7.1 What the source actually proves

CL assumes a scalar Fourier eigenvalue `lambda_k` tending to `-infinity` and a
scalar polynomial product of constant-coefficient scalar multipliers
`Q_1(u)...Q_p(u)`, with `q_(j,k)/lambda_k ->0`
(`main.tex`, lines 120--164). It uses all signed Fourier indices and the weighted
Fourier--Chebyshev algebra

```text
omega_(k,0)=(1+s_1|k|_1)^s_2 nu^|k|_1,
omega_(k,n)=2 omega_(k,0), n>=1
```

at lines 274--315. This is much closer to Hermitian periodic data than DLT's
cosine presentation.

The key tail theorem is

```text
||L_k^-1 Lambda|| <= C_0(mu_k)/(2+mu_k),                  (7.1)
mu_k=-(h/2)(lambda_k-lambda_sup),
```

with column refinements (`main.tex`, lines 453--470). For `mu>=3000`, the
source proves `C_0=C_1=15.71` (lines 2293--2310); the range below 3000 requires
the source's finite interval algorithm.

The Newton--Kantorovich theorem defines `Y,Z_1,Z_2` and requires

```text
(1/2)Z_2(r)r^2-(1-Z_1)r+Y<0,
Z_1+Z_2(r)r<1.                                            (7.2)
```

The TeX literally writes `Y_0` in (7.2) after defining `Y` (`main.tex`, lines
349--362); this is an evident notation defect that an implementation must fix,
not reproduce silently.

For NSE velocity on Gamma, the CL scalar heat eigenvalue is
`lambda_K^CL=-Lambda_K` in the notation of Section 3,
so

```text
mu_K=(h/2)[2197(a^2+b^2)+m^2].                           (7.3)
```

Combining (3.1) with (7.1), the first-order output multiplier has tail factor

```text
|kappa(K)| C_0(mu_K)/(2+mu_K)
 ~ 2 C_0/(h|kappa(K)|).                                  (7.4)
```

This is precisely the compactness needed for a first-order quadratic
nonlinearity. At `h=4e-7`, however, the asymptotic `mu>=3000` formula starts only
at `|kappa|>=sqrt(6000/h)`, about 122,475. The high B56 launch witness
`(754,-52)` has `mu` about 251, so the complete certified table on
`0<=mu<=3000` remains an implementation dependency; the asymptotic constant
alone is insufficient.

### 7.2 Why the paper's 2D NSE theorem is not the required theorem

The application at `main.tex` lines 2370--2469 is the scalar 2D vorticity
equation. Velocity is recovered by the order-minus-one Biot--Savart
multiplier, and the nonlinear term is factored into first derivatives of scalar
products. The demonstrated orbit uses spatial cutoff `N_1=15`, Chebyshev cutoff
`N_2=10`, 73 steps of length 0.03 and a final 0.72 step (lines 2726--2733). Its
global trap uses a specifically 2D vorticity estimate. The paper explicitly
says 3D global existence remains open (lines 2471--2475) and that a similar 3D
framework is under investigation (line 2833).

Three-dimensional vorticity has vortex stretching and does not reduce to this
scalar theorem. The cleaner B56 formulation is vector velocity with the output
matrix multiplier `-iP_K kappa_j`. The scalar Assumption Q does not contain that
matrix-output, finite-fiber polynomial verbatim. Equations (3.1)--(3.3) show the
required extension is finite and natural. ArXiv:1902.00384 independently shows
that comparable 3D vector Fourier/Leray constraints can be handled. A new
finite-fiber CL theorem still has to state and prove the block versions of every
`Y/Z/C_A0` bound.

### 7.3 Exact no-gos for two declared CL implementations

CL fixes the rectangular set

```text
I^N={(k,n): |k|_infinity<=N_1, n<=N_2}
```

and constructs

```text
A_0 approximately pi^N(I+K)^-1 pi^N,
```

with `A_0` explicitly treated as a matrix (`main.tex`, lines 368--426). Its
operator norm is a maximum weighted absolute column sum (lines 311--315), and
later tail estimates explicitly use columns of `A_0` (lines 453--470). The
nonlinear convolution or Jacobian can be applied sparsely/with FFTs. The source
does not, however, require one binary64 value for every `A_0` entry to be held
resident simultaneously. If an implementation chooses that explicit dense
representation, time coefficients and vector fibers make its dimension larger
than the Section 4 lower bound whenever the rectangle contains the full launch.
Streamed solves or certified factorized, hierarchical, and implicit actions are
not covered by that byte count.

For CL, unlike DLT, the same rectangular `N` supports both the approximate
solution and `A_0`: the source assumes `bar U=pi^{<=N}bar U` (`main.tex`, lines
428--432). The exact initial trace is built into `F` through `beta_(k,0)=b_k`
(`main.tex`, lines 252--267). Two width-754 launch pairs are

```text
(a,b)=(754,-52):  |(u_0)_K|_2=1400/9,
(a,b)=(52,754):   |(u_0)_K|_2=640/9.                    (7.5)
```

If `N_1<754`, every Chebyshev coefficient of `bar U_K` vanishes at at least one
of these spatial modes. Consequently, for the **first-slab full
Fourier--Chebyshev radius**, the initial endpoint evaluator gives

```text
||U-bar U||_FC >= |u_K(-1)-bar u_K(-1)|_2 >= 640/9 >3.  (7.6)
```

The source makes the same obstruction algebraic in its residual bound. Its
Lemma 2.5 contains

```text
Y_2=sum_(|k|_infinity>N_1) omega_(k,0)|b_k|              (7.7)
```

and proves `Y>=Y_2` because
`||L_k^-1 beta_k||=|b_k|` (`main.tex`, lines 764--816). Hence `N_1<754`
forces `Y>=640/9`. The radii inequality (7.2), whose quadratic term is
nonnegative and has `Z_1>=0`, forces `r>Y`; the first certified scalar radius is
therefore larger than `640/9`.

This alone would **not** justify saying that an eventual endpoint radius below
3 forces `N_1>=754`: heat could make the omitted coefficient small before the
target, and a different theorem could propagate a mode-resolved enclosure. The
source-faithful CL multi-step formula, however, propagates only the scalar ball.
At lines 3054--3093 it charges the preceding radius by

```text
p_j r_j,  p_j=sup_k ||W_0 A_j(L_k^-1)_(col 0)||_1.       (7.8)
```

The required lower bound on `p_j` follows without an asymptotic compactness
claim. Freeze one next-slab center `bar V` and let `J(delta)` embed a spatial
sequence as the Chebyshev initial-data column `(delta,0,...)`. Set

```text
G=(DF(bar V))^-1 L^-1 J.                                  (7.9)
```

The source theorem has already proved `DF(bar V)` invertible when `Z_1<1`.
`G delta` is the exact linearized next-slab solution with left trace `delta`;
the trace contraction therefore gives `||G delta||_FC>=||delta||_W`. From
`||I-A DF(bar V)||<=Z_1`, with `p` and `Z_1` belonging to this same next slab,

```text
||A L^-1 J delta||
 =||A DF(bar V)G delta||
 >=(1-Z_1)||G delta||_FC
 >=(1-Z_1)||delta||_W,

p=||A L^-1 J|| >=1-Z_1.                                 (7.10)
```

The rigorous restart bound at source lines 3067--3078 has the form
`Y_bound=R+p r_old>=p r_old`, where `R>=0` collects the computable residual.
The **full** radii inequality (7.2) then implies

```text
(1-Z_1)r_new > Y_bound >=p r_old >=(1-Z_1)r_old,
```

so `r_new>r_old`. Thus the published scalar wrapping radius cannot decrease
from above `640/9` to below 3. This proof uses invertibility, exact left-trace
domination, `Z_1<1`, and the complete radii inequality; it does not infer the
claim merely from the paper's informal `A approximately I` remark.

This yields two exact, delimited implementation outcomes:

1. `N_1>=754` on the first slab **and `A_0` is represented as one fully resident
   dense-binary64 array**: Section 4's `DirectDenseCoreResourceNoGo` applies.
2. `N_1<754`: the source's `Y_2` and scalar multi-step propagation can never
   certify the desired final full-norm radius below 3.

The second branch is a no-go only for the declared source-faithful scalar-ball
propagation. An analytic heat center for omitted initial modes, a mode-resolved
endpoint enclosure, or a correlated wrapping method could evade it, but each
requires a new proof beyond the paper.

These two outcomes do not exhaust every wide-rectangle representation. At
`N_1>=754`, an implicit, streamed, factorized, or hierarchical certificate is
**UNDECIDED**, not resource-falsified. It must replace resident-entry arithmetic
with rigorous induced-norm/column, finite-tail, wall-time, and whole-process-tree
bounds.

Therefore:

```text
CL finite-fiber q=1 theorem: REVISE.
CL source scalar-ball propagation with N_1<754 for the radius-3 B56 target:
NO-GO by (7.6)--(7.10).
CL fully resident dense-binary64 A_0 with N_1>=754:
DirectDenseCoreResourceNoGo by Section 4.
CL implicit/streamed/factorized/hierarchical wide A_0: UNDECIDED; new certified
bounds required.
```

An arbitrary sparse finite set, sparse factorization, or hierarchical inverse
would require new tail/cross-column estimates. Merely changing storage format
does not make the source proof apply.

## 8. Can the exact launch delay replace the rectangle?

### 8.1 Independently reproduced support facts

Let `S_d` be all horizontal sums of exactly `d` signed nonhorizontal launch
generators. Exact set construction gave

| `d` | `|S_d|` |
| ---: | ---: |
| 1 | 40 |
| 2 | 759 |
| 3 | 8,057 |
| 4 | 54,969 |
| 5 | 261,727 |
| 6 | 933,059 |

For this generator set, direct checks showed that for `d>=2`, `S_d` already
contains the earlier word ball (opposite pairs and additional generator
relations remove the parity issue). Including five vertical grades, the `d=6`
set has 4,665,295 site-grades. A fully resident dense-binary64 one-scalar inverse
on even this set is 158.36 TiB. The geometry helps sparse storage, not that
explicit resident representation.

The same exact replay gives the following horizontal heat spectrum. Quantiles
use the explicit conventional nearest-rank rule
`x[ceil(p*n)-1]` on the sorted `n` nonzero modes in `S_d`; every entry is the
physical `Lambda_h=2197(a^2+b^2)`.

| `d` | minimum `Lambda_h` | a minimizer | median | 90th percentile | maximum |
| ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 48,268,090 | `(-147,-19)` | 193,072,360 | 1,254,970,340 | 1,254,970,340 |
| 2 | 1,028,196 | `(-12,-18)` | 626,628,340 | 2,413,404,500 | 5,019,881,360 |
| 3 | 248,261 | `(-7,-8)` | 1,120,162,420 | 3,909,715,290 | 11,294,733,060 |
| 4 | 228,488 | `(-10,-2)` | 1,643,542,745 | 5,862,830,714 | 20,079,525,440 |
| 5 | 17,576 | `(-2,2)` | 2,380,954,810 | 8,444,059,650 | 31,374,258,500 |
| 6 | 4,394 | `(-1,-1)` | 3,376,349,600 | 11,739,999,050 | 45,178,932,240 |

This is an exact diagnostic, not a coefficient bound. It reveals both sides of
the word-depth idea: most reachable modes remain extremely dissipative, but the
minimum heat barrier collapses from `48,268,090` at depth one to `4,394` at
depth six. Since a scalar tail estimate is controlled by its least dissipative
mode rather than its median, cumulative word shells already contain a low-heat
portal at depth six. The axes with the absolute lattice gap `2,197` arrive only
at depths eight and ten as tabulated below. A successful grade theorem must
therefore preserve transition delay and forcing size; a per-grade spectral
minimum alone will not close it.

Meet-in-the-middle exact membership through ten leaves gave

| target | first horizontal leaf count |
| --- | ---: |
| `(0,1)` and `(0,-1)` | 8 |
| `(1,0)` and `(-1,0)` | 10 |
| `(1,1)` and `(-1,-1)` | 6 |
| `(1,-1)` and `(-1,1)` | 8 |

For a quadratic Fourier ODE, the `n`th time derivative at zero has support in
unions of sums of at most `n+1` launch leaves: heat preserves support and the
Leibniz terms join two lower trees. Therefore absence from all smaller sumsets
rigorously prevents a coefficient before Taylor order `d-1`. Membership at
`d`, however, proves only reachability. Vertical grades, transverse components,
Leray projection, and cancellation can make the actual coefficient zero or
delay it further. No coefficient magnitude or Taylor remainder follows from
this table.

### 8.2 What the word weight proves, and what it forgets

The word weight (5.2) is a valid convolution weight. Because `G` is symmetric,

```text
|ell(h+g)-ell(h)|<=ell(g).                                (8.1)
```

Thus convolution by a center coefficient of word grade `s` shifts word grade by
at most `s`. If a center is supported in grades at most `D`, its linearization
is block-banded by word grade with bandwidth `D`. Heat and Leray are diagonal in
grade. This is real structure that rectangular cutoffs discard.

There are three important limitations:

1. `ell(0)=0`. Opposite high modes can return to horizontal zero in one
   quadratic interaction, and the output is charged weight one, not the two
   leaves used to create it. This is correct for a static convolution norm but
   forgets interaction history. The vertical/shear sector therefore needs its
   own analytic/derivative weight and cannot inherit the primitive-mode delay.
2. The inverse of a block-banded linearization is generally dense. The word
   weight makes matrix-vector products and comparison bounds sparse; it does not
   rescue either source's full dense inverse.
3. Summing all grades into one weighted scalar norm reduces the mechanism to a
   time-analytic majorant. To preserve the exact delay, the proof must retain a
   vector of grade norms and the zero pattern of transitions, not merely
   `sum eta^d x_d`.

Neither DLT nor CL preserves this delay in its published certificate. DLT's
full fundamental matrix sums repeated paths and then takes absolute column
sums. CL's `A_0` is a full finite inverse and its tail estimates collapse to
global convolution norms. A launch-word-graded proof is therefore a genuinely
new theorem design, not an optimization flag for either code.

## 9. A precise matrix-free theorem packet

This section gives an exact alternative identity. It is useful because it
isolates finite quantities that can fail without a full dense inverse.

Let `H(t)=exp(t Delta)` on `W=W_(eta,nu_v)` and let `c` be a finite,
non-feedback, time-dependent center with `c(0)=u_0`. Define its mild residual

```text
g(t)=H(t)u_0+integral_0^t H(t-s)Q(c(s),c(s)) ds-c(t).      (9.1)
```

For `e=u-c`, define

```text
(K_c e)(t)=integral_0^t H(t-s)
            [Q(c(s),e(s))+Q(e(s),c(s))] ds,               (9.2)

B(e,f)(t)=integral_0^t H(t-s)Q(e(s),f(s)) ds.             (9.3)
```

Then the exact error equation is

```text
(I-K_c)e=g+B(e,e).                                        (9.4)
```

No energy cancellation or autonomous semigroup assumption is inserted here.
All transient linearized growth is in the Volterra resolvent `(I-K_c)^-1`.

From (3.2) and (6.4), on a slab of length `h`,

```text
||B(e,f)||_C(W) <= beta_h ||e||_C(W)||f||_C(W),
beta_h=sqrt(2h/e).                                        (9.5)
```

If `C_c=sup_t||c(t)||_W` and `M=sqrt(2/e) C_c`, the weakly singular Volterra
kernel gives for every `n>=0`

```text
||K_c^n|| <= [M Gamma(1/2) sqrt(h)]^n/Gamma(n/2+1).        (9.6)
```

This is the exact simplex integral for `n` convolutions of `t^-1/2`. Hence

```text
R_c=sum_(n>=0)[M Gamma(1/2)sqrt(h)]^n/Gamma(n/2+1)         (9.7)
```

is finite for every finite `C_c,h` and bounds the resolvent. Unlike a condition
`||K_c||<1`, this does not assume away transient amplification. It may be far
too large numerically; if so, it fails honestly.

If interval arithmetic certifies `||g||<=rho`, put

```text
Y=R_c rho,                 Z=R_c beta_h.                   (9.8)
```

For any declared radius `r` satisfying

```text
Y+Zr^2 <= r,               2Zr<1,                         (9.9)
```

the map `(I-K_c)^-1[g+B(e,e)]` is a contraction on the closed radius-`r`
ball. It proves a unique mild solution on the slab with `||u-c||<=r`.
Choosing `eta>1,nu_v>1` gives the positive-time analytic regularity required by
B95. At the final slab, additionally require `r<3`, or use sharper separate
trace radii.

The scalar `R_c` in (9.7) will probably be destroyed by the large B56 center
norm. The nontrivial proposed refinement is to partition by word grade and
replace `M` by a nonnegative block kernel `M_(d,r)(t,s)` computed from the
center's grade norms. Equation (8.1) makes this comparison matrix banded. Its
Volterra resolvent can be enclosed by interval ODE/quadrature on the small grade
index, while individual spatial convolutions remain sparse/FFT-based. The
resulting obligations remain finite:

1. outward interval Chebyshev coefficients of the fixed center `c` on each
   slab, with exact B56 left endpoint;
2. a rigorous FFT/sparse enclosure of every coefficient of (9.1) in the finite
   word core and an analytic bound for the complement;
3. exact center grade-to-grade convolution norms and a vertical-tail bound;
4. an interval enclosure of the positive grade comparison resolvent;
5. `rho`, `Y`, `Z`, and a strict (possibly vector) radii inequality;
6. exact slab endpoint conversion (5.6)--(5.7);
7. outward endpoint `A/D/R` traces, or the single strict bound (5.9).

This is a falsifiable theorem packet. What is new is item 4 together with the
word-grade tail closure. The algebra (3.1), heat bound (6.4), and endpoint
conversion (5.8) are already exact.

## 10. Missing algorithms and constants by route

### DLT revision obligations

- State and prove the signed complex finite-fiber `q=1` version of the
  derivative-lost sequence spaces, solution-map theorem, local-inclusion
  theorem, and multi-step theorem.
- Replace scalar multiplication `Q` by the physical matrix multipliers `P_K`
  and prove block operator-norm formulas using Euclidean fibers.
- Prove the arbitrary Gamma-coordinate weight/tail version if (5.2) is used;
  the source weight is coordinate-geometric, not a launch word metric.
- Before any trajectory launch, compute the slabwise envelope (6.11), the
  ready-made source constant (6.9), and the exact center norm. Reject a one-slab
  T35/T4 run by (6.10); an adaptive schedule must freeze its maximum allowed
  `Theta_DLT`, step count, memory, and wall-time budget in advance.
- Supply every slab's `W_m,1`, tail single/double integrals, off-diagonal
  coupling constants, and strict `kappa>0`.
- Keep the dense `Phi/Psi` projection genuinely small and independent of the
  sparse/FFT numerical-center cutoff. A new sparse/positive block resolvent is
  needed only if the low core required by the computed coupling gate is itself
  too large.
- Do not substitute a dissipative tail estimate at `M=100000`: B113 is an exact
  counterexample. Either retain a transient-growth evolution bound or certify a
  new signed/skew-aware bound at a different cutoff.

### CL revision obligations

- State and prove the finite-dimensional Euclidean-fiber analogue of
  Assumptions L/Q, compactness, the `C_0/C_1/C_A0` column estimates, injectivity,
  `Y/Z_1/Z_2`, regularity, and multi-step error propagation.
- Represent the NSE nonlinearity as a finite sum of products followed by the
  matrix output multipliers `-iP_K kappa_j`, with (3.1) as the controlling
  constant.
- Generate and lock the interval `C_0,C_1` table on `0<=mu<=3000`; the constant
  15.71 applies only above that range.
- Generalize the rectangular polynomial/geometric weight to (5.2), or use a
  source-native weight and add a separate certified endpoint-`D` norm.
- Replace dense `A_0` and its column-by-column bounds. A sparse numerical solve
  without a certified induced norm is not a proof.

### Shared numerical obligations

- interval FFT or exact sparse convolution with strict dealiasing and the
  physical `kappa(K)` Leray projector;
- directed rounding for Chebyshev transforms, heat factors, residuals, norms,
  and every maximum/sum;
- a complete infinite Fourier tail, including vertical grades outside the
  current five-grade center;
- deterministic Hermitian/mean/divergence checks at every conversion boundary;
- a process-tree resource ledger and a no-swap policy consistent with the
  actual validator, not only the floating center solver.

## 11. Resource and runtime assessment on this host

The permanent B88 result shows that a large transformed FFT kernel is feasible:
the `2304 x 2304 x 24` grid used 10.608 GiB peak RSS and 22.48 seconds for one
nonlinear evaluation, with relative retained error `1.55e-15` against the exact
reference (`b88...report.md`, lines 26--82, 117--152, and 172--199). This proves
that sparse/FFT operator actions are plausible. It proves nothing about an
interval time integrator or a finite inverse.

At that observed rate, hundreds or thousands of nonlinear/residual evaluations
are hours, before interval overhead. The 32 cores and roughly 128 GB RAM help
with independent slabs, FFTs, and low-core columns, but cannot change quadratic
dense storage. A single pass through a five-grade full-launch scalar dense
matrix would move about a petabyte; factorization or inversion is substantially
worse. This kills the declared fully resident explicit CL array at full width,
not the mathematical rectangle itself, an implicit/streamed representation, or
a DLT low core with `m << N`.

Word balls improve finite state storage but not dense inversion. With five
grades, the exact word sets give approximately:

| max word depth | site-grades | fully resident one-scalar dense-binary64 matrix |
| ---: | ---: | ---: |
| 3 | 40,285 | 0.0118 TiB |
| 4 | 274,845 | 0.5496 TiB |
| 5 | 1,308,635 | 12.4603 TiB |
| 6 | 4,665,295 | 158.3611 TiB |

The state vectors and sparse generator-shift edges at depths 3--6 can fit in
memory; their inverses cannot. Primitive horizontal modes require reachability
depths 8 or 10, so no claim is made that a depth-6 finite core is sufficient.

## 12. Implementation recommendation and predeclared outcomes

Do **not** launch a fully resident dense-binary64 CL `A_0`, or a DLT fundamental
matrix with the same representation and `m=N`, at B127 scale. Run (4.2) first
and record `DirectDenseCoreResourceNoGo` for those designs. A streamed,
factorized, hierarchical, or implicit CL design must first freeze and prove
induced-norm/column, tail, runtime, and process-tree memory bounds; this audit
does not preflight it. For DLT with `m << N`, first run the scalar tail preflight
(6.7)--(6.12) and compute a frozen adaptive schedule. The ready-made one-slab
DLT constants are already rejected by (6.10).

The recommended next implementation is a deliberately small comparison of two
scalar preflights, not the B127 full validator:

1. For DLT, use the exact B56 heat/first-Picard center norm to evaluate (6.11)
   on an adaptively proposed initial-layer schedule, together with the source
   single/double tail integrals. Stop if the frozen step-count/wall-time budget
   or any `kappa` gate fails.
2. In parallel as a theorem-design fallback, run the word-grade Volterra
   preflight below.
3. Freeze `G`, the exact word sets through depth 3, five vertical grades, one
   short slab, and the physical heat eigenvalues.
4. Use a scalar output-derivative convolution with the same absolute bilinear
   bound (3.1). This tests the grade/tail certificate without claiming it models
   Leray cancellations.
5. Construct no spatial inverse. Certify a grade comparison resolvent and the
   scalar inequalities (9.8)--(9.9) with interval arithmetic.
6. Freeze three outcomes before running:
   - `GradeCertificatePass`: all tail, resolvent, and radii inequalities are
     strict within a declared memory/time ledger;
   - `AnalyticGateFailure`: a tail or radii inequality is non-strict;
   - `ResourceGateFailure`: the declared sparse state/edge/time ledger is
     exceeded.
7. Only after `GradeCertificatePass`, add Euclidean transverse fibers and the
   physical Leray multiplier on the same tiny core. Only after that passes
   should the word depth and vertical tail be enlarged.

A failure of either scalar preflight does not disprove all rigorous integration;
it falsifies the declared absolute-tail or grade-majorant implementation. The
exact dense scalar preflight (4.2), by contrast, rigorously falsifies CL's wide
fully resident dense-binary64 `A_0` implementation and every other
full-launch finite inverse using that explicit resident-entry model. It does not
falsify the wide source rectangle under an implicit/streamed/factorized/
hierarchical representation. CL's small-rectangle alternative is separately
falsified for the declared scalar radius target by (7.7)--(7.10). Neither result
falsifies DLT's small-core architecture.

## 13. Strict truth boundary

Proved in this audit:

- the exact vector coefficient bilinear bound (3.1)--(3.3);
- the exact first-order heat smoothing constants (6.3)--(6.5);
- the rational launch-norm lower bound (6.7), the DLT simple-tail lower bounds
  (6.10), and the retained-damping scalar maximum (6.11)--(6.12);
- the exact endpoint trace domination (5.8) and the implication
  `||u(T*)-c(T*)||_W<3` to a preferred B106 error box;
- the full-Gamma subgroup witnesses, the coordinate-invariant rectangular
  half-width lower bound 754, the narrow-rectangle scalar-wrapping obstruction
  (7.5)--(7.10), and the dense-memory lower bounds for fully resident
  full-launch dense-binary64 cores;
- convolution submultiplicativity and completeness of the launch-word/vertical
  Wiener space;
- the exact word-sum reachability and horizontal heat-spectrum tables through
  depth six, the primitive depths through ten, and their limited Taylor-support
  interpretation;
- the Volterra identity (9.4), iterate bound (9.6), and conditional contraction
  criterion (9.9).

Not proved:

- any interval residual `rho`, finite/tail evolution bound, grade resolvent, or
  radii inequality for the B56 center;
- that any adaptive DLT schedule passes its coupling and local-inclusion gates;
- existence of the exact B56 solution through `T35` or `T4` by a new validator;
- the strict endpoint norm (5.9), any complete B95 entry, or global continuation
  of B56;
- that word reachability produces a nonzero NSE coefficient or controls its
  magnitude;
- feasibility of the proposed grade-resolved algorithm beyond the declared
  scalar preflight;
- feasibility or infeasibility of a streamed, factorized, hierarchical, or
  implicit CL wide-rectangle certificate;
- any statement for arbitrary periodic data, any blowup/singularity result, or
  any Clay Millennium problem conclusion.

The current evidence selects a research direction; it does not certify a
trajectory and does not solve Navier--Stokes.
