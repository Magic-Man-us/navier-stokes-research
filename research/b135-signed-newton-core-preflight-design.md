# B135 signed-Newton core preflight design, version 6

Date: 2026-08-29
Status: frozen no-launch design precursor; not an executable contract
Supersedes: `/tmp/b135_signed_newton_core_preflight_contract_v5.md`
Frozen v5 hostile-review provenance:
`/tmp/b135_signed_newton_core_preflight_contract_review_v5.md`, SHA-256
`823f27886be86460fe80ae458384a5381e2fbbeabd426568afb103d04a1a7fb4`.

## 1. Disposition

This document preserves the permanent-lock, simultaneous-norm, nine-block,
arithmetic-order, terminal-precedence, and nonclaim repairs from v3. It replaces
the later b127-rejected tautological mutation oracles with executed-operation
witness contracts:

1. every mandatory runtime source is a permanent repository path;
2. all nine `P/N/T` linearized blocks have one explicit owner, including the
   three nonzero diagonal residual blocks, in one unit-normalized `M=DE`
   comparison;
3. every hostile mutation retains its fixed target, original value,
   replacement, and owning phase, but detection now depends on an independent
   executed witness or a real typed boundary;
4. arithmetic order and terminal precedence are fixed at the design level,
   while executable schema and fixture bytes are deliberately deferred;
5. the global spaces use `sup_t` outside the simultaneous block sum, while
   block suprema are auxiliary comparison radii only;
6. a child witness trace is distinct from the parent P9 mutation verdict, and
   a missing expected baseline/mutant distinction is the parent failure.

The last choice is fail-closed. This v6 document does **not** authorize an
implementation, allocation, benchmark, or scientific run. A later,
independently reviewed exact-byte implementation contract must freeze the
repository-local source hash, complete JSON Schema bytes and digest, canonical
fixture bytes and digest, arithmetic-operation manifest bytes and digest, and
mutation-runner bytes and digest before any interval array is allocated. Until
that packet exists, `SignedNewtonCorePass` is not an available scientific
outcome.

The proposed later experiment asks only:

> On `0 <= t <= 10^-12`, can a predeclared 180-real-DOF signed Fourier core,
> together with finite-near and analytic-remote complements, enclose the first
> Newton correction `h0` around the exact B125 projected center `c2` and close
> one affine Newton/radii gate?

It is smaller than an `N=96` run and makes no claim about a later Newton step.

## 2. Permanent source locks

The future exact-byte contract must lock exactly these permanent inputs before
allocation and after final close. It must be independent of every `/tmp` file.

| repository-relative input | SHA-256 |
| --- | --- |
| `research/b130-linearized-rigorous-integrator-audit.md` | `21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943` |
| `research/b130-linearized-rigorous-integrator-audit-review.md` | `900639094984e826737bec0bb6ad637ac580bc62d7b8315d81e8d7cf0caeec8c` |
| `tests/test_b130_linearized_rigorous_integrator_audit.py` | `7b0d44d3f9b77ea44f1177844ec2dd1fbea26f0b2db5bea63c4923f78290fff2` |
| `proofs/b132-b125-c2-aposteriori-no-go.md` | `2ea85e5f3345deb92baa22bc124b52d910dcc401366cf555bf25c3e487dc9299` |
| `research/b132-b125-c2-aposteriori-no-go-review.md` | `e24b3bcebf3f4e6ced56ee248c7cc75fa58f21fe78e992c873b92b8a45812b8c` |
| `tests/test_b132_b125_c2_aposteriori_no_go.py` | `0a1eb7fb23b95e46357633f96329adbd1fcf80828245a648503778aed0fdf108` |
| `research/b133-cayley-graph-agmon-route.md` | `2ceb137722242321a025748efdd62df184cff0205ffac233c3ef7f36f085eac9` |
| `research/b133-cayley-graph-agmon-route-review.md` | `bc8bae407f2429873e766d612a4e6542e0942744a5342f0b22f6e2883a0e40f1` |
| `tests/test_b133_cayley_graph_agmon_route.py` | `8c06142902784c56be31f5014607178e90dc6bd369ac46f215da2e2fdf747ba2` |
| `proofs/b134-continuous-newton-recenter.md` | `4907dc0c5a500ea570739644ea53999825cea5349e896a99810dd6325c1a056b` |
| `research/b134-continuous-newton-recenter-review.md` | `06bcfcf06c5572df4596b007bccf919ba8a5b1fd5e9953e6a8144f3fc3aab1d0` |
| `tests/test_b134_continuous_newton_recenter.py` | `9c6f9a6140719d2348ece40cc56d06c315a4b056b2b3b2b26409d4dadcbcd38c` |
| `proofs/b125-fixed-vertical-band-global-center.md` | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` |
| `tests/test_b125_fixed_vertical_band_global_center.py` | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `proofs/b92-decreasing-radius-first-slab.md` | `910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e` |
| `tests/test_b92_decreasing_radius_first_slab.py` | `47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195` |
| `proofs/b93-positive-terminal-radius-two-slab.md` | `c5669afd0861ec853449a2cef3eb38ef915d8d9180b17405291f5f5599d8064c` |
| `tests/test_b93_positive_terminal_radius_two_slab.py` | `52f1e8cd5517444893e3ee9c3c688d9676b2386f4724d313423c17fb012b8477` |

The hostile review and the retired v1 contract are review provenance, not
scientific inputs and not runtime locks. Their absence can never cause a later
`SourceLockFailure`.

## 3. Exact equation, coordinates, and signs

Modes are stored in Gamma coordinates `K=(a,b,m)`, but all physical operators
use

```text
kappa(K)=a(-46,9,0)+b(9,46,0)+m(0,0,1),
Lambda(K)=2197(a^2+b^2)+m^2.
```

For `K != 0`, `P_K=I-kappa kappa^T/Lambda`; the unique mean convention is
`P_0=0`. Every state, forcing, and residual is exactly mean zero, Hermitian,
and transverse.

The two independent exact kernels are

```text
Q_rot(u,v)=1/2 P[u cross curl(v)+v cross curl(u)],
Q_conv(u,v)=-(i/2)P div_K(u tensor v+v tensor u).
```

They must agree coefficientwise on the literal launch, `C1`, `G1`, every core
column, and every declared mutation witness. The frozen signs are

```text
c_t=Delta c+E2 Q(c,c),                 c(0)=U0,
g2=(I-E2)Q(c,c),
F(c)=c_t-Delta c-Q(c,c)=-g2,
h_t=Delta h+DN(c)h+g2,                 h(0)=0,
DN(c)h=Q(c,h)+Q(h,c),
F(c+h)=-Q(h,h).
```

The slab is `tau=1/10^12`. It lies within the B92--B93 horizon because
`1920<2003`, but this context does not identify `c2` with the full-PDE
solution.

## 4. Frozen exact algebra and partitions

The later implementation must independently reconstruct the 44 literal B56
rows and reproduce:

```text
U0 support       44
U0 digest        090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4

C1=Delta U0+E2 Q(U0,U0)
C1 support       658
C1 field digest  4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a

G1=(I-E2)[Q(C1,U0)+Q(U0,C1)]
G1 support       160
G1 grades        {-4,-3,3,4}
G1 digest        3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508
```

The strongest scalar is selected before time integration by maximum absolute
`Fraction`, then physical mode, component, and real-before-imaginary:

```text
physical mode  (6591,2197,3)
Gamma mode K*  (-129,73,3)
component      1, zero based
part           real
A              30889936520125956292726796700/3979371285238477 > 0.
```

Let `G` be the 40 signed nonvertical launch generators and

```text
B2={(0,0)} union G union {g+g':g,g' in G}.
```

The exact frozen sets are:

| set | definition | count | Gamma-mode digest |
| --- | --- | ---: | --- |
| `B2` | exact word ball `ell<=2` | 759 | `aa2b263e029a13ba886ab5d915808ac05a0f2f0b8c5fecc9c943f6a917fb0693` |
| `C_dir` | `supp(C1)` | 658 | `7063518cea8f45503255f4e7b0a57af6a4054de8fed1c1e5c24301e023c56641` |
| `C_near` | `(B2 x [-2,2] minus {0}) minus C_dir` | 3136 | `7e571e6fc61bd2974010d49366a212f6fddd8a04530bfb67d546abf86be1bb44` |
| `H_sig` | `{K*,-K*} union {s-p:s in {K*,-K*},p in supp(U0)}` | 90 | `8beb6225f2f358dfb5d9d920bc0a0624e565fc2bc939ba239b434d5fa3719083` |
| `H_ball` | `(B2 x [-6,6]) minus {0}` | 9866 | `0536d675dcdb82357d33fce4182faadea72d0661aa29f385d45a832884edbb02` |
| `H_near` | `H_ball minus H_sig` | 9776 | `b53b2acdb949a85f5db74968d8afe5ed80dcedfd5ac7879ed7d1ee25192f5994` |

`H_sig` has 45 Hermitian pairs, 180 real transverse degrees of freedom,
grades `{-5,-4,-3,-2,-1,1,2,3,4,5}`, no mean, and no post-hoc mode. The center
is `c_dir+c_near+c_remote`, where `c_remote` is the remaining horizontal tail
at `|m|<=2`. The correction is `P h+N h+T h`, where `P`, `N`, and `T` project
onto `H_sig`, `H_near`, and the complement of `H_ball`. No finite-near or
remote component is set to zero.

Mode-set digests are SHA-256 of sorted ASCII lines `a,b,m\n`; horizontal
digests use `a,b\n`. Base-10 integers have no spaces or leading plus sign.

## 5. Fibers, weights, and tail facts

For each Hermitian representative `min_lex(K,-K)`, use the same physical frame
at both signs. If `kappa_h != 0`,

```text
b1=(-kappa_2,kappa_1,0),
b2=(-kappa_1 kappa_3,-kappa_2 kappa_3,kappa_1^2+kappa_2^2).
```

At a pure vertical mode use `b1=(1,0,0)`, `b2=(0,1,0)`. Coordinates satisfy
`z_j(-K)=conj(z_j(K))`; Euclidean norms use the exact diagonal Gram entries.
Leray is the rational frame projector

```text
P_K v=sum_(j=1)^2 b_j (b_j dot v)/|b_j|^2.
```

Freeze `eta=nu=33/32` and

```text
zeta_(h,m)=eta^ell(h)(1+|m|)nu^|m|.
```

`W` is the mean-zero transverse weighted Wiener norm. `W_-1` divides each
summand by `max(1,|kappa(K)|)`. On the slab, the global spaces are exactly

```text
Y=C([0,tau];W_-1),
||f||_Y=sup_(0<=t<=tau) sum_(i in P,N,T) ||P_i f(t)||_(W_-1),
Z={h in C([0,tau];W):h(0)=0},
||h||_Z=sup_(0<=t<=tau) sum_(i in P,N,T) ||P_i h(t)||_W,
A_aff=c2+Z.
```

For comparison bookkeeping only, define the auxiliary block suprema

```text
y_i(f)=sup_(0<=t<=tau)||P_i f(t)||_(W_-1),
z_i(h)=sup_(0<=t<=tau)||P_i h(t)||_W.
```

They are not the definition of the global norm. In general
`sum_i y_i(f)` can exceed `||f||_Y`; only

```text
y_i(f) <= ||f||_Y,
||h||_Z <= sum_i z_i(h)
```

is used in the scalar comparison. In these global spaces the convolution
inequalities are

```text
||Q(a,b)||_Y <= ||a||_Z ||b||_Z,
||DN(c)h||_Y <= 2||c||_W ||h||_Z.
```

The remote facts are exact:

```text
center remote:     ell>=3, |m|<=2, Lambda>=19773/200;
correction remote: ell>=3 or |m|>=7, Lambda>=49.
```

The derivative-loss heat integral is bounded by
`sqrt(2 tau/e)<sqrt(tau)=1/10^6`. This is a weighted short-time Volterra
bound, not unweighted contraction; the B113 positive numerical-range witness
is not discarded.

## 6. Fixed interval-time method

The future exact-byte contract may implement only:

```text
16 rational subslabs t_j=j/(16*10^12),
Taylor degree 4,
dyadic denominator 2^256,
no refinement, retry, degree increase, cap widening, or mode-set change.
```

The exact jets are

```text
a_0=U0,
(n+1)a_(n+1)=Delta a_n+E2 sum_(j=0)^n Q(a_j,a_(n-j)),
b_0=0,
(n+1)b_(n+1)=Delta b_n
  +sum_(j=0)^n [Q(a_j,b_(n-j))+Q(b_(n-j),a_j)]
  +(I-E2)sum_(j=0)^n Q(a_j,a_(n-j)).
```

They must give `b_1=0`, `b_2=G1/2`. Each finite polynomial and each coupled
near/remote comparison must pass a strict degree-four Taylor--Picard
inclusion and a strict Lipschitz `<1` gate on every subslab. The degree-five
equation residual supplies the remainder. An endpoint interval, never a
midpoint, initializes the next subslab.

Rounding is

```text
down(x)=floor(2^256 x)/2^256,
up(x)=ceil(2^256 x)/2^256.
```

Every first conversion and primitive interval operation rounds outward.

For polynomial approximations `bar_c,bar_h`, compute independently

```text
R_c=bar_c_t-Delta bar_c-E2Q(bar_c,bar_c),
bar_g2=(I-E2)Q(bar_c,bar_c),
R_h=bar_h_t-Delta bar_h-DN(bar_c)bar_h-bar_g2,
R_direct=(bar_c+bar_h)_t-Delta(bar_c+bar_h)-Q(bar_c+bar_h,bar_c+bar_h),
R_split=R_c+R_h-Q(bar_h,bar_h).
```

Before interval evaluation, the two residual paths expand into one canonical
sorted list of signed rational polynomial monomials and must agree byte for
byte. Each independent interval path must contain a separately rounded
canonical enclosure, with its separately owned tail radius. No one-unit
agreement between dependency-wrapped interval evaluations is assumed.

## 7. Complete nine-block linear ownership

Let `L(t)=Delta+DN(c2(t))`. Freeze the block-diagonal base generator

```text
A0=diag(P[Delta+DN(c_dir)]P, N Delta N, T Delta T).
```

Its three zero-trace source-to-state Volterra operators are:

```text
(J_P f)(t)=integral_0^t U_PP(t,s)P f(s) ds,
  U_PP generated by A_PP^sig=P[Delta+DN(c_dir)]P;
(J_N f)(t)=integral_0^t exp((t-s)Delta)N f(s) ds;
(J_T f)(t)=integral_0^t exp((t-s)Delta)T f(s) ds.
```

The signed `U_PP`, its inverse equation, and all induced weighted column sums
are interval-enclosed. The `N/T` heat operators use the same derivative-loss,
word, and vertical weights as Section 5.

The residual coupling operators map a state supported in block `j` to a
forcing supported in block `i` and are exactly:

| output/input | `P` | `N` | `T` |
| --- | --- | --- | --- |
| `P` | `P DN(c_near+c_remote) P` | `P DN(c2) N` | `P DN(c2) T` |
| `N` | `N DN(c2) P` | `N DN(c2) N` | `N DN(c2) T` |
| `T` | `T DN(c2) P` | `T DN(c2) N` | `T DN(c2) T` |

This is a disjoint ownership convention: `P DN(c_dir)P` occurs only inside
`A0`; every other part of `DN(c2)` occurs exactly once in the table. In
particular, the known nonzero `P DN(c_near)P` term belongs to `B_PP`, and no
diagonal residual is silently omitted or counted as an off-diagonal portal.

For the auxiliary block suprema in Section 5, compute directed upper
enclosures by the exact definitions

```text
d_i >= sup_(f_i != 0) z_i(J_i f_i)/y_i(f_i),
e_ij >= sup_(h_j != 0) y_i(B_ij h_j)/z_j(h_j),
                                      i,j in (P,N,T),
```

where `f_i=P_i f_i` and `h_j=P_j h_j`. These are auxiliary scalar operator
gains, not a redefinition of `Y` or `Z` as sums of block-supremum spaces.

The normalization is the unit block norm fixed in Section 5; no rescaling is
chosen from output. With row/column order `(P,N,T)`, set

```text
D=diag(d_P,d_N,d_T),
E=(e_ij)_(i,j in (P,N,T)),
M=D E,
m_ij=d_i e_ij.
```

Writing `y=(y_P,y_N,y_T)^T` and `z=(z_P,z_N,z_T)^T`, the auxiliary block
inequality is exactly

```text
z <= D y + M z.
```

This route uses raw `e_ij` followed once by `M=DE`. It is forbidden to replace
`e_ij` by an already time-integrated portal `mu_ij` and then multiply by `D`
again. Conversely, a future version choosing direct `mu_ij` would have to omit
`DE`; it is not authorized here. A center coefficient, base evolution term,
or portal may appear in only one owner, and feedback is closed only through
`(I-M)^(-1)`, never recursively folded into an `e_ij` estimate.

Require directed positive lower endpoints for all seven principal minors of
`I-M`. Write

```text
p=1-m_PP, q=1-m_NN, r=1-m_TT,
a=m_PN, b=m_PT, c=m_NP, d=m_NT, e=m_TP, f=m_TN.
```

The seven strict gates are

```text
p,
q,
r,
p q-a c,
p r-b e,
q r-d f,
det=p q r-p d f-a c r-a d e-b c f-b q e.
```

These strict comparisons certify a nonsingular M-matrix. The inverse is
evaluated without pivoting as

```text
(I-M)^(-1)=1/det *
[[q r-d f, a r+b f, a d+b q],
 [c r+d e, p r-b e, p d+b c],
 [c f+q e, p f+a e, p q-a c]].
```

Every numerator must have a nonnegative lower endpoint and `det` a positive
lower endpoint. Define

```text
R_matrix=(I-M)^(-1)D,
R0=1^T R_matrix 1=sum over all nine entries of R_matrix.
```

Indeed, `y_j(f)<=||f||_Y` for each `j`, so

```text
||h||_Z <= sum_i z_i(h)
          <= 1^T R_matrix y(f)
          <= R0 ||f||_Y.
```

The maximum column sum is not justified because the simultaneous global norm
does not bound `sum_j y_j(f)` by `||f||_Y`. The all-entry scalar is the frozen
safe choice; it is not described as an induced norm of a sum-of-suprema space.
The directed `g2` vector is checked against `R_matrix` but can never replace
this all-entry response bound. Every one of the nine `B_ij`, nine `e_ij`, nine
`m_ij`, seven principal minors, inverse entries, and `R0` must be present in
the later exact payload.

## 8. Directed and affine Newton gates

At `t=tau`, let

```text
L*=A tau^2/2.
```

The selected physical component interval `H*`, reconstructed through the
exact transverse frame with all `N/T` feedback, must satisfy

```text
H* subset interior([L*/2,3L*/2]).
```

This is a predeclared signed channel check, not an operator-norm estimate.

Set

```text
epsilon0=||g2||_Y,
H0=||h0||_Z,
epsilon1=||Q(h0,h0)||_Y.
```

The full `Q(h0,h0)` includes signed, finite-near, analytic-remote, and
high-high-to-low contributions. Require outward bounds satisfying

```text
H0+ <= R0 epsilon0+,
epsilon1+ <= (H0+)^2,
epsilon1+ < epsilon0-/16,
delta_L=2 R0 H0+ < 1,
R1=R0/(1-delta_L),
Y1=R1 epsilon1+,
Z1=R1,
r1=2Y1,
R0^2 epsilon0+ < 1,
R1^2 epsilon1+ < R0^2 epsilon0+,
Y1+Z1 r1^2 < r1,
2 Z1 r1 < 1.
```

`epsilon0-` is a strict positive lower bound from the predeclared terminal
`G1` witness. The factor 16 is an experiment threshold, not a theorem
constant. `R1` is only the first corrected-linearization Neumann bound; no
common right inverse for future iterates is asserted.

## 9. Frozen arithmetic order

The later exact-byte operation manifest must implement the following order,
and must refine it into a numbered primitive-operation list without changing
it.

1. Sort modes lexicographically in Gamma coordinates; sort convolution terms
   by output mode, left mode, right mode, left component, right component.
2. Reduce every exact `Fraction` after each primitive `+,-,*,/`. Exact rational
   work precedes the first dyadic conversion.
3. For a complex product compute, in order, `ac`, `bd`, `ad`, `bc`, then
   `real=ac-bd`, `imag=ad+bc`. For a dot product compute components `0,1,2`
   and add sequentially from exact zero.
4. Convert a scalar interval by applying `floor` to its lower rational and
   `ceil` to its upper rational at `q=256`. Interval products form the four
   endpoint products in order `(lo*lo,lo*hi,hi*lo,hi*hi)`, then select the
   exact minimum and maximum. Sequential sums start at `[0,0]` and round after
   every addition; balanced or completion-order reductions are forbidden.
5. Euclidean fiber squared norms form coordinate squares in frame order
   `(b1.real,b1.imag,b2.real,b2.imag)`, multiply by the two exact Gram factors,
   and add sequentially. Square-root endpoints use integer `isqrt` inequalities
   on exact scaled integers; binary floating Newton or eigensolvers are
   forbidden.
6. Matrix products use loops `row`, `column`, `inner` in ascending order and a
   sequential interval accumulator. Taylor coefficients are ordered by degree,
   output coordinate, convolution key. Horner evaluation runs from degree four
   down to zero.
7. Worker `r` owns top-level sorted indices congruent to `r mod 8`; the parent
   reduces worker ledgers in worker-id order `0,...,7`.
8. Compute `d_P,d_N,d_T`, then the nine `e_ij` in row-major `(PP,PN,PT,NP,NN,
   NT,TP,TN,TT)` order, then the nine `m_ij=d_i e_ij` in the same order.
9. Compute principal minors in `(P,N,T,PN,PT,NT,PNT)` order. Compute each
   displayed polynomial left to right, with products evaluated in written
   factor order and negative terms subtracted sequentially. Evaluate the
   displayed adjugate row-major, divide each entry by `det`, right-multiply
   columns by `d_P,d_N,d_T`, then sum all nine response entries row-major from
   exact zero to obtain `R0`.
10. Compute `epsilon0,H0,epsilon1,delta_L,R1,Y1,Z1,r1` in that order and test
    inequalities in their displayed order. The first false comparison is the
    authoritative comparison within its class.

Rotational and convective residual paths intentionally use independent loop
orders; both must contain the canonical exact polynomial enclosure described
in Section 6.

## 10. Executed-operation mutation witness contract

The exact mutation targets, originals, replacements, and owning guards remain
frozen:

| id | exact target | exact original | exact replacement | owning phase / guard class |
| ---: | --- | --- | --- | --- |
| M01 | `source_locks[0].sha256[0]` | `2` | `3` | P0 / `SourceLockFailure` |
| M02 | `literal_rows[0].physical_mode[0]` | `-35152` | `-35151` | P1 / `ExactOracleFailure` |
| M03 | `ops.gradient_multiplier` | `kappa(K)` | `K` | P1 / `ExactOracleFailure` |
| M04 | `ops.mean_leray` | `zero_3x3` | `identity_3x3` | P1 / `ExactOracleFailure` |
| M05 | `mode_sets.H_sig` | contains `(129,-73,-3)` | delete `(129,-73,-3)` | P1 / `CoreDefinitionFailure` |
| M06 | `mode_sets.H_sig` | contains `(-847,309,3)` | delete `(-847,309,3)` | P1 / `CoreDefinitionFailure` |
| M07 | `mode_sets.H_sig` | excludes `(0,0,1)` | insert `(0,0,1)` | P1 / `CoreDefinitionFailure` |
| M08 | `selectors.C_dir` | `supp(C1)` | `supp(U0)` | P1 / `CoreDefinitionFailure` |
| M09 | `tail_owners.C_near.enabled` | `true` | `false` | P4 / `AnalyticTailGateFailure` |
| M10 | `tail_owners.H_near.owner` | `finite_near` | `remote_Lambda_49` | P4 / `AnalyticTailGateFailure` |
| M11 | `signs.F_c2_g2_factor` | `-1` | `1` | P3 / `ResidualIdentityFailure` |
| M12 | `signs.h_forcing_g2_factor` | `1` | `-1` | P1 / `ExactOracleFailure` |
| M13 | `ops.DN_ordered_terms` | `[Q(c,h),Q(h,c)]` | `[Q(c,h)]` | P1 / `ExactOracleFailure` |
| M14 | `ops.leray_denominator` | `Lambda(K)` | `Lambda(K)+1` | P1 / `ExactOracleFailure` |
| M15 | `ops.dyadic_lower_round` | `floor` | `ceil` | P2 / `TimeEnclosureFailure` |
| M16 | `ops.dyadic_upper_round` | `ceil` | `floor` | P2 / `TimeEnclosureFailure` |
| M17 | `time.retry_count` | `0` | `1` | P2 / `TimeEnclosureFailure` |
| M18 | `nine_blocks.B_PT.enabled` | `true` | `false` | P5 / `SignedCoreGateFailure` |
| M19 | `principal_minors.P.comparator` | `>0` | `>=0` | P5 / `SignedCoreGateFailure` |
| M20 | `response.R0.definition` | `sum_all_entries(R_matrix)` | `norm(directed_g2_response)` | P5 / `SignedCoreGateFailure` |
| M21 | `nonlinear.epsilon1.include_global_Q_hh` | `true` | `false` | P7 / `NonlinearRemainderGateFailure` |
| M22 | `nonlinear.residual_squaring_rhs` | `epsilon0_lower/16` | `epsilon0_upper/16` | P7 / `NonlinearRemainderGateFailure` |
| M23 | `affine.base_space` | `c2+Z` | `Z` | P8 / `AffineNewtonGateFailure` |
| M24 | `affine.radius_formula` | `2*Y1` | `3*Y1` | P8 / `AffineNewtonGateFailure` |
| M25 | `serialization.fraction_wire` | `reduced_integer_pair` | `binary64_decimal` | P9 / typed boundary |
| M26 | `worker_chunks.owner[7]` | `7` | `0` | P9 / assignment boundary |
| M27 | `resource_ledger.swap_out_delta` | present integer `0` | field omitted | P9 / typed boundary |
| M28 | `outcome.terminal_class` | `SignedNewtonCorePass` | `AffineNewtonGateFailure` | P9 / coherence boundary |
| M29 | `payload.core.transverse_dof` | `180` | `181` with original digest | P9 / digest boundary |

These rows no longer use target-field equality as evidence. Each implemented
mutation must run two independent bounded witness children: one with the
baseline operation and one with only the listed replacement. Both children
consume the frozen witness input below and emit the frozen executed output or
trace below. The parent compares canonical traces at P9.

A witness child has no authority to report `SignedNewtonCorePass` or the
parent's `MutationGateFailure`. Its only statuses are
`BaselineTraceMatched`, `MutantTraceMatched`, `TraceMismatch`, or
`ChildInternalFailure`. The owning phase/class in the table identifies the
scientific definition protected; it is not automatically the child's terminal
outcome.

The parent records mutation success only when:

1. the baseline child executed the named operation and matched the baseline
   trace;
2. the mutant child executed the replacement and matched the mutant trace;
3. the two traces have the exact predeclared distinction;
4. neither child failed at import, fixture construction, an outer digest, or an
   unrelated earlier boundary.

If any condition is absent, the **parent**, not the child, terminates at P9
with `MutationGateFailure`. A child's expected rejection is evidence of a
working boundary, not a failed parent run.

### 10.1 Exact witness ledger M01--M08

**M01 — actual source hash.** Input is the exact bytes of
`research/b130-linearized-rigorous-integrator-audit.md`. The executed SHA-256
is

`21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943`.

The baseline comparison against that same 64-hex lock emits
`source_match=true`. The mutant lock is
`31a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943`
and emits `source_match=false`.

**M02 — U0 reconstruction oracle.** Input is the frozen ordered 44 literal
rows. The baseline reconstruction emits support `44` and field digest

`090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4`.

The mutant executes the identical reconstruction with only the first physical
x-coordinate changed to `-35151`. It emits support `44`, removes physical mode
`(-35152,-4394,0)`, inserts `(-35151,-4394,0)` with the same coefficient, and
has exact field digest

`cf7ae9987b6e06d37f21465d2c4bbda7061fcf8000e0cc5f48eccbf0cdb5e9ae`.

The executed invariant trace is `Hermitian=false` and
`Gamma_lattice_membership=false`; the baseline emits both as true. Detection
is by reconstructed field digest and invariants, not by inspecting the mutated
literal coordinate.

**M03 — physical-gradient rotational/convective coefficient.** Use independent
single-mode fields at Gamma modes

`R=(1,0,0)`, `S=(0,1,0)`

with physical coefficients

`u_R=(9,46,1)`, `v_S=(46,-9,0)`.

They are exactly transverse to `kappa(R)=(-46,9,0)` and
`kappa(S)=(9,46,0)`. At output `R+S=(1,1,0)`, the baseline executes both
kernels and both emit

`(0,0,(2197/2)i)`.

With Gamma `K` substituted only for every gradient/curl multiplier while
physical Leray remains fixed, the executed traces are

`Q_rot=(-1265i,-851i,-23i)`,
`Q_conv=(-1265i,-851i,-(37/2)i)`.

The required distinction is baseline coefficientwise equality and mutant
inequality in component 2.

**M04 — unique mean Leray.** Input is the explicit mean vector
`K=(0,0,0)`, `v=(1,2,3)`. Baseline execution emits `P_0v=(0,0,0)`;
the identity mutant emits `P_0v=(1,2,3)`.

**M05 — deleted seed partner.** Input is the exact one-hop construction of
`H_sig`. Baseline emits count `90`, digest
`8beb6225f2f358dfb5d9d920bc0a0624e565fc2bc939ba239b434d5fa3719083`,
and `Hermitian=true`. Deleting `(129,-73,-3)` emits count `89`,
`digest_equals_baseline=false`, and `Hermitian=false`.

**M06 — deleted ancestry mode.** Use the same reconstruction, including the
independent identity

`(-129,73,3)-(718,-236,0)=(-847,309,3)`.

Baseline output is the M05 baseline. Deleting `(-847,309,3)` emits count
`89`, `digest_equals_baseline=false`, and `Hermitian=false`.

**M07 — post-hoc insertion.** Use the same reconstruction. Baseline excludes
`(0,0,1)`. Inserting it emits count `91`,
`digest_equals_baseline=false`, and `Hermitian=false`.

**M08 — wrong directed center.** Input is the exact `U0,C1` reconstruction.
Baseline `C_dir=supp(C1)` emits count `658` and digest
`7063518cea8f45503255f4e7b0a57af6a4054de8fed1c1e5c24301e023c56641`.
The mutant `C_dir=supp(U0)` emits count `44` and
`digest_equals_baseline=false`.

### 10.2 Exact witness ledger M09--M17

**M09 — missing center-near owner.** Input is the exact
`(B2 x [-2,2]) minus {0}` universe. Baseline emits
`|C_dir|=658`, `|C_near|=3136`, union count `3794`, disjointness true,
and assigns the named mode `(-875,410,0)` to `C_near`. Disabling
`C_near` emits unowned count `3136`, union count `658`, and owner
`none` for that named mode.

**M10 — false remote gap on a low-near mode.** Input is `K=(0,0,1)`, which
lies in `H_near` and has exact `Lambda=1`. Baseline trace is
`owner=finite_near; remote_gap_not_applied`. The mutant trace is
`owner=remote_Lambda_49; check(1>=49)=false`.

**M11 — residual sign identity.** Input is the canonical exact polynomial
identity `F(c2)+g2=0`, compared at the first nonzero time coefficient and the
predeclared strongest `G1` scalar `A`. Baseline canonical reduction emits
zero. Replacing `F(c2)=-g2` by `F(c2)=+g2` emits first nonzero mismatch
`+2A`, where

`A=30889936520125956292726796700/3979371285238477`.

Thus the exact mutant trace is

`61779873040251912585453593400/3979371285238477`.

**M12 — correction-forcing sign.** Input is the exact initial-jet recurrence.
Baseline emits `b_1=0` and selected scalar `b_2=A/2`; the `-g2` mutant
emits `b_1=0` and `b_2=-A/2`.

**M13 — missing ordered DN term.** Input is
`(I-E2)DN(U0)C1` at the strongest `G1` scalar. The baseline executed sum
`Q(U0,C1)+Q(C1,U0)` emits `A`; the mutant single ordered term emits `A/2`.
This uses the independently checked symmetry of `Q`, not target-field
equality.

**M14 — Leray denominator.** Input is `K=(0,0,1)`, `v=(1,0,1)`. The exact
frame projector and baseline Cartesian projector both emit `(1,0,0)`. The
`Lambda+1=2` Cartesian mutant emits `(1,0,1/2)`.

**M15 — lower dyadic rounding.** Input is exact `x=1/3` at `q=256`. Since
`2^256 mod 3=1`, freeze

`F=(2^256-1)/3`, `C=(2^256+2)/3`.

Baseline lower units are `F` and satisfy `F/2^256 <= x`; the ceil mutant
uses `C` and emits `C/2^256 <= x: false`.

**M16 — upper dyadic rounding.** Use the same `x,F,C`. Baseline upper units
are `C` and satisfy `x <= C/2^256`; the floor mutant uses `F` and emits
`x <= F/2^256: false`.

**M17 — retry trace.** The independent witness is a synthetic interval
inclusion callback that deterministically returns `false` on every call and
records calls before returning. Baseline `retry_count=0` emits exactly

`[attempt(0), inclusion_false, terminal(TimeEnclosureFailure)]`.

The mutant emits the strict prefix

`[attempt(0), inclusion_false, attempt(1)]`.

The distinction is the executed second attempt, not inspection of the retry
configuration.

### 10.3 Exact witness ledger M18--M24

**M18 — omitted tail-to-core block.** This is `B_PT=P DN(c2)T`: the row index
`P` is the core output and the column index `T` is the tail input. Freeze

```text
seed K*=(-129,73,3),
center launch p=(0,0,-2),       U0_p=(2/9,0,0),
core output q=K*-p=(-129,73,5) in H_sig,
tail input r=q-p=(-129,73,7) in T,
b1(r)=(-2197,6591,0),           real input column.
```

The baseline executes the exact `DN(U0)` convolution, physical Leray, and
output-frame conversion at `q`. It emits

```text
z1=-i*4394/3,
z2=0,
b1.imag=-4394/3.
```

The conjugate input cannot cancel this coefficient: producing output grade
`5` from the conjugate input grade `-7` would require a center grade `12`,
while the B125 center has `|m|<=2`. The mutant with `B_PT` omitted emits zero
for this same executed column. Thus the required trace distinction is the
exact nonzero baseline `b1.imag=-4394/3` versus mutant zero. The known `B_PP`
witness is not used.

**M19 — strict principal minor.** Input is the synthetic directed interval
minor `[0,0]`. Baseline execution of lower-endpoint `>0` emits `false`;
the `>=0` mutant emits `true`.

**M20 — global response definition.** Input is the exact positive comparison
`D=I_3`, `M=0`, hence `R_matrix=I_3`, together with directed vector
`e_P=(1,0,0)^T`. Baseline sum of all response entries emits `R0=3`; the
directed-response mutant emits `1`.

**M21 — full quadratic remainder.** Let the Hermitian field `h` have positive
Gamma modes `R=(1,0,0)`, `S=(0,1,0)`, coefficients
`h_R=(9,46,1)`, `h_S=(46,-9,0)`, and conjugate negative partners. Direct
convective execution emits at `R+S=(1,1,0)`

`Q(h,h)_(R+S)=(0,0,2197i) != 0`.

The baseline global remainder includes this coefficient; the omission mutant
emits zero for the same contribution.

**M22 — lower-versus-upper residual target.** Input is the exact synthetic
triple `epsilon0-=1`, `epsilon0+=32`, `epsilon1=1`. Baseline execution
emits `1<1/16: false`; the upper-bound mutant emits `1<32/16: true`.

**M23 — affine space.** Input is `z=0` and the exact initial center
`c2(0)=U0`. At physical mode `(-35152,-4394,0)`, component 2, the baseline
`c2+Z` trace emits `1400/9`; the mutant `Z` trace emits `0`.

**M24 — frozen radius.** Input is `Y1=1`, `Z1=1/5`. Baseline `r=2Y1=2`
emits `2 Z1 r=4/5<1: true`. The mutant `r=3Y1=3` emits
`2 Z1 r=6/5<1: false`. Both branches must also record the other radii
expression: baseline `Y1+Z1 r^2=9/5<2`, mutant `14/5<3`.

### 10.4 Exact witness ledger M25--M29

**M25 — decisive fraction boundary.** Input represents exact `1/3`. The
baseline reduced pair `(numerator=1,denominator=3)` emits
`validated_exact_fraction`. The binary64-decimal mutant
`0.3333333333333333` emits `rejected_decisive_binary_float` at the typed
boundary. No numerical comparison or outer digest supplies this distinction.

**M26 — actual worker assignment.** Input indices are exactly `0,...,15` and
the owner operation is `owner(i)=i mod 8`. Baseline owners are

`(0,1,2,3,4,5,6,7,0,1,2,3,4,5,6,7)`.

The mutant changes only owner of index 7 to zero:

`(0,1,2,3,4,5,6,0,0,1,2,3,4,5,6,7)`.

Both traces record disjointness and completeness as true. Baseline congruence
is true; mutant congruence is false first at `(index=7,owner=0,7 mod 8=7)`.
Per-worker SHA-256 hashes use sorted ASCII records `index,owner\n`. In worker
order 0 through 7, baseline hashes are

`27eba6ff398eb2c7521be57454b90432bb11337737b24e61a0ed63153d8dc1e5`,
`c155743cf71d35d7027c78e4ed6d4828a868eac58e1a13a372751189e3b11be8`,
`25a23c2b31e9411d60b8a2ad9412f5e83a3cb9a221cf058898d947167b28d43e`,
`633d53a35fc9cdefc1191ce1b95a02aa78b325ef1bcd2e572cb0ba8b8ce1c316`,
`9fb23d77fc5ebdf5c54ca7ac92de240dd63be9323e169b0052dcfa749e50c5b5`,
`b45b054927bdd81e2c58c0cbb4281b30c81558ee195aa5ed9f6b87b2f8ea5046`,
`9b35a1a5240e17b20b4514f5fa357f4ca098cc59472bfbe116cc1fd321570b27`,
`4d845a5149a5b042cfca44e351ebc7e42497b332746c353f53aebb032e5ed5b1`.

Mutant hashes are

`eba9932f7ae4e8c688c954a72786d0acd674b322339135f4ebb456e8d34e66be`,
the unchanged baseline hashes for workers 1 through 6, and
`67e572685adac1c1aed44b9f80cd826dd93c36911f260bc7bf7365bebabd29cc`
for worker 7.

**M27 — required resource field.** Input is the smallest otherwise valid
resource ledger. Baseline `swap_out_delta=0` emits `validated`; omission
emits the frozen required-field rejection at the typed boundary.

**M28 — outcome coherence.** Input is an otherwise valid closed-pass payload
with `first_failing_phase=null`. Baseline terminal
`SignedNewtonCorePass` emits `coherent`; changing only the terminal class to
`AffineNewtonGateFailure` emits `incoherent_missing_P8_first_failure`.

**M29 — mathematical digest.** Input is an otherwise valid canonical payload
and its matching mathematical digest. Baseline `transverse_dof=180` emits
`digest_match=true`. Changing it to `181` while retaining the digest emits
`digest_match=false`. This is the row-specific digest boundary, not a
pre-witness generic shortcut.

### 10.5 Freeze rule

All 29 design-level witness inputs and baseline/mutant trace distinctions are
now explicit. In particular, M02 owns both exact field digests and M18 owns a
literal nonzero tail-to-core column. No mutation target, witness input, or
expected trace may be changed after seeing a B135 result.

This closes the v4 witness deferrals, but it does not make the prose
executable. The future exact-byte implementation packet must still freeze the
source and canonical trace bytes for all 29 pairs, together with the schema,
fixture, operation manifest, runner, and watchdog bytes required by Section
12, before any scientific allocation. V6 remains a no-launch precursor.

## 11. Phase order and total terminal precedence

Phases are immutable:

```text
P0 InputAndEnvironment
P1 LiteralAlgebraAndModeSets
P2 CenterTimeEnclosure
P3 ConstraintAndResidualOracles
P4 AnalyticNearRemoteTails
P5 SignedCoreAndNineBlockResponse
P6 DirectedResponse
P7 NonlinearRemainder
P8 AffineNewtonRadius
P9 MutationsAndCanonicalization
P10 FinalResourceClose
```

Every observation receives the key

```text
(phase_index, within_phase_rank, deterministic_event_index).
```

The terminal event is the least key. A resource breach is attributed to the
phase active at the first watchdog sample that proves it; process scheduling
cannot move it to an earlier sample. Within each phase the complete rank order
is:

| phase | rank 0 | rank 1 | rank 2 | rank 3 |
| --- | --- | --- | --- | --- |
| P0 | `ResourceGateFailure` | `InternalFailure` | `SourceLockFailure` | `EnvironmentFailure` |
| P1 | `ResourceGateFailure` | `InternalFailure` | `CoreDefinitionFailure` | `ExactOracleFailure` |
| P2 | `ResourceGateFailure` | `InternalFailure` | `TimeEnclosureFailure` | -- |
| P3 | `ResourceGateFailure` | `InternalFailure` | `ConstraintInvariantFailure` | `ResidualIdentityFailure` |
| P4 | `ResourceGateFailure` | `InternalFailure` | `AnalyticTailGateFailure` | -- |
| P5 | `ResourceGateFailure` | `InternalFailure` | `SignedCoreGateFailure` | -- |
| P6 | `ResourceGateFailure` | `InternalFailure` | `DirectedResponseGateFailure` | -- |
| P7 | `ResourceGateFailure` | `InternalFailure` | `NonlinearRemainderGateFailure` | -- |
| P8 | `ResourceGateFailure` | `InternalFailure` | `AffineNewtonGateFailure` | -- |
| P9 | `ResourceGateFailure` | `InternalFailure` | `MutationGateFailure` | -- |
| P10 | `ResourceGateFailure` | `InternalFailure` | `SourceLockFailure` | `SignedNewtonCorePass` |

`deterministic_event_index` is the numbered operation-manifest index or the
watchdog sample index for a resource event. At P9, mutation pair `Mnn` uses
parent event indices `2000+2(nn-1)` for the baseline trace comparison and
`2001+2(nn-1)` for the mutant trace comparison. Witness-child local events are

```text
0  construct the independent frozen witness input;
1  execute the baseline or mutant operation;
2  serialize the canonical executed trace;
3  close and report resource counters.
```

The earlier owning phase/class in Section 10 labels the protected scientific
definition only. A child operation may accept, reject, or emit a numerical
value exactly as its witness requires; that is not a parent scientific
terminal. Any missing or wrong expected distinction is selected at its P9
parent event and yields `MutationGateFailure`. All scientific comparisons in
one numbered operation are evaluated in the explicit order in Sections 7--9.
This remains a total precedence, including simultaneous source/environment
errors and a scientific failure observed at the same checkpoint as a resource
breach.

## 12. Required future exact-byte implementation contract

Before any run, a new immutable packet must add actual, reproducible values for
all of the following; placeholders, `TBD`, self-generated-at-run values, and
post-hoc freezes are forbidden:

1. repository-relative implementation and test paths with SHA-256 values;
2. exact Python, Pydantic, and pydantic-core versions from the repository lock;
3. a complete numbered primitive-operation manifest and SHA-256;
4. exact strict Pydantic-v2 model source and SHA-256;
5. normalized `model_json_schema()` bytes and SHA-256;
6. one canonical valid fixture, canonical JSON bytes, and SHA-256;
7. the 29-entry mutation fixture bytes and manifest SHA-256;
8. the exact canonicalization function, included/excluded digest domains, and
   digest test vectors;
9. the process-tree watchdog implementation and a bounded self-test hash;
10. a source-hash-before/after protocol that locks this v6 precursor by its
    final SHA-256 in addition to Section 2.

The typed boundary is an output/certificate boundary. It must use frozen
Pydantic-v2 `BaseModel` records, `ConfigDict(extra="forbid",frozen=True,
strict=True,validate_default=True,revalidate_instances="always")`, semantic
`Annotated` constraints, deterministic I/O-free validators, direct
`model_validate_json()` at the raw JSON boundary, and `model_dump_json()` or a
fully specified equivalent canonical serializer. It must test unknown fields,
missing required fields, JSON/Python strictness, frozen assignment, nested
instance revalidation, schema stability, round trip, and digest reconstruction.

This section deliberately supplies no schema or fixture digest: there are no
schema or fixture bytes yet. Consequently this v6 design is not executable and
cannot be promoted as a passed preflight.

## 13. Resource envelope for the later bounded run

The later exact-byte contract may not exceed:

```text
wall                       1200 seconds
aggregate process-tree CPU 9600 CPU-seconds
workers                    exactly 8
aggregate process-tree PSS 6 GiB
one-process RSS            3 GiB
aggregate hardware RSS     12 GiB
swap-in/out delta          exactly zero
scratch plus output disk   512 MiB
canonical JSON             128 MiB
largest allocation         512 MiB
open files                 256
```

The watchdog samples before allocation, every 250 ms, after each child exit,
and after final file close. PSS is the ownership-memory gate; summed RSS is
reported but not substituted for PSS. A breach terminates the process tree and
must still produce the minimal failure ledger specified by the future schema.
No runtime or capacity claim exists before that bounded run.

## 14. Truth boundary and feasibility

The validated exact algebra, counts, digests, signs, weights, support
partitions, simultaneous `C_t(W)` norm, nine-block ownership, arithmetic order,
terminal precedence, and nonclaims from v3 remain unchanged. This repair
replaces target-field equality with independent executed-operation traces and
separates child witness outcomes from the parent P9 verdict. V6 preserves v5's
closure of the two design-level trace gaps left by v4 without claiming those
operations have been implemented or run. The Python/Pydantic boundary
discipline still forces the future implementation to publish one exact schema
rather than treating a minimum model graph as executable.

This design preserves these nonclaims:

- `c2` is the exact globally smooth five-grade B125 projected center, not a
  finite Fourier polynomial and not the full-PDE solution;
- `h0` becomes an exact first signed correction only after all finite, near,
  remote, diagonal, and off-diagonal inclusions pass;
- a future pass concerns one `10^-12` slab and one first recentering only;
- no common later-iterate right inverse, unconditional Carleman no-go, B95
  endpoint trace, continuation bridge, trajectory to T3/T35/T4, singularity,
  blowup, arbitrary-data theorem, or Clay result is claimed.

Feasibility verdict: the repaired mathematics is structurally bounded. The
signed core is 180 real degrees of freedom and the nine-block comparison is a
unit-normalized nonnegative `3x3` Schur calculation with all diagonal and
off-diagonal residuals included exactly once. The decisive unknown is whether
all seven M-matrix gates, the safe all-entry response, and interval widths
close. Capacity appears secondary, but no benchmark has been run. This v6
artifact is only the rigorously specified precursor to a future exact-byte
implementation contract, not an executable certificate.
