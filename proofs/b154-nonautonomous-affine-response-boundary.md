# B154: nonautonomous affine-response boundary

Date: 2026-08-30
Status: exact conditional one-mode theorem; nonautonomous response and adjoint budgets open
Scope: a theorem about the B153 frozen heat corrector after strict attachment to
the sealed B153 source, plus exact design identities for two possible replacement
centers; no validated trajectory, affine response, adjoint enclosure, endpoint, or
regularity result

## 1. Conditional theorem

Use the unit-viscosity Fourier convention

```text
u_t=-Lambda u+Q(u,u),       (Lambda u)_k=|k|^2 u_k,
T4=1/2500000,
||f||_2^2=sum_k |f_k|^2.
```

The coefficient sum contains both members of every Hermitian pair. There are no
hidden `2 pi`, half-lattice, or extra pair factors.

Let an attached B153 certificate be strictly revalidated with

```text
schema  = b153-jet-closed-heat-corrector-boundary-v1,
outcome = exact_jet_closed_heat_corrector_boundary,
digest  = 134e2ebbe437b7aabe204c9c69ab1b6323704cd77fec16d506d7cf03e2d0549e.
```

The attachment must reconstruct the exact B56 launch, the jets

```text
J0=U0,
J1=-Lambda U0+Q(U0,U0),
J2=-Lambda J1+Q(J1,U0)+Q(U0,J1),
```

the 680-mode set

```text
F1+=supp(J0,J1) union {+/-r_d: |d|<=5},
```

and the complete omitted field

```text
S1=P_(F1+ perp) J2.
```

In particular, it must recover all 6,810 `S1` rows and the field digest

```text
073bb6831b113c36a1158fc48a6ff2857e82282dc9010ae438adfde0bc52afef.
```

It must then extract the coefficient below from that reconstructed field. A
copied coefficient or a trusted Boolean is not an attachment.

Under this source-attachment hypothesis, define the B153 heat corrector by

```text
(partial_t+Lambda)Y1=t S1,       Y1(0)=0,
h=Y1+rho,                         h=(I-P_(F1+))u.
```

Then, for every Leray--Hopf solution launched from the exact B56 datum,

```text
||Y1(T4)||_2>1800000000,
||rho(T4)||_2>1799131723.                              (1)
```

Equivalently, the following precisely defined predicate is false:

```text
SmallL2RemainderAroundY1
    := [||rho(T4)||_2<=1799131723].                     (2)
```

This is the only route rejection proved here.

## 2. Exact one-mode proof

Take

```text
k*=(-13182,0,0),       a=|k*|^2=173765124.
```

The attached exact reconstruction gives the real transverse coefficient

```text
(S1)_(k*)=
(0,
 -12923474718064708791504788622401157069411153938014632000
  /15835395825780528276922761279529,
 0).                                                     (3)
```

Therefore, writing `N/D=|(S1)_(k*)|^2`,

```text
N=
167016198788457704386093125102768813885151118465507527171343340043998928384766770465212155852841846095424000000,

D=
250759760959147379060963500017726383851042137303005997274461841. (4)
```

The fraction is reduced. The SHA-256 digest of its canonical
`numerator/denominator` text is

```text
ec5cf2581c40c1e0d68c205503fb6b82ae76250d2f86da961e5184e0612941bd.
```

For any `a>0`, direct integration gives

```text
K_a(t)=integral_0^t exp[-a(t-s)]s ds
      =(a t-1+exp(-a t))/a^2.                           (5)
```

Indeed, `K_a(0)=0` and differentiation gives `K_a'+a K_a=t`.
Furthermore `K_a(t)>=0` because `exp(-x)>=1-x`. At `T4`,

```text
a T4=43441281/625000>1
```

and strict positivity of the exponential yields

```text
K_a(T4)>(a T4-1)/a^2
       =42816281/(625000 a^2).                          (6)
```

Thus

```text
(Y1)_(k*)(t)=(S1)_(k*) K_a(t)
```

and the contribution of this single mode obeys

```text
|(Y1)_(k*)(T4)|^2
>L*:=(N/D)[42816281/(625000 a^2)]^2.                   (7)
```

Reduction of (7) gives

```text
L*=
108810556359570699063438218467603728027864994077267985954032714934235808519069476569611961
/
31736782246392090162403192970993495456147520502411696530049076751562500. (8)
```

The SHA-256 digest of the canonical fraction text in (8) is

```text
44d5b2a867bab08d3c0b4cc86921f6b398e895da8c22cef3fd665de601c2a2a6.
```

The comparison with `1800000000^2` uses integers only. After multiplication
by the positive denominator, it is exactly

```text
N*42816281^2
  >1800000000^2*D*(625000*a^2)^2.                      (9)
```

The left side minus the right side in (9) is

```text
16836513783165735537536547751524276510086620001759968797753371658674137626670805015882548753277102255045759289263782464000000,
```

which is a positive integer. Equations (6)--(9) prove

```text
||Y1(T4)||_2^2
 >=|(Y1)_(k*)(T4)|^2
 >L*
 >1800000000^2.                                        (10)
```

No Hermitian-pair factor is used in (10); `k*` alone proves it. The partner
mode supplies another equal contribution but is unnecessary.

For the B56 launch, the Leray--Hopf energy inequality supplies

```text
||u(T4)||_2<868277.
```

Because `P_(F1+)` is an orthogonal Fourier projection,

```text
||h(T4)||_2=||(I-P_(F1+))u(T4)||_2<=||u(T4)||_2<868277. (11)
```

Finally, `rho=h-Y1` and the reverse triangle inequality give

```text
||rho(T4)||_2
 >=||Y1(T4)||_2-||h(T4)||_2
 >1800000000-868277
 =1799131723,                                           (12)
```

which proves (1)--(2).

## 3. Source boundary

The B153 mathematical digest owns the complete `S1` field, its support and
rate ledgers, and the exact modewise heat-corrector formula. It does not expose
the individual coefficient (3) as an independently validated B154 field. A
future executable B154 packet must therefore consume and strictly revalidate
the B153 certificate, reconstruct `S1`, extract (3), and rerun (4)--(12).
Until that executable attachment exists, this document is an exact conditional
theorem boundary rather than a B154 certificate seal.

The source bytes used for this boundary are:

| artifact | SHA-256 |
| --- | --- |
| [src/ns_persistence/certification/jet_closed_heat_corrector_boundary.py](../src/ns_persistence/certification/jet_closed_heat_corrector_boundary.py) | `85cd22fda3b107d8129fb2bd76673c7bd6e81b3fd3c6df1f23fb2c6076663ce1` |
| [tests/test_b153_jet_closed_heat_corrector_boundary.py](../tests/test_b153_jet_closed_heat_corrector_boundary.py) | `5e811ef2d3e7a64af0d1ea721943671bed6befd3b2281b6b8897b951d138f2a4` |
| [research/b153-jet-closed-heat-corrector-preflight.md](../research/b153-jet-closed-heat-corrector-preflight.md) | `7edcaf7992b6c47cf9c0332dd8a760126095fb8b09bccf6e7a17071b24f747a2` |
| [research/b154-nonautonomous-affine-response-preflight.md](../research/b154-nonautonomous-affine-response-preflight.md) | `18dc7cbce8045c19b2b04f0ec146e49c7135e094bc8fc3515c5b2612dd036490` |
| [proofs/b56-attenuated-two-scale-launch.md](b56-attenuated-two-scale-launch.md) | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| [tests/test_b56_attenuated_two_scale_launch.py](../tests/test_b56_attenuated_two_scale_launch.py) | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| [proofs/b122-2d3c-linearized-shear-recenter.md](b122-2d3c-linearized-shear-recenter.md) | `37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82` |
| [tests/test_b122_2d3c_linearized_shear_recenter.py](../tests/test_b122_2d3c_linearized_shear_recenter.py) | `ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55` |
| [proofs/b151-off-ladder-fock-obstruction.md](b151-off-ladder-fock-obstruction.md) | `4e0411ba0704a7efdf0f0bd10bca612a4befe18d2c6dad5f52e605e9429ad6a6` |

The B153 test boundary owns its transitive B152 and launch locks. The table
above records the direct mathematical inputs to this proof; it is not a
substitute for executable source-lock tests.

## 4. Projected-center theorem-design identity

Let `P=P_(F1+)` and define the finite Hermitian Galerkin center

```text
c_F'=-Lambda c_F+P Q(c_F,c_F),       c_F(0)=U0.         (13)
```

Set

```text
v_F=u-c_F,
d_F=(I-P)Q(c_F,c_F),
L_F(t)w=-Lambda w+Q(c_F,w)+Q(w,c_F).                    (14)
```

Direct substitution gives the exact algebraic identity

```text
v_F'=L_F(t)v_F+d_F+Q(v_F,v_F),       v_F(0)=0.          (15)
```

The corresponding affine response and remainder are designed by

```text
y_F'=L_F(t)y_F+d_F,       y_F(0)=0,
y_F(t)=integral_0^t U_F(t,s)d_F(s) ds,

rho_F=v_F-y_F,
rho_F'=L_F(t)rho_F+Q(y_F+rho_F,y_F+rho_F),
rho_F(0)=0.                                              (16)
```

Equations (13)--(16) define the intended objects and are exact whenever those
objects are constructed in a class that permits the displayed operations.
They do not validate a numerical trajectory, an evolution-family enclosure,
an affine-response bound, or a remainder tube.

## 5. B122 affine theorem-design identity

Use the exact B56 split `U0=P0+S0` and the B122 triangular center

```text
p'=-Lambda p+Q(p,p),                 p(0)=P0,
b'=-Lambda b+Q(p,b)+Q(b,p),          b(0)=S0,
c_122=p+b.                                                (17)
```

B122 proves the analytic existence of these center fields and the exact
identity

```text
c_122'=-Lambda c_122+Q(c_122,c_122)-Q(b,b).             (18)
```

Define

```text
v_122=u-c_122,
d_122=Q(b,b),
L_122(t)w=-Lambda w+Q(c_122,w)+Q(w,c_122).              (19)
```

Then direct substitution gives

```text
v_122'=L_122(t)v_122+d_122+Q(v_122,v_122),
v_122(0)=0.                                              (20)
```

Define `y_122` and `rho_122` by the same affine equations as (16), with
`F` replaced by `122`. These are exact theorem-design identities. No directed
enclosure of `p`, `b`, `c_122`, `y_122`, or `rho_122` is asserted here, and
no smallness of `Q(b,b)` follows from (17)--(20).

## 6. Common adjoint theorem-design identity

For either center, abbreviate

```text
v=u-c,
v'=L_c(t)v+d_c+Q(v,v),       v(0)=0.                    (21)
```

Given a smooth finite-support terminal covector `g`, the designed backward
adjoint is

```text
-psi_c'=L_c(t)^*psi_c,       psi_c(T4)=g.               (22)
```

On a smooth finite cylinder, differentiating the real pairing

```text
[f,g]_R=Re sum_k conj(f_k) dot g_k
```

and integrating yields

```text
[g,v(T4)]_R
=integral_0^T4 [psi_c,d_c]_R dt
 +integral_0^T4 [psi_c,Q(v,v)]_R dt.                   (23)
```

Equivalently, if the affine response is legally constructed,

```text
[g,y_c(T4)]_R=integral_0^T4 [psi_c,d_c]_R dt,

[g,rho_c(T4)]_R
=integral_0^T4 [psi_c,Q(y_c+rho_c,y_c+rho_c)]_R dt.     (24)
```

The full endpoint identity is

```text
[g,u(T4)]_R
=[g,c(T4)]_R
 +integral_0^T4 [psi_c,d_c]_R dt
 +integral_0^T4 [psi_c,Q(v,v)]_R dt.                   (25)
```

Equations (22)--(25) are the intended signed certificate identity, not a
completed infinite-dimensional theorem in this packet. Promotion requires a
finite/infinite adjoint split, directed bounds, and a cylinder-limit argument
that dominates every omitted interaction without assuming strong existence of
the unknown three-dimensional solution.

## 7. Open flags and strict nonclaims

Only the conditional one-mode result (1)--(2) is promoted. All of the
following remain open:

```text
ProjectedCenterTrajectoryEnclosed     = false
B122CenterTrajectoryEnclosed          = false
AffineResponseEnclosed                = false
AdjointEvolutionEnclosed              = false
AdjointCylinderPassageProved          = false
ActualHistoryRemainderTubeProved      = false
SignedCenterBudgetProved              = false
SignedAffineBudgetProved              = false
SignedNonlinearBudgetProved           = false
EndpointTargetBoundProved             = false
B151ActionGateProved                   = false
B146ImprovementProved                  = false
StrongExistenceThroughT4Proved         = false
UniquenessThroughT4Proved              = false
ContinuationProved                     = false
GlobalRegularityProved                 = false
ArbitraryDataRegularityProved          = false
ClayProblemSolved                      = false
```

The theorem does not say that the actual tail is large. It does not reject
the B153 heat kernel, the 680-mode support, the projected center, the B122
center, a nonautonomous affine response, or a signed adjoint route. It says
only that extending the frozen launch source `t S1` through `T4` produces a
corrector so large that the exact remainder `h-Y1` cannot be small in
coefficient `L2`. The required cancellation is algebraic evidence against
`SmallL2RemainderAroundY1`, not evidence of singularity or regularity.
