# B154 nonautonomous affine-response preflight

Date: 2026-08-30
Status: open
Scope: exact-rational and high-precision feasibility test of the B153
`F1+` heat corrector, followed by theorem design for two nonautonomous center
and adjoint routes; no validated center evolution, reachable tube, endpoint,
or regularity theorem

## Result

The proposed 6,810-row B153 corrector

```text
(partial_t+Lambda)Y1=t S1,       Y1(0)=0
```

is not a perturbative `L2` center through `T4`. One exact mode alone proves

```text
||Y1(T4)||_2>1,800,000,000.
```

The Leray--Hopf energy cap for the actual tail is strictly below `868277`.
Consequently, if

```text
h=Y1+rho,
```

then exact reverse-triangle arithmetic forces

```text
||rho(T4)||_2>1,799,131,723.                              (1)
```

This rejects `Y1` as a small-remainder `L2` representation. It does not
reject the exact heat kernel, the `F1+` core, a signed adjoint calculation, or
a nonautonomous response driven by the actual finite-center history. The
large number comes from extending the launch Taylor forcing `t S1` over the
whole horizon after its true decay, rotation, and nonlinear cancellation
have been discarded.

The clean next comparison is between two centers under one common signed
adjoint gate:

1. the 680-mode projected center on `F1+`; and
2. the sealed B122 triangular center `c=p+b`, where `p` owns the autonomous
   grade-zero 2D3C evolution and `b` owns its exact linearized shear response.

The dominant `Y1` pair has vertical grade zero, so the B122 representation is
particularly relevant. B122 does not close the full correction: its exact
source is `Q(b,b)`.

## Evidence labels

This open preflight uses three labels.

- `ExactReplayUnsealed` means that rational reconstruction and integer
  cross-multiplication were completed against the recorded bytes below, but
  no B154 executable certificate yet rehashes and reconstructs them.
- `HighPrecisionNumerical` means a Decimal evaluation used for route
  selection. It is not a directed interval and has no theorem truth effect.
- `OpenDesign` means an exact identity or proposed certificate gate whose
  required quantitative enclosure has not been built.

The exact obstruction in Sections 2--3 is conditional only on replaying the
declared `S1` coefficient from the recorded source convention. The endpoint
norms and concentration percentages in Section 4 remain numerical.

## 1. Conventions and recorded dependencies

Retain the unit-viscosity Fourier equation

```text
u_t=-Lambda u+Q(u,u),       (Lambda u)_k=|k|^2 u_k,
T4=1/2500000.
```

The bilinear map is the complete B144 symmetric rotational convolution,
including both ordered interactions, exact curl, exact Leray projection, and
Gaussian-rational coefficients. Fields are mean zero, transverse, and
Hermitian. The real pairing and homogeneous coefficient norms are

```text
[f,g]_R=Re sum_k conj(f_k) dot g_k,
||f||_2^2=sum_k |f_k|^2,
||f||_(H1dot)^2=sum_k |k|^2 |f_k|^2,
||f||_(H-1dot)^2=sum_k |f_k|^2/|k|^2.                    (2)
```

There are no hidden `2 pi`, half-lattice, or Hermitian-pair factors in (2).
Both `k` and `-k` occur in the coefficient sum.

Let

```text
J0=U0,
J1=-Lambda U0+Q(U0,U0),
J2=-Lambda J1+Q(J1,U0)+Q(U0,J1),

C5={+/-r_d: |d|<=5},
F1+=supp(J0,J1) union C5,
P=P_(F1+),
S1=(I-P)J2.                                             (3)
```

The current exact replay records

```text
|F1+|=680,
F1+ support digest=
34f1596bd70c1fb6ce734268acdbab6a2fb6bdaba0611875264c10bccff076ce,

|S1|=6810,
S1 field digest=
073bb6831b113c36a1158fc48a6ff2857e82282dc9010ae438adfde0bc52afef,
S1 support digest=
460d009766c60d6e5e82d6b8dd999384e5200f4b25bebef8178ac8529e80b977,
S1 rate digest=
c1821e43f5dc741106edab732cd05c7c7758e8ed6afc3c2bb3b19765ccf90d97,
248261<=|k|^2<=5019881364 on supp(S1).                    (4)
```

These are `ExactReplayUnsealed` outputs, not a B154 seal.

The replay and route design used the following bytes. A future executable
must rehash its complete transitive dependency set rather than trusting this
table.

| artifact | SHA-256 |
| --- | --- |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `tests/test_finite_support_clean_edge_obstruction.py` | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |
| `tests/test_moving_normal_residual_sign_obstruction.py` | `c446f4c81e1606368e12cbc6986fe23148d1938e7373693e786d69c7361b671a` |
| `tests/test_balanced_multiseed_second_jet_obstruction.py` | `da88dd6141299b94606a6ba77fdf4868b2b2ad46a5e58114b77022a2bbf5cc5d` |
| `src/ns_persistence/certification/reachable_fock_jet_boundary.py` | `46106fa4b2fffa7a54331d5e9960a7b38d45859d8edf74fd9476f855a38b6dd3` |
| `research/b153-jet-closed-heat-corrector-preflight.md` | `117b7eb704c18cc20ea3c2dc3bb4325be9f24c7723cbc99a0187a792695d74b0` |
| `proofs/b151-off-ladder-fock-obstruction.md` | `4e0411ba0704a7efdf0f0bd10bca612a4befe18d2c6dad5f52e605e9429ad6a6` |
| `src/ns_persistence/certification/fock_residual_obstruction.py` | `b56ce9e48869b6cd7213f3f40cc8d7f0d483a13463605899d86bd826a69e3714` |
| `proofs/b122-2d3c-linearized-shear-recenter.md` | `37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82` |
| `tests/test_b122_2d3c_linearized_shear_recenter.py` | `ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55` |
| `research/b122-final-certificate-review.md` | `186d8b751f038cc162c39b5dce1c1274812a3f8b8cc0885a35dd21ebb592bcd2` |

## 2. Exact dominant coefficient and heat kernel

Take

```text
k*=(-13182,0,0),       a=|k*|^2=173765124.
```

This mode lies outside `F1+`. The complete ordered-convolution reconstruction
of (3) gives the exact real transverse coefficient

```text
(S1)_(k*)=
(0,
 -12923474718064708791504788622401157069411153938014632000
  /15835395825780528276922761279529,
 0).                                                       (5)
```

Therefore

```text
|(S1)_(k*)|^2=
167016198788457704386093125102768813885151118465507527171343340043998928384766770465212155852841846095424000000
/
250759760959147379060963500017726383851042137303005997274461841. (6)
```

The fraction in (6) is reduced. The SHA-256 digest of its canonical
`numerator/denominator` text is

```text
ec5cf2581c40c1e0d68c205503fb6b82ae76250d2f86da961e5184e0612941bd.
```

For any positive heat rate `a`, the response to the scalar source `t` is

```text
K_a(t)=integral_0^t exp[-a(t-s)]s ds
      =(a t-1+exp(-a t))/a^2.                            (7)
```

Direct differentiation verifies

```text
K_a(0)=0,
K_a'(t)+a K_a(t)=t,
K_a(t)>=0.
```

The last inequality follows from `exp(-x)>=1-x`. At `T4`, positivity of the
exponential also gives the strict lower bound

```text
K_a(T4)>(a T4-1)/a^2,                                   (8)
```

because

```text
a T4=43441281/625000>1.
```

Thus the modewise corrector formula and its sign are

```text
(Y1)_k(t)=(S1)_k K_(|k|^2)(t)
          =(S1)_k[|k|^2 t-1+exp(-|k|^2t)]/|k|^4.        (9)
```

Equations (7)--(9) use `Lambda=-Delta`; changing to a negative heat-rate
convention would invalidate the calculation.

## 3. Exact one-mode lower bound and forced cancellation

Define the exact rational lower contribution

```text
L*=|(S1)_(k*)|^2[(a T4-1)/a^2]^2.                       (10)
```

The SHA-256 digest of the reduced canonical fraction text for `L*` is

```text
44d5b2a867bab08d3c0b4cc86921f6b398e895da8c22cef3fd665de601c2a2a6.
```

Exact integer cross-multiplication gives

```text
L*>(1800000000)^2
```

and, by (8)--(10),

```text
||Y1(T4)||_2^2>=|(Y1)_(k*)(T4)|^2>L*>(1800000000)^2.
```

No Hermitian factor is needed for this inequality; the single displayed
mode suffices. Its partner gives a second equal contribution.

For any Leray--Hopf solution launched from B56, the energy inequality and the
strict launch square bound give

```text
||h(T4)||_2<=||u(T4)||_2<868277.                         (11)
```

If the B153 decomposition `h=Y1+rho` is used, (10)--(11) imply

```text
||rho(T4)||_2
>=||Y1(T4)||_2-||h(T4)||_2
>1800000000-868277
=1799131723.                                             (12)
```

This is the exact `ExactReplayUnsealed` viability failure. It is stronger
than observing a large raw jet norm: it includes the exact positive heat
kernel through `T4`. It rejects only a small-`L2` remainder centered at this
particular `Y1`.

## 4. High-precision endpoint diagnostics

The complete 6,810-row sum was evaluated twice:

1. at 90 Decimal digits using (7); and
2. at 60 Decimal digits using the algebraically equivalent kernel
   `T4/a-(1-exp(-a T4))/a^2`.

The two runs agreed through every displayed common digit. These are
`HighPrecisionNumerical` values, not outward-rounded enclosures.

| quantity | 90-digit working-precision replay |
| --- | ---: |
| `||Y1(T4)||_2^2` | `9219629713372870695.728332589024885184480413184298952788298336...` |
| `||Y1(T4)||_2` | `3036384315.82249988010029398012153267417352409192686945287480...` |
| `||Y1(T4)||_(H1dot)^2` | `1872589975966852453433084179.403235915244762406732565607391...` |
| `||Y1(T4)||_(H1dot)` | `43273432680651.2133142918961591207522310017423211248824318...` |
| `||Y1(T4)||_(H-1dot)^2` | `51092672207.6256675614376914832969096073631826218610678095...` |
| `||Y1(T4)||_(H-1dot)` | `226036.882405561565384178118698416496347704975805723697638...` |

The independent 60-digit working-precision replay returned the same displayed
prefixes:

| quantity | independent 60-digit replay |
| --- | ---: |
| `||Y1(T4)||_2^2` | `9219629713372870695.728332589024885184480413184298952788...` |
| `||Y1(T4)||_2` | `3036384315.82249988010029398012153267417352409192686945...` |
| `||Y1(T4)||_(H1dot)^2` | `1872589975966852453433084179.40323591524476240673256560...` |
| `||Y1(T4)||_(H1dot)` | `43273432680651.2133142918961591207522310017423211248824...` |
| `||Y1(T4)||_(H-1dot)^2` | `51092672207.6256675614376914832969096073631826218610678...` |
| `||Y1(T4)||_(H-1dot)` | `226036.882405561565384178118698416496347704975805723698...` |

The numerical scale ratios are

```text
||Y1(T4)||_2/868277
=3497.02262736718798275...,

||Y1(T4)||_2^2/868277^2
=12229167.2563181104972....                              (13)
```

The endpoint mass is strongly concentrated:

```text
k=(-13182,0,0): 37.18730107641127... percent of ||Y1||_2^2,
k=( 13182,0,0): 37.18730107641127... percent of ||Y1||_2^2,
the Hermitian pair: 74.37460215282254... percent,
the ten largest rows: 97.586528875190208... percent.      (14)
```

The pair in (14) is vertical grade zero. Numerically, cancellation down to the
energy cap would leave at most

```text
868277/||Y1(T4)||_2=0.000285957543475...,
```

so the compensating remainder would need to remove more than
`99.9714042456525...` percent of the corrector in relative `L2` size. The
comparatively modest numerical `H-1dot` norm does not repair an `L2` energy or
nonlinear-remainder argument.

## 5. Why the Taylor-forcing center becomes enormous

The B153 delayed-onset identity is locally correct. Because `P` contains
`J0` and `J1`, the true tail obeys

```text
h(0)=h'(0)=0,
h''(0)=S1,
h(t)=t^2 S1/2+O(t^3).                                   (15)
```

The corrector (9) has the same launch jet because

```text
K_a(t)=t^2/2-a t^3/6+O(t^4).
```

What fails is not the launch matching or the heat integration. The frozen
source `t S1` continues to grow linearly until `T4`. For the dominant mode,
`a T4=43441281/625000`, so the kernel has long left its quadratic launch
regime. The full off-core nonlinear forcing is `(I-P)Q(u,u)`. Its
finite--finite component is

```text
(I-P)Q(Pu,Pu),                                           (16)
```

whose coefficients inherit heat decay, nonlinear movement of the retained
modes, and signed phase changes; the remaining finite--tail and tail--tail
terms supply feedback. Replacing the complete history over the whole interval
by the first derivative of (16) at zero removes precisely those cancellations.
The gigantic `rho` in (12) is therefore an expected algebraic compensation
for an artificial forcing history, not evidence that the actual tail is
gigantic.

This also explains why promoting more raw Taylor jets is not automatically a
repair. A useful center should follow the decaying nonlinear history, or the
certificate should transpose that history against the target adjoint before
taking absolute values.

## 6. Exact projected-center affine response

The smallest finite candidate keeps the same `F1+` projector but evolves its
state rather than freezing its launch derivative. Let `c_F` solve the
Hermitian Galerkin system

```text
c_F'=-Lambda c_F+P Q(c_F,c_F),       c_F(0)=U0.          (17)
```

Define

```text
v_F=u-c_F,
d_F=(I-P)Q(c_F,c_F),
L_F(t)w=-Lambda w+Q(c_F,w)+Q(w,c_F).                     (18)
```

Direct substitution gives the exact distributional identity

```text
v_F'=L_F(t)v_F+d_F+Q(v_F,v_F),       v_F(0)=0.           (19)
```

The nonautonomous affine response is

```text
y_F'=L_F(t)y_F+d_F,       y_F(0)=0,

y_F(t)=integral_0^t U_F(t,s)d_F(s) ds,                  (20)
```

where `U_F` is the evolution family generated by `L_F`. With
`rho_F=v_F-y_F`, another exact subtraction gives

```text
rho_F'=L_F(t)rho_F+Q(y_F+rho_F,y_F+rho_F),
rho_F(0)=0.                                               (21)
```

Unlike `t S1`, the driver `d_F(t)` in (20) follows the actual validated
finite-center trajectory. Equations (17)--(21) are algebraic identities.
Their use for Leray--Hopf solutions requires a directed enclosure of `c_F`,
finite/tail construction of `U_F`, and a legitimate bound on (21).

If an interval approximation `c_bar` replaces the exact solution of (17),
its full signed equation residual must be added to `d_F`; it may not be
hidden inside a claimed center validation.

## 7. Exact B122 triangular alternative

The dominant pair in (14) lies in the planar grade `k_3=0`. This suggests
using the already sealed B122 representation instead of trying to treat the
complete planar response as an off-core Taylor corrector.

Split the exact B56 launch as

```text
U0=P0+S0,
```

and let

```text
p_t=-Lambda p+Q(p,p),       p(0)=P0,
b_t=-Lambda b+Q(p,b)+Q(b,p),       b(0)=S0,
c_122=p+b.                                                  (22)
```

Here `p` is the global smooth grade-zero 2D3C solution and `b` is its exact
finite-interval linearized shear. B122 proves that `b` retains only grades
`{-2,-1,1,2}` and that

```text
c_122'=-Lambda c_122+Q(c_122,c_122)-Q(b,b).              (23)
```

Thus, with

```text
v_122=u-c_122,
d_122=Q(b,b),
L_122(t)w=-Lambda w+Q(c_122,w)+Q(w,c_122),               (24)
```

the exact correction equation is

```text
v_122'=L_122(t)v_122+d_122+Q(v_122,v_122),
v_122(0)=0.                                               (25)
```

The affine response and remainder are defined exactly as in (20)--(21), with
`F` replaced by `122`.

This center owns the complete autonomous planar evolution from `P0`, so the
grade-zero pair in (14) is not inserted as a frozen off-core source. It also
owns the exact linearized planar/shear interactions. It does not own shear
self-interaction or subsequent correction feedback; those remain in
`d_122=Q(b,b)` and `Q(v_122,v_122)`. No smallness of either term is asserted.

The projected and B122 centers should be compared under exactly the same
terminal functional and budget. A smaller state norm in one representation
is not a substitute for that signed comparison.

## 8. Signed nonautonomous adjoint identity

Let `c` denote either candidate center, `d_c` its displayed defect, and

```text
v=u-c,
v'=L_c(t)v+d_c+Q(v,v),       v(0)=0.                    (26)
```

For a smooth finite-support terminal covector `g`, define the backward
adjoint

```text
-psi_c'=L_c(t)^* psi_c,       psi_c(T4)=g.               (27)
```

Finite-cylinder transposition followed by the standard energy-space limit
gives

```text
[g,v(T4)]_R
=integral_0^T4 [psi_c(t),d_c(t)]_R dt
 +integral_0^T4 [psi_c(t),Q(v(t),v(t))]_R dt.            (28)
```

Equivalently, for the affine response `y_c` and `rho_c=v-y_c`,

```text
[g,y_c(T4)]_R
=integral_0^T4 [psi_c(t),d_c(t)]_R dt,

[g,rho_c(T4)]_R
=integral_0^T4 [psi_c(t),Q(y_c+rho_c,y_c+rho_c)]_R dt.   (29)
```

For the full target observation one must retain the center endpoint:

```text
[g,u(T4)]_R
=[g,c(T4)]_R
 +integral_0^T4 [psi_c,d_c]_R dt
 +integral_0^T4 [psi_c,Q(v,v)]_R dt.                     (30)
```

Equation (30), rather than `||y_c||_2`, is the relevant B151-style object.
It lets phase cancellation occur before absolute values. A proof still needs
a finite/infinite adjoint split, directed slab enclosures, and a tail passage
that dominates every omitted interaction. The legality identity does not
supply useful constants by itself.

For the B151 target normalization, use the same terminal covector and the
same exact available improvement

```text
X*=150406478727049/250000000
  =601625.914908196.                                     (31)
```

A center comparison is fair only if both candidates bound all three terms in
(30) under that common normalization. Any different terminal scaling must
rescale (31) exactly.

## 9. Falsifiable certificate gates

### Gate 0: source replay

Rehash the complete B56/B122/B151/B152 dependency graph and independently
reconstruct (3)--(6), including both ordered interactions, Hermitian partner,
transversality, all three `S1` digests, and the rate ledger. Any mismatch is a
hard certificate failure.

### Gate 1: heat-corrector stop gate

Reconstruct `L*` in (10), its digest, and the two strict cross-products

```text
L*>(1800000000)^2,
1800000000-868277=1799131723.
```

If they pass, mark `SmallL2RemainderAroundY1=false`. Do not continue a scalar
`L2` tube centered at `Y1` merely because its launch jet matches.

### Gate 2: two directed center enclosures

For `c_F`, enclose the 680-mode system (17) on rational time slabs and prove
Hermitian symmetry, transversality, energy consistency, and a directed
equation residual. For `c_122`, validate the 2D3C `p` enclosure, each retained
shear-grade evolution for `b`, and the exact residual `Q(b,b)`. An unvalidated
floating trajectory is reconnaissance only.

### Gate 3: common adjoint propagation

Fix one canonical target covector `g`. For each center, propagate (27) with a
finite core and a proved Fourier tail. Record directed bounds for

```text
B_center=[g,c(T4)]_R,
B_affine=integral_0^T4 [psi_c,d_c]_R dt.                 (32)
```

The signed integral must be accumulated before taking an outer upper bound.
A source norm multiplied by a worst-case adjoint norm is an allowed stop
diagnostic, not the preferred certificate.

### Gate 4: nonlinear actual-history remainder

Construct a reachable tube for `v` or `rho_c` and prove a directed upper
bound `B_nonlinear` for the last integral in (30). The finite/tail split must
include center-tail, tail-center, and tail-tail interactions and justify the
cylinder boundary limit. No assertion such as `Q(v,v) in L1_t l2` may be
inserted unless separately proved.

### Gate 5: common endpoint budget

Under the exact B151 target normalization, require strict integer
cross-multiplication for

```text
B_center+B_affine+B_nonlinear
<150406478727049/250000000.                              (33)
```

The directed signs in (32)--(33) must match the target functional. Passing
(33) would establish only the declared B146/B151 endpoint consequence. It
would not by itself establish continuation or regularity.

### Gate 6: representation stop rules

- If the projected center cannot validate its finite trajectory or tail
  propagator, stop that representation.
- If the B122 route cannot validate `p`, `b`, or `Q(b,b)` through `T4`, stop
  that representation.
- If either rigorous bound exceeds (31), record a bound failure, not a
  reachable lower bound and not a Navier--Stokes no-go theorem.
- If both fail, the next escalation is a larger center or a more directed
  adjoint/occupation enclosure, not another frozen raw Taylor source.

## Nonclaims

B154 does not seal a theorem packet. It does not provide an outward-rounded
enclosure of the six norms in Section 4, a validated 680-mode projected
trajectory, a validated B122 `p` or `b` trajectory, a nonautonomous response
or adjoint bound, an actual-history nonlinear remainder bound, the B151
budget, a B146 improvement, a target endpoint, B106 or B95 entry, strong
existence or uniqueness through `T4`, continuation, global or arbitrary-data
regularity, singularity, or a solution of the Clay Millennium problem.

The exact conclusion is narrower: conditional on the declared exact `S1`
replay, the frozen Taylor-forcing heat corrector forces the strict lower
bounds (10)--(12), so it is unsuitable as a perturbative `L2` center. The
nonautonomous projected-center and B122 adjoint routes remain open.
