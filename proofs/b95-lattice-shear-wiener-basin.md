# B95: invariant-lattice shear Wiener basin

## Theorem and exact scope

Let viscosity be one on `T^3=(R/2pi Z)^3` and use

```text
B(v,w)=P[v cross curl(w)],
Q(v,w)=(B(v,w)+B(w,v))/2.
```

Thus the equation is `u_t-Delta u=Q(u,u)`, with `Q(u,u)=B(u,u)`. Let `u` be a Hermitian,
mean-zero, divergence-free positive-time mild solution on a maximal interval `[t0,T_max)` whose
Fourier support lies in the rank-three sublattice

```text
Gamma=span_Z{(-46,9,0),(9,46,0),(0,0,1)}.                (1)
```

At a handoff time `t0`, put `S=M_xy u`, `q=(I-M_xy)u` and define

```text
A0=sum_m |S_(0,0,m)(t0)|_2,
D0=sum_m |m| |S_(0,0,m)(t0)|_2,
R0=sum_(k_h !=0)|q_k(t0)|_2.                              (2)
```

Assume these are finite Wiener-continuous traces at `t0`. This holds, in particular, at a
positive-time analytic handoff. If there is a rational `0<c<1` such that

```text
c
 +(A0+R0+R0^2/(23c))/23
 +2(D0+4R0^2/c)/2197
 <1,                                                       (3)
```

then the solution continues globally and, for every `t>=t0`,

```text
R(t)<=R0 exp[-2197c(t-t0)],
A(t)<=A0+R0^2/(23c),
D(t)<=D0+4R0^2/c.                                         (4)
```

Here `A,D,R` are the time-dependent versions of (2). The conclusion is a conditional global basin
theorem for lattice-supported data, not a global theorem for arbitrary periodic data.

An exact rational corollary is

```text
A0<=3,       D0<=4,       R0<=4.                          (5)
```

Under (5), (3) holds with `c=1/2`, so the solution continues globally and

```text
A(t)<=101/23,       D(t)<=132,
R(t)<=4 exp[-2197(t-t0)/2].                               (6)
```

## Frozen provenance

The frozen datum and exact Fourier conventions inspected for this theorem are:

```text
proofs/b56-attenuated-two-scale-launch.md
  6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
tests/test_b56_attenuated_two_scale_launch.py
  18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
tests/test_finite_support_clean_edge_obstruction.py
  a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
proofs/b93-positive-terminal-radius-two-slab.md
  c5669afd0861ec853449a2cef3eb38ef915d8d9180b17405291f5f5599d8064c
tests/test_b93_positive_terminal_radius_two_slab.py
  52f1e8cd5517444893e3ee9c3c688d9676b2386f4724d313423c17fb012b8477
```

The repaired scratch derivation was

```text
/tmp/b94_dissipative_or_mode_resolved_route.md
  cf79d0340652d3416819f1d6a489b3737fcba46a0bb4e0461ce4bcfc9e6af93b.
```

That scratch file is provenance only. The theorem and proof are complete below and do not depend
on the continued existence of any `/tmp` artifact.

## Rank-three lattice invariance and gap

Write

```text
b1=(-46,9,0),       b2=(9,46,0),       b3=(0,0,1).
```

These are linearly independent integer vectors and

```text
det[b1 b2 b3]=-2197,
b1 dot b2=0,
|b1|^2=|b2|^2=2197.                                      (7)
```

Thus `Gamma` has rank three and index `2197` in `Z^3`. Every `k in Gamma` has a unique
representation

```text
k=a b1+b b2+m b3,
|k_h|^2=2197(a^2+b^2).                                   (8)
```

In particular,

```text
k_h !=0  implies  |k|^2>=|k_h|^2>=2197.                  (9)
```

Heat flow is diagonal in `k`, Leray projection does not change `k`, and every quadratic Fourier
output has wave number `p+r`. Since `Gamma` is closed under addition and negation, the heat and
nonlinear terms preserve it. A mild solution constructed in the closed `Gamma` coefficient space
therefore remains there; uniqueness identifies it with the ambient-space solution.

The exact B56 launch is supported in `Gamma`. This proves invariance for its solution, but it does
not prove that a later B56/B93 handoff satisfies the numerical gate (5).

## Exact shear and complement equations

Let `M=M_xy` average the horizontal variables. Since `u` is divergence free and has zero spatial
mean, every nonzero coefficient of `S=Mu` has wave number `(0,0,m)` with `m!=0` and has zero third
component. Hence `S` is a horizontal shear depending only on `z`, and

```text
Q(S,S)=0.                                                 (10)
```

A cross interaction between a horizontal-mean mode and a non-horizontal mode is still
non-horizontal, so

```text
M Q(S,q)=0.                                               (11)
```

Expanding `Q(S+q,S+q)` gives

```text
S_t-Delta S = M Q(q,q),
q_t-Delta q =2(I-M)Q(S,q)+(I-M)Q(q,q).                    (12)
```

For divergence-free inputs, the paired rotational term is

```text
Q(v,w)=-(1/2)P div(v tensor w+w tensor v).
```

The Euclidean norm of the Leray projector is at most one. Relabeling the ordered convolution in
the second tensor term removes the apparent factor two and gives

```text
|Q(v,w)_k|_2
 <=|k| sum_(p+r=k)|v_p|_2|w_r|_2.                         (13)
```

At `k=0`, the output derivative makes the coefficient zero.

## Coefficient-Wiener inequalities

For `t>=t0`, define

```text
A =sum_m |S_(0,0,m)|_2,
D =sum_m |m| |S_(0,0,m)|_2,
R =sum_(k_h !=0)|q_k|_2,
R1=sum_(k_h !=0)|k| |q_k|_2,
R2=sum_(k_h !=0)|k|^2 |q_k|_2.                            (14)
```

The lattice gap gives exact integer bounds

```text
R<=R2/2197,       R1<=R2/46,                              (15)
```

because `46^2<2197` and every non-horizontal mode has `|k|>=sqrt(2197)>46`.

For finite Fourier sums, apply (13), `|p+r|<=|p|+|r|`, and
`(|p|+|r|)^2<=2|p|^2+2|r|^2`. The upper right Dini derivatives satisfy

```text
D^+A <=-A+2R R1,
D^+D <=-D+4R R2,
D^+R <=-R2+2A R1+2D R+2R R1
      <=-[1-(A+R)/23-2D/2197]R2.                         (16)
```

The factors are fixed by the ordered Fourier algebra:

- `2Q(S,q)` contributes `2A R1+2D R`;
- `Q(q,q)` contributes `2R R1` to the complement;
- the shear derivative adds a second output factor and contributes `4R R2` to `D`.

Thus `D` is not bounded by silently differentiating an `A` estimate.

## Smoothing and finite-cutoff passage

No derivative of an infinite coefficient sum at `t0` is assumed. Fix `epsilon>0`, put
`s=t0+epsilon`, and take a compact interval

```text
[s,T] subset (t0,T_max).                                  (17)
```

Parabolic smoothing makes the coefficient sums in (14), the heat dissipations, and the nonlinear
ordered-convolution majorants absolutely summable on (17). For a Fourier cutoff `N`, restrict the
output modes in `A,D,R` to `|k|<=N`. Coefficientwise upper-Dini differentiation gives

```text
D^+A_N
 <=-sum_(|m|<=N)m^2|S_m|_2+N_(A,N),

D^+D_N
 <=-sum_(|m|<=N)|m|^3|S_m|_2+N_(D,N),

D^+R_N
 <=-R_(2,N)+N_(R,N).                                      (18)
```

Bound the restricted nonlinear output sums by the nonnegative majorants used in deriving (16).
As `N` increases, each majorant and each dissipation sum increases to its full absolutely
convergent value. Integrate (18) on `[s,t]` and apply monotone convergence separately to those
nonnegative terms. This proves the integrated upper-Dini form of (16) on every interval (17).

The separate `D_N` line is essential: its coefficient weight is `|m|`, its heat dissipation has
weight `|m|^3`, and its nonlinear limit is exactly `4R R2`.

At the positive-time handoff, `A,D,R` have Wiener-continuous right traces. Thus the strict gate
below persists at `t0+epsilon` for every sufficiently small `epsilon`. Apply the cutoff argument
there and let `epsilon` decrease to zero in the integrated inequalities. This recovers
`A0,D0,R0` without assuming termwise differentiability at `t0`.

## Strict first-exit bootstrap

Define

```text
G(t)=1-(A(t)+R(t))/23-2D(t)/2197.                         (19)
```

Fix `c` from (3). At `s=t0+epsilon`, write `A_s=A(s)`, `D_s=D(s)`, and `R_s=R(s)`. Right
continuity and strictness of (3) imply

```text
c
 +(A_s+R_s+R_s^2/(23c))/23
 +2(D_s+4R_s^2/c)/2197
 <1                                                        (20)
```

for every sufficiently small `epsilon`.

Suppose provisionally that `G>=c` on `[s,t]`. Equations (16) and (15) give

```text
R(t)<=R_s,
integral_s^t R2<=R_s/c,
A(t)<=A_s+R_s^2/(23c),
D(t)<=D_s+4R_s^2/c.                                       (21)
```

If `tau` were the first time at which `G` reached `c`, then before `tau`, (20)--(21) would give

```text
G(t)
 >=1-[A_s+R_s+R_s^2/(23c)]/23
      -2[D_s+4R_s^2/c]/2197
 >c.                                                       (22)
```

The smoothed sums, including `D`, are continuous, so (22) contradicts a first exit. Letting
`epsilon` decrease to zero yields

```text
R(t)<=R0,
integral_(t0)^t R2<=R0/c,
A(t)<=A0+R0^2/(23c),
D(t)<=D0+4R0^2/c.                                         (23)
```

Finally, (16) and `R2>=2197R` give

```text
D^+R<=-cR2<=-2197cR,
R(t)<=R0 exp[-2197c(t-t0)].                               (24)
```

This proves (4) for as long as the mild solution exists.

## Uniform restart and exclusion of a finite maximal time

The unweighted coefficient-Wiener norm is exactly `||u(t)||_A=A(t)+R(t)`. For the general gate,
(23) gives

```text
||u(t)||_A<=K:=A0+R0+R0^2/(23c).                          (25)
```

The zero-radius heat bilinear estimate is

```text
beta(h)<sqrt(3h/4).                                       (26)
```

Starting from any datum of norm at most `K`, let `H` be its heat evolution and solve for an error
`e` in the ball `||e||<=K`. Every candidate `H+e` has norm at most `2K`. Both self-mapping and
contraction follow from

```text
4K beta(h)<1.                                             (27)
```

Thus any fixed `h_*` with `12K^2h_*<1` is a uniform restart interval. If `T_max<infinity`, choose
a time less than `h_*` before `T_max` and restart there. Uniqueness glues the new solution to the
old one and extends it past `T_max`, a contradiction. The bound (25) proves global continuation.

For (5), use `c=1/2`. The worst-case bounds are

```text
Amax=3+4^2/(23/2)=101/23,
Dmax=4+8(4^2)=132,
K=Amax+4=193/23.                                          (28)
```

The bracket used by the bootstrap is

```text
(Amax+4)/23+2Dmax/2197
 =193/529+264/2197
 =563677/1162213,

1/2-563677/1162213
 =34859/2324426>0.                                        (29)
```

So (3) is strict at the full corner of (5). A concrete uniform restart is `h_*=1/1000`, because

```text
[4K sqrt(3h_*/4)]^2
 =3K^2/250
 =111747/132250<1,
1-111747/132250=20503/132250>0.                           (30)
```

This completes the proof.

## Relation to the frozen datum and nonclaims

The original four heat-shear modes obey

```text
A_shear(0)=22/9<3,
D_shear(0)=26/9<4.
```

That does not control the non-horizontal norm `R`. Neither B93 nor this proof certifies `R<=4` at
any handoff for the frozen B56 datum. Entry requires a separate full-tail, outward-rounded bridge
including every truncation, time-discretization, and roundoff error.

This theorem does not prove that B56 or B93 enters the basin, does not append a third slab to B93,
does not validate a numerical trajectory, and does not claim optimal constants. It does not prove
global regularity for arbitrary data, a blowup or singularity result, or a Clay Millennium problem
solution.
