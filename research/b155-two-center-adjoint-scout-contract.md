# B155 two-center target-adjoint scout contract

Date: 2026-08-30
Status: hostile-audited revision; 16-step pilot open
Scope: deterministic floating reconnaissance comparing the 680-mode `F1+`
projected center with the sealed B122 `p+b` center under one physical target
functional, plus a resource stop for the optional shear-amplitude scout; no
interval trajectory, adjoint-tail theorem, endpoint, or regularity claim

## Recommendation

Prioritize the sealed B122 `p+b` center. Retain the 680-mode projected center
as a cheap control and possible early representation stop.

The reason is structural. The projected state has only 680 modes, but the
full target adjoint does not remain on those modes. Its safe structural
ancestry expands from two terminal modes to 136,181 modes at depth two and
3,608,553 at depth three. B122 costs more per step, but its center occupies
only vertical grades `0,+/-1,+/-2`; its defect occupies `-4,...,4`; and its
adjoint is a structured stack of two-dimensional Fourier planes. B122 also
absorbs the planar pair responsible for approximately 74.37 percent of the
artificial B154 `Y1` endpoint energy.

The optional third route would expand the full solution in the initial shear
amplitude. It is attractive because it treats every nonlinear shear order by
triangular equations about the global 2D3C base `p`, rather than freezing a
linearization about `p+b`. It remains mathematically open, but its former
degree-20 full-grid scout is a representation stop under the present 80 GiB
envelope. It may be evaluated at the physical amplitude only after a feasible
storage design and a rigorous uniform radius of convergence strictly greater
than one are proved.

## Evidence and truth labels

- `ExactReplayUnsealed` denotes exact combinatorial or rational replay whose
  bytes are recorded here but are not sealed by a B155 executable.
- `FloatingScout` denotes a convergence and route-selection diagnostic with
  no outward rounding or continuum-tail truth effect.
- `RepresentationStop` rejects only the declared finite truncation or proof
  architecture.
- `IntervalPromotionCandidate` means the floating packet has enough margin
  to justify a separate outward validator. It is not a theorem status.
- `OpenGeneratingFunctionRoute` denotes the optional shear-amplitude series;
  neither its convergence at one nor any endpoint consequence is asserted.

## 1. Frozen conventions and source candidates

Retain

```text
u_t=-Lambda u+Q(u,u),       (Lambda u)_k=|k|^2 u_k,
T4=1/2500000,
k0=(-338,1690,0),
X*=150406478727049/250000000
  =601625.914908196.
```

The convolution is the complete symmetric B144 rotational form with both
ordered interactions, exact curl, exact Leray projection, Gaussian-rational
source coefficients, coefficient-sum Parseval, and complete Hermitian
support. No half-lattice or torus-volume factor is inserted.

The current design inputs are:

| artifact | current SHA-256 |
| --- | --- |
| `research/b154-nonautonomous-affine-response-preflight.md` | `18dc7cbce8045c19b2b04f0ec146e49c7135e094bc8fc3515c5b2612dd036490` |
| `research/b153-jet-closed-heat-corrector-preflight.md` | `7edcaf7992b6c47cf9c0332dd8a760126095fb8b09bccf6e7a17071b24f747a2` |
| `proofs/b122-2d3c-linearized-shear-recenter.md` | `37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82` |
| `proofs/b151-off-ladder-fock-obstruction.md` | `4e0411ba0704a7efdf0f0bd10bca612a4befe18d2c6dad5f52e605e9429ad6a6` |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `src/ns_persistence/certification/reachable_fock_jet_boundary.py` | `46106fa4b2fffa7a54331d5e9960a7b38d45859d8edf74fd9476f855a38b6dd3` |

These hashes are provenance for this open contract, not a complete executable
lock set. A runner must freeze its own source, environment, compiled kernels,
complete transitive inputs, and this contract before allocating large arrays.

## 2. One common physical target

Use one terminal covector for every route. Since

```text
|k0|^2=2970344,
P_k0 e_x=(25/26,5/26,0),
```

define

```text
g_k0=(-25i/52,-5i/52,0),
g_-k0=conj(g_k0),
g_k=0 otherwise.                                         (1)
```

With both Hermitian modes included, the real pairing satisfies exactly

```text
[g,u(T4)]_R=-Im u_(k0,x)(T4).                            (2)
```

This fixes the sign, the Leray projection, and the factor two before either
route is run.

For a center `c`, put

```text
v=u-c,
v'=L_c(t)v+d_c+Q(v,v),
L_c(t)w=-Lambda w+Q(c,w)+Q(w,c),                         (3)

-psi_c'=L_c(t)^*psi_c,
psi_c(T4)=g.                                              (4)
```

The common target identity is

```text
-Im u_(k0,x)(T4)
=[g,c(T4)]_R
 +integral_0^T4 [psi_c,d_c]_R dt
 +integral_0^T4 [psi_c,Q(v,v)]_R dt.                    (5)
```

The scout owns only the center and affine terms in (5), plus a numerical
second-response diagnostic. It does not own the last integral.

### 2.1 Frozen diagnostic norms

All active routes use the following full-Hermitian coefficient norms, with
`|k|^2=k_1^2+k_2^2+k_3^2` and Euclidean component magnitude:

```text
||f||_L2^2 =sum_k |f_k|_2^2,
||f||_H1^2 =sum_k |k|^2 |f_k|_2^2,
||f||_H2^2 =sum_k |k|^4 |f_k|_2^2,
||f||_H-1^2=sum_k |f_k|_2^2/(1+|k|^2),
A1(f)      =sum_k (1+|k|)|f_k|_2,
||f||_Y1^2 =sum_k (1+|k_3|)^2(1+|k|^2)|f_k|_2^2.       (5a)
```

`H1` and `H2` are homogeneous seminorms. `H-1` and `Y1` are inhomogeneous so
the zero-mode formula is defined, although every accepted state must have zero
mean. The symbol `W` is not used: earlier packets assign it incompatible
weighted and unweighted Wiener meanings. Any revived amplitude-series theorem
must name and prove its own Banach-algebra norm before generating data.

## 3. Route A: 680-mode projected center

### 3.1 State and exact support

Let

```text
F=F1+,
P=P_F,
c_F'=-Lambda c_F+P Q(c_F,c_F),       c_F(0)=U0,
d_F=(I-P)Q(c_F,c_F).                                  (6)
```

The current `ExactReplayUnsealed` structural census is

```text
|F|=680,
ordered F x F -> F incidences=35682,
structural support of Q(F,F)=79253,
structural off-center support=78573,
min_(k in F)|k|^2=1,
max_(k in F)|k|^2=2431226564.                            (7)
```

The structural support counts ignore polarization cancellations and are safe
supersets. The runner must reconstruct the exact active convolution and defect
rows rather than trusting (7).

Store all Hermitian modes explicitly as three complex long-double components.
Use direct sparse convolution. There is no FFT aliasing in this route; every
output is projected explicitly either into `F` or into the declared defect
ledger.

### 3.2 Infinite target ancestry

The full adjoint generated by a finite center still has infinite Fourier
support. Starting from

```text
A0={+/-k0},
```

define the safe word supports

```text
A_(j+1)=A_j union {q-p:q in A_j, p in F}.                (8)
```

Current exact set replay gives

| depth | support count |
| ---: | ---: |
| 0 | 2 |
| 1 | 1,285 |
| 2 | 136,181 |
| 3 | 3,608,553 |

The depth-two compression has 24,750,210 retained `(adjoint mode, center
mode)` edges. These values are `ExactReplayUnsealed`; a future certificate
must digest each support and edge ledger.

The scout runs `A1` without pruning and `A2` with exactly three frozen relative
pruning thresholds

```text
2^-70, 2^-80, 2^-90.
```

For a threshold `theta`, pruning occurs only after each accepted backward
ETDRK2 step, never inside a stage. Partition the explicit support into
Hermitian pairs and set both members of a pair to zero exactly when

```text
pair_l2 <= theta max_pair pair_l2.                       (8a)
```

Here `pair_l2` is the Euclidean norm of all six complex components in the
`+/-k` pair, and `max_pair` is recomputed from the unpruned accepted state at
that time boundary. If `max_pair=0`, no pair is pruned. The terminal state is
never pruned. Canonical pair representatives are lexicographically positive;
zeroing is pairwise and preserves Hermitian symmetry.

The structural sets in (8) include `k=0`, so their published counts remain
unchanged. The mean-zero adjoint state does not treat that row as a Hermitian
pair: `psi_0` is clamped to exact zero before and after every stage and every
accepted step, is excluded from `max_pair` and pair pruning, and is serialized
as a distinguished zero singleton in support/field digests. Any nonzero
computed value at that row is an invariant failure rather than a prunable
coefficient.

Pruning is a floating diagnostic only. A theorem must replace it by a
heat-weighted Dyson or word-shell tail estimate. Do not allocate `A3` unless
an analytic prepass proves its resource need and feasibility.

### 3.3 Projected run matrix

Use cancellation-safe ETDRK2 with fixed rational step counts:

| run | adjoint support | time steps | precision | purpose |
| --- | --- | ---: | --- | --- |
| `PF-1` | `A1` | 2,000 | complex long double | baseline |
| `PF-2` | `A1` | 4,000 | complex long double | time refinement |
| `PF-3` | `A1` | 8,000 | complex long double | observed order |
| `PF-4a/b/c` | `A2` | 4,000 | complex long double | `theta=2^-70,2^-80,2^-90` |
| `PF-4d` | `A2` | 4,000 | complex long double | `2^-90`, outer layer clamped |
| `PF-5` | `A2` | 2,000 | complex long double | `2^-90`, coarse time row |
| `PF-6` | `A2` | 8,000 | complex long double | `2^-90`, fine time row |

The center path is small enough to retain every accepted state. Adjoint
geometry is applied matrix-free; do not materialize dense mode matrices.

### 3.4 Projected representation stop

Set

```text
Delta_word=|J_affine(A2,theta=2^-90)-J_affine(A1)|,
Delta_prune=max pairwise A2 pruning difference,
B_boundary=|J_affine(A2,theta=2^-90)
             -J_affine(A2,theta=2^-90,A2\A1 clamped)|.
```

The clamped run uses the same accepted-step pruning rule and zeros every mode
in `A2\A1` after each accepted reverse step. `B_boundary` is only an
executable boundary-layer dependence proxy. It is not an omitted-edge bound
and has no continuum-tail truth effect.

If

```text
max(Delta_word,Delta_prune,B_boundary)>X*/128,            (9)
```

mark the declared depth-two architecture `RepresentationStop`. Equation (9)
is not a no-go for the full projected-center adjoint.

## 4. Route B: sealed B122 triangular center

### 4.1 Center equations and transformed lattice

Use the exact B122 split

```text
U0=P0+S0,

p_t=-Lambda p+Q(p,p),       p(0)=P0,
b_t=-Lambda b+Q(p,b)+Q(b,p),       b(0)=S0,
c_122=p+b,
d_122=Q(b,b).                                             (10)
```

The center occupies grades

```text
p: 0,
b: -2,-1,1,2,
d_122: -4,...,4.
```

Use the B95/B122 horizontal coordinates

```text
k_h(a,b)=a(-46,9)+b(9,46).
```

The exact relevant coordinates are

```text
k0=(14,34,0),
(-13182,0,0)=(276,-54,0).                                (11)
```

The B56 launch has maximum horizontal coordinate magnitude `754`. A strict
dealiased grid therefore requires `N>2262`; a smaller grid does not contain
the source datum.

### 4.2 Horizontal and vertical truncations

Run grids sequentially:

```text
coarse: N=2304,       3|a|<2304 and 3|b|<2304,
fine:   N=3072,       3|a|<3072 and 3|b|<3072.            (12)
```

The mask is applied to the inputs, every nonlinear output, every ETD stage,
and every accepted state. Modes outside it are exact binary positive zero.
No amplitude threshold defines spatial support.

Store

```text
p_hat[j,a,b],          grade 0,
b1_hat[j,a,b],         grade +1,
b2_hat[j,a,b],         grade +2,
```

and reconstruct negative shear grades by Hermitian conjugacy.

The affine and adjoint fields have unbounded vertical support even though the
center does not. Run

```text
|n|<=M,       M=4, then 6, optionally 8.                 (13)
```

`M=4` owns every direct defect grade but not paths that leave and return.
Only refinement or a theorem can control those paths.

### 4.3 B122 run matrix

| run | horizontal grid | adjoint grade | time steps | purpose |
| --- | ---: | ---: | ---: | --- |
| `B122-1` | 2304 | 4 | 2,000 | smallest complete source-grade run |
| `B122-2` | 2304 | 4 | 4,000 | time refinement |
| `B122-3` | 2304 | 6 | 4,000 | vertical return check |
| `B122-4a` | 3072 | 6 | 2,000 | fine-grid coarse time row |
| `B122-4b` | 3072 | 6 | 4,000 | spatial refinement |
| `B122-4c` | 3072 | 6 | 8,000 | fine-grid fine time row |
| `B122-5` | 3072 | 8 | 4,000 | vertical boundary refinement |

Execute rows in order and stop at the first declared failure. The fine or
`M=8` runs are not automatic resource commitments.

### 4.4 Reusable and retired machinery

Reuse from the retired B123 contract only the mathematical kernel identities,
then freeze the previously missing array map here:

- rotational FFT kernels and exact launch oracles;
- `scipy.fft` with `norm="forward"` and explicit worker count;
- strict componentwise mask;
- deterministic reductions and resource sampling.

For an even horizontal grid `N`, signed transformed coordinates range over
`-N/2,...,N/2-1`, axes are `(a,b)`, and

```text
i=a mod N,       j=b mod N.
```

Coefficient to physical uses
`scipy.fft.ifftn(...,axes=(0,1),norm="forward")`, whose exponential has the
positive sign. Physical to coefficient uses the matching `fftn` call and
negative sign. Apply `i k` for Fourier differentiation. Apply the strict
`3|a|<N,3|b|<N` mask before every inverse transform and after every forward
transform. Canonical digest and reduction traversal is lexicographic in
`(grade,a,b,component)` over signed logical coordinates, not wrapped indices.

Do not reuse B123's retired outcome, stale provenance, or incomplete payload
lifecycle as authority. The B155 runner needs a new schema and source locks.

## 5. Optional route C: shear-amplitude generating function

Mathematical status: `OpenGeneratingFunctionRoute`
Executable status: `RepresentationStop`

### 5.1 Exact coefficient recurrence

Introduce the amplitude family

```text
U0(epsilon)=P0+epsilon S0.                               (14)
```

Formally expand the corresponding solution as

```text
u(epsilon,t)=p(t)+sum_(n>=1) epsilon^n u_n(t).           (15)
```

Substitution into the complete Navier--Stokes equation gives the triangular
recurrence

```text
p'=-Lambda p+Q(p,p),                   p(0)=P0,

u_1'=L_p(t)u_1,                        u_1(0)=S0,

u_n'=L_p(t)u_n
     +sum_(j=1)^(n-1) Q(u_j,u_(n-j)),  u_n(0)=0,
                                             n>=2,       (16)

L_p(t)w=-Lambda w+Q(p,w)+Q(w,p).
```

Thus

```text
u_1=b,
u_2 is driven by Q(b,b).
```

Every higher coefficient solves a linear nonautonomous equation about the
same global 2D3C base `p`; lower coefficients supply its source. At order
`n`, vertical support is contained in `|k_3|<=2n`, but horizontal support is
not finite for positive time.

If (15) converges at `epsilon=1` in a strong mild-solution space, it constructs
the complete physical solution rather than a correction linearized about
`p+b`. This is exactly why its convergence requirement is load-bearing.

### 5.2 Degree-20 full-grid representation stop

The former instruction to evolve (16) sequentially through degrees 12--20 is
not executable as written. Every order depends on the time histories of lower
orders. On the smallest legal `N=2304` grid, dense Hermitian storage through
degree 20 requires at least 1,317 complex component planes, or 104.18 GiB,
before ETD stages, FFT workspaces, checkpoints, and the planar center. At
`N=3072` the same lower bound is 185.20 GiB. Both exceed the 80 GiB process
gate, and the 24 GiB disk gate cannot hold the displaced histories.

Route C therefore emits `RepresentationStop` before allocating degree arrays.
This rejects only the dense full-grid degree-20 implementation, not analyticity
of the exact amplitude family. Revival requires a separate reviewed contract
that freezes all of the following before any run:

1. a compressed or recomputed representation of every lower-degree time
   history needed by (16);
2. a measured PSS, workspace, checkpoint, and disk bound below the common host
   gates;
3. one named Banach norm and source norm with a proved bilinear estimate;
4. accepted/stage-time reconstruction rules, so a finite checkpoint maximum is
   never labelled `sup_(s<=t)`; and
5. grid, time, degree, and vertical refinements that are fixed before data are
   inspected.

Target coefficients or low-degree root estimates may still be computed as
exploratory algebra, but they have no route status and cannot pass a radius
gate.

### 5.3 Rigorous radius gate

No finite list of root estimates proves convergence at one. Promotion
requires a Banach algebra `X`, an inhomogeneous source space `Y`, and a
certified nonautonomous solution operator `S_p:Y->X` for

```text
w'=L_p(t)w+f,       w(0)=0.                              (20)
```

A sufficient tail certificate fixes rational data

```text
rho>1,
0<q<1,
N0>=1,
M>0,
```

and proves, with directed arithmetic,

```text
sup_(0<=t<=T4)||u_n(t)||_X <= M rho^(-n)
                                      for every n>=N0,   (21)
```

or the stronger geometric induction

```text
rho^n sup_t||u_n(t)||_X <= M q^(n-N0).                   (22)
```

The induction must close under the complete recurrence

```text
u_n=S_p[sum_(j=1)^(n-1)Q(u_j,u_(n-j))]                  (23)
```

using the exact convolution constant and a certified `S_p` norm. It must own
the finite computed prefix, every degree beyond it, horizontal and vertical
tails, time reconstruction, and rounding.

At `epsilon=1`, (21) gives the explicit full-state tail

```text
sum_(n>N)||u_n||_X
<=M rho^(-(N+1))/(1-rho^(-1)),                          (24)
```

while (22) gives the corresponding `q`-geometric bound. Require strict
integer cross-multiplication for

```text
rho>1                                                        (25)
```

and for the complete endpoint budget after inserting (24). A Decimal root
estimate, Pade pole, Domb--Sykes intercept, or target-only coefficient decay
cannot replace (21)--(25).

This route is optional. It is not a theorem, does not presently construct a
solution at `epsilon=1`, and does not supersede the two-center adjoint scout.

## 6. Integrator and discrete adjoint

For a heat rate `lambda` and fixed step `h`, use

```text
E=exp(-lambda h),
Phi1=(1-E)/lambda,
Phi2=(E-1+lambda h)/(lambda^2 h),

a=E z+Phi1 N(z),
ETD2_h(z)=a+Phi2[N(a)-N(z)].                             (26)
```

At `lambda=0`, set `Phi1=h` and `Phi2=h/2`. For
`x=lambda*h<=1/8`, the runner must use exactly the 25 terms `m=0,...,24` of

```text
Phi1=h sum_m (-1)^m x^m/(m+1)!,
Phi2=h sum_m (-1)^m x^m/(m+2)!.                         (26a)
```

Generate terms by `t_(m+1)=-t_m*x/(m+2)` for `Phi1` and
`t_(m+1)=-t_m*x/(m+3)` for `Phi2`, starting at `1` and `1/2` respectively.
For `x>1/8`, use `-expm1(-x)` for the `Phi1` numerator and
`expm1(-x)+x` for the `Phi2` numerator. No alternative branch or inherited
B123 series is permitted. A branch-selection failure, nonfinite stage,
invariant failure, or nonzero masked coefficient aborts the current route.

The time grid is fixed before each run. Adaptive paths are avoided so that
refinement and reverse replay use one exact rational schedule.

For the affine response

```text
y_c'=L_c(t)y_c+d_c,       y_c(0)=0,                     (27)
```

hand-transpose the accepted finite ETDRK2 affine map and propagate its
discrete adjoint backward. Accumulate each source contribution during that
reverse pass. This supplies the finite-arithmetic identity

```text
[g,y_c(T4)]_R=J_affine_discrete                           (28)
```

up to deterministic rounding.

Independently evaluate the continuum-form signed quadrature under time
refinement. Agreement among the forward affine response, the discrete
transpose, and refined quadrature is a mandatory sign/factor gate; discrete
duality alone is not a continuum error bound.

## 7. Checkpointing and deterministic reductions

The projected center may retain every time state. B122 cannot. Use
checkpoint/recompute:

- write a frozen number of center block-boundary states to disk;
- keep four to eight in-memory checkpoints;
- recompute forward stages deterministically during the reverse adjoint;
- use a binomial or Revolve-style fixed schedule;
- digest each recomputed block and require byte-identical endpoints.

Do not store every B122 time state and do not allow a checkpoint count chosen
after measuring memory.

All scalar reductions use fixed lexicographic chunks, pairwise summation
within each chunk, and pairwise summation of chunk totals on one thread.
Worker-dependent FFT reductions are not evidence.

## 8. Mandatory signed and norm ledger

For both center routes record

```text
J_center=[g,c(T4)]_R,
J_affine=integral_0^T4 [psi_c,d_c]_R dt,
J_forward=[g,y_c(T4)]_R,
J_duality=J_forward-J_affine.                            (29)
```

After the affine run is stable, optionally solve

```text
z2'=L_c(t)z2+Q(y_c,y_c),       z2(0)=0                  (30)
```

and record

```text
J_second=[g,z2(T4)]_R
        =integral_0^T4 [psi_c,Q(y_c,y_c)]_R dt.          (31)
```

`J_second` is a first nonlinear response, not a bound on the complete last
term of (5).

At every checkpoint record

```text
||c||_2, ||c||_H1, ||c||_H2, A1(c),
||d_c||_H-1, ||d_c||_2, ||d_c||_Y1,
||psi_c||_2, ||psi_c||_H1, A1(psi_c),
||y_c||_2, ||y_c||_H1,
center, affine, and adjoint numerical residual norms,
adjoint truncation-boundary flux,
Hermitian, transversality, zero-mode, mask, and energy defects. (32)
```

Record `L1_t` and `L2_t` integrals of every residual norm. For B122, also
record common-region differences, fine-annulus mass, vertical boundary mass,
and every one of the 16 ordered grade-pair contributions to `J_affine`. For
the projected route, decompose `J_affine` by word depth, output heat-rate
band, and defect mode.

Route C emits its resource stop before this ledger. A later revived contract
must define a new degree ledger rather than inheriting unstated `W` norms.

## 9. Floating refinement gates

For the fixed active set

```text
S_active={J_center,J_affine,J_forward,J_center+J_affine}
         union {J_second if the optional solve is run}
```

record successive time differences

```text
Delta_h(J)=|J_h-J_(h/2)|.
```

ETDRK2 must reach the asymptotic screen

```text
Delta_(h/2)(J)<=0.35 Delta_h(J) for every J in S_active. (33)
```

After all required runs, define the primitive floating deltas

```text
delta_time=max_(J in S_active) Delta_h(J) on the final two time grids,
delta_space=0 exactly for direct-sparse Route A,
delta_space=max_(J in S_active) |J_fine-J_coarse| on common rows for Route B,
delta_trunc=max(Delta_word,Delta_prune) for Route A,
delta_trunc=max_(J in S_active)|J_M6-J_M4| for Route B,
delta_boundary=B_boundary for Route A,
delta_boundary=max_(J in S_active)|J_M8-J_M6| for Route B,
delta_duality=|J_forward-J_affine|,
E_observed=delta_time+delta_space+delta_trunc
           +delta_boundary+delta_duality.               (34)
```

Route B cannot emit `IntervalPromotionCandidate` without the `M=8` row needed
to define `delta_boundary`. A route is eligible for interval promotion only if

```text
delta_time,delta_space,delta_trunc,
delta_boundary,delta_duality          <X*/128 each,
E_observed                            <X*/32.              (34a)
```

For B122, retain the B123 floating annulus screens

```text
L2: 2^-18,
H1: 2^-16,
A1: 2^-14,
Y1 source norm: 2^-14.                                   (35)
```

These are screening thresholds, not continuum enclosures.

The suggested route-selection margin is

```text
J_center+J_affine+E_observed <X*/2,
|J_second|<X*/8,                                         (36)
```

The left side is a route-selection score, not a directed or outward upper
bound. Failure of (36) is
`NumericallyAdverse`, not a theorem no-go, because the complete nonlinear
term in (5) can still cancel.

## 10. Exact interval-promotion gate

A later outward certificate must produce rational directed quantities
satisfying

```text
U_center
+U_affine
+U_nonlinear
+E_time
+E_space
+E_adjoint_tail
+E_rounding
<150406478727049/250000000.                              (37)
```

Recommended allocations are

```text
U_center+U_affine <X*/2,
U_nonlinear       <X*/4,

E_time,E_space,E_adjoint_tail,E_rounding <X*/128 each.  (38)
```

The central values in (37) preserve their directed signs. Each error term is
nonnegative and outward.

For the projected route, `E_adjoint_tail` must be a heat-weighted
Dyson/word-shell theorem. Pruning agreement is insufficient.

For B122, `E_adjoint_tail` and `E_space` must include

- the horizontal center and adjoint tails;
- vertical `n^2` heat decay beyond `M`;
- every return path from an omitted grade;
- interval time reconstruction and quadrature;
- the full convolution residual outside the FFT box.

For a later revived homotopy route, replace `U_nonlinear` by the complete
coefficient tail from (24), and retain every spatial, temporal, and rounding
error. Its
additional nonnegotiable gate is the exact strict inequality `rho>1` in (25).

Only strict integer cross-multiplication of (37) promotes an endpoint result.
A rigorous adverse conclusion requires a lower bound after subtracting the
maximum allowed nonlinear cancellation. A stable floating overshoot does not
supply that lower bound.

## 11. Strong-existence and weak-solution boundary

This scout never integrates the unknown three-dimensional solution.

- `c_F` is a global finite-dimensional Galerkin trajectory.
- The exact B122 `p` is a global smooth 2D3C solution.
- B122 `b` is a finite-interval linear parabolic response to `p`.
- The center adjoints depend only on these prescribed centers.
- Global Leray--Hopf solutions exist, and a finite Fourier coefficient is a
  legitimate weakly continuous observable.

The continuum version of (5) still requires a finite-cylinder transposition
proof, an integrable domination for the actual nonlinear pairing, and a
vanishing boundary passage. The scout supplies none of those facts.

B138's exact strong slab through `10^-12` may anchor a later proof, but it may
not be extrapolated to `T4`. If a nonlinear correction tube is used to prove
strong existence, its estimates must be Galerkin-uniform and weak-safe;
smoothness through `T4` must be the conclusion rather than an input.

Any revived homotopy route has the same boundary. A rigorous series satisfying
(21)--(25) in a strong mild-solution Banach space would itself construct the
solution at `epsilon=1`. Assuming that solution exists to justify coefficient
convergence would be circular.

## 12. Resource envelope on 32 cores and 128 GiB

### 12.1 Projected route

The center uses less than one GiB. A depth-two adjoint vector and integer
adjacency can fit in approximately one to four GiB if geometry is computed on
demand. Its 24,750,210 edges make runtime the binding risk.

Use a compiled matrix-free kernel. A pure Python edge loop is rejected before
the full run. The unbenchmarked expectation is two to eight hours. Hard caps:

```text
wall time=8 hours,
process-tree PSS=24 GiB,
swap=0.
```

### 12.2 B122 route

One complex128 plane occupies

```text
N=2304: 81 MiB,
N=3072: 144 MiB.
```

The three center blocks use nine component planes:

```text
729 MiB coarse,
1.27 GiB fine.
```

An `M=4` adjoint uses 27 component planes:

```text
2.14 GiB coarse,
3.80 GiB fine.
```

ETD stages, FFT workspaces, affine state, checkpointing, and deterministic
reductions give the unbenchmarked envelope

| run | projected PSS | projected wall |
| --- | ---: | ---: |
| `2304,M=4` | 30--50 GiB | 6--14 h |
| `3072,M=6` | 50--75 GiB | 18--36 h |

Run a 16-step center/adjoint benchmark before the complete matrix. Abort
before a full run if extrapolated fine wall exceeds 36 hours or extrapolated
PSS exceeds 70 GiB.

### 12.3 Homotopy route

The dense degree-20 representation has already failed the resource gate by the
plane-count lower bound in Section 5.2. Allocate no Route-C grids. A future
compressed or checkpoint/recompute design must be reviewed against the common
host gates as a new contract.

### 12.4 Common host gates

Use one Python process, at most 28 FFT workers, one resource sampler, and at
most 30 live threads. Require

```text
process-tree PSS<80 GiB,
single-process RSS<96 GiB,
host MemAvailable>16 GiB,
process-tree VmSwap=0 bytes.
```

Runs are sequential. No grid, route, or degree packet runs concurrently with
another large packet.

## 13. Terminal scout outcomes

Exactly one status is emitted per route:

1. `SourceLockMismatch`
2. `EnvironmentMismatch`
3. `ExactOracleFailure`
4. `ResourceGateFailure`
5. `NonfiniteOrInvariantFailure`
6. `TimeRefinementFailure`
7. `SpatialRefinementFailure`
8. `AdjointTruncationFailure`
9. `DualityFailure`
10. `RepresentationStop`
11. `NumericallyAdverse`
12. `IntervalPromotionCandidate`

Route C presently terminates as `RepresentationStop` before allocation.

`IntervalPromotionCandidate` means only that a separately designed outward
certificate is worth attempting.

## Nonclaims

B155 is a floating scout contract. It proves no center trajectory enclosure,
adjoint support or tail estimate, signed endpoint bound, reachable nonlinear
remainder, B151 budget, B146 improvement, B106 or B95 entry, strong existence
through `T4`, continuation, global or arbitrary-data regularity, singularity,
or Clay Millennium solution.

The optional amplitude series is not known to converge at `epsilon=1`; degree
12--20 root plots cannot prove that it does. The only legitimate promotion is
a uniform Banach-space certificate with exact radius strictly greater than
one and a complete tail bound inserted into the same endpoint budget.
