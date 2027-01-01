# B129 scratch: dynamic storage and Feshbach route for the B125 correction

Date: 2026-08-29

Status: **GO for an exact, falsifiable strong-storage criterion; exact NO-GO
for globally quadratic two-weight low/high storage.  No B56 continuation has
been proved.**

## 0. Result in one paragraph

The fixed-band center does permit a bounded time-dependent scalar Lyapunov
weight which keeps the exact Euler cancellation, but that construction is
exactly B126's energy Gronwall estimate in another form and cannot raise the
correction above the Leray energy class.  Giving the retained and exterior
vertical grades different quadratic weights cannot repair this: an explicit
six-mode divergence-free Euler triad makes the new cubic storage production
equal to `2(a-b) lambda^3`, while every linear, viscous, and metric-derivative
term is only quadratic in `lambda`.  Thus every globally quadratic estimate
in the two-weight class must have `a=b` at every time.  A Feshbach graph can
remove the exact high-to-low linear block, but its Euclidean graph energy
introduces an explicit cubic defect.  The canonical pullback of physical
energy keeps Euler cancellation but is physical energy again; the Euclidean
graph storage changes the linear geometry and has the explicit cubic defect
(35), which must be retained unless a separate exact Euler-invariance identity
proves it vanishes.  The viable successor is therefore sharply delimited:
certify a uniformly coercive time-dependent **strong** metric together with
either its cubic-defect bound on a small reachable ball or a separate exact
Euler-invariance identity.  Section 8 gives a pointwise invariant-ball gate
with all missing quantities named.

This is a route result, not a proof that the gate closes.

## 1. Frozen inputs

All formulas below use the normalized periodic real-field `L2` pairing; in a
complex Fourier representation every displayed pairing means its real part.
The sign convention is

```text
Q(u,u)=P_sigma[u cross curl u]
      =-P_sigma[(u dot grad)u].
```

The permanent inputs inspected for this scratch derivation are:

```text
8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd
  proofs/b125-fixed-vertical-band-global-center.md

1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31
  research/b126-fixed-band-source-relative-energy.md

c5f126889388ac89e6e72450c616085b34d2cc2d94abc42eb89c5714fa5b8c75
  research/b126-fixed-band-source-relative-energy-review.md

b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde
  proofs/b113-exact-tail-wavepacket-growth.md

488cf3672335744b5cc161e7127a08d2a0fde165fd1bc201a014a901f7dad129
  research/b113-final-certificate-review.md
```

Let `P=E_2`, `R=I-P`, and let `c=c_2` be the global smooth projected center
from B125.  Its full-equation source and the correction equation are

```text
g=RQ(c,c),
w_t=L(t)w+g+Q(w,w),
L(t)=Delta+DN(c(t)),
w(0)=0.                                                    (1)
```

B126 proves

```text
g in L2_t H^-1_x intersect L2_t L2_x,
Pg=0,
supp_3 g subset {+-3,+-4}.                                (2)
```

The `L2_tL2_x` constant is very large but finite.  It is enough to make a
strong `H1` storage source pairing meaningful; it is not known to be small.

## 2. Exact time-dependent quadratic-storage identity

First work with smooth Fourier polynomials.  Let `S(t)` be a strongly
absolutely continuous, positive, self-adjoint storage operator for which all
displayed pairings are defined.  It is predeclared independently of the
unknown correction `w`; it may depend on the already certified center and on
fixed slab data, but it is not selected by feedback from the trajectory being
bounded.  Put

```text
V_S(t,w)=<w,S(t)w>,
K_S(t)=1/2[S_dot+L(t)^*S+S L(t)],
T_S(w)=<S w,Q(w,w)>.                                     (3)
```

Then (1) gives the exact identity

```text
1/2 dV_S/dt
 =<w,K_S(t)w>+<S w,g>+T_S(w).                            (4)
```

Equation (4) is the accounting rule.  A dynamic metric gains the term
`S_dot/2`, but it must pay the cubic term `T_S`.  Physical energy is special:
for `S=I`,

```text
T_I(w)=<w,Q(w,w)>=0.                                     (5)
```

For a generic metric, replacing (5) by zero is an error.  The cubic defect
has odd amplitude scaling,

```text
T_S(lambda w)=lambda^3 T_S(w),                            (6)
```

whereas all homogeneous terms in `K_S` scale as `lambda^2`.

A concrete finite-horizon candidate is the backward observability Gramian.
If `U(s,t)` is the evolution family of `v_t=L(t)v`, choose a positive terminal
operator `G_T` and a positive observation `R_0(t)`, and define

```text
S_T(t)=U(T,t)^*G_TU(T,t)
       +integral_t^T U(s,t)^*R_0(s)U(s,t) ds.             (7)
```

It satisfies

```text
S_dot+L^*S+SL=-R_0,             S(T)=G_T,                (8)
```

and hence

```text
1/2 dV_S/dt
 =-1/2<w,R_0w>+<S w,g>+T_S(w).                           (9)
```

This is not circular as an identity, but it is not yet a certificate.  A
useful global or repeated-slab construction must prove uniform coercivity and
upper bounds for `S_T`, own `T_S`, and impose the exact endpoint conversion
rule stated in Section 8.  Allowing the terminal metric to shrink independently
on every slab would make the test vacuous.

## 3. The bounded scalar metric exists and adds no regularity

B126 gives, with

```text
Y=||w||_2^2,
D=||grad w||_2^2,
X=||grad c||_2^2,
A_3=(27/2)C_3^4,
J=integral_0^infinity X(t)^2 dt<infinity,
```

the inequality

```text
Y'+D<=A_3 X^2Y+2G_eff^2.                                (10)
```

Define the exact time-dependent scalar weight

```text
alpha(t)=exp[-A_3 integral_0^t X(s)^2 ds].               (11)
```

Then

```text
exp(-A_3J)<=alpha(t)<=1                                  (12)
```

and multiplication of (10) by `alpha` gives

```text
(alpha Y)'+alpha D<=2alpha G_eff^2.                      (13)
```

Thus a uniformly coercive dynamic scalar storage is already available.  It
keeps (5) because `S=alpha I`.  Equation (13), however, is only the integrating
factor form of B126's Gronwall estimate.  It controls
`L_infinity_tL2_x intersect L2_tH1_x`, exactly the Leray energy level, and no
Serrin or continuation norm.

This is an important baseline: time dependence by itself is not the missing
idea.  The metric must change spatial geometry or act at strong regularity.

## 4. Exact NO-GO for two-weight low/high storage

Consider the most direct sector storage

```text
S(t)=a(t)P+b(t)R,
a(t)>0,
b(t)>0,                                                   (14)

V=a||Pw||_2^2+b||Rw||_2^2.
```

Put `x=Pw`, `y=Rw`.  Since total Euler energy cancels,

```text
<x,PQ(w,w)>+<y,RQ(w,w)>=0.                               (15)
```

The weighted nonlinear term is therefore

```text
T_S(w)
 =a<x,PQ(w,w)>+b<y,RQ(w,w)>
 =(a-b)<x,PQ(w,w)>.                                      (16)
```

The last transfer is genuinely nonzero.  Here is a self-contained exact
triad witness.  Let

```text
p=( 1, 0, 3),   A=(0,1,0),
q=( 0, 1,-4),   B=(1,0,0),
r=(-1,-1, 1),   C=(1,0,1),
p+q+r=0.                                                  (17)
```

Define a real divergence-free Fourier polynomial by the nonzero coefficients

```text
w_p=A,       w_(-p)=A,
w_q=iB,      w_(-q)=-iB,
w_r=C,       w_(-r)=C.                                   (18)
```

Transversality is exact:

```text
p dot A=q dot B=r dot C=0,                                (19)
```

and Hermitian reflection in (18) makes `w` real.  The `r,-r` pair is in
`range(P)` because its vertical grades are `+-1`; the `p,-p,q,-q` pairs are
in `range(R)` because their absolute vertical grades are `3` and `4`.

For `k=-r=p+q`, the two ordered convolution terms before Leray projection are

```text
(A dot q)(iB)+(iB dot p)A=i(A+B).                        (20)
```

The Fourier coefficient of `-P_sigma[(w dot grad)w]` is therefore
`P_k(A+B)`.  Since `C` is transverse to `k`, Leray may be removed in the
pairing and

```text
C dot P_k(A+B)=C dot(A+B)=1.                             (21)
```

The reflected output at `k=r` contributes the same value.  No other ordered
pair outputs either low mode.  Consequently, with normalized Haar measure,

```text
<Pw,PQ(w,w)>=2,
<Rw,RQ(w,w)>=-2.                                         (22)
```

Scaling (18) by a real `lambda` gives the exact identity

```text
T_S(lambda w)=2(a-b)lambda^3.                            (23)
```

### Two-weight no-go theorem

Fix a time.  Suppose a differential estimate for (1), with storage (14), is
required to hold for every smooth divergence-free state and has only
quadratic state terms on its right side: storage, viscous dissipation, linear
center terms, metric derivatives, and prescribed-source terms.  Then

```text
a(t)=b(t).                                                (24)
```

Indeed, every term except (23) is `O(lambda^2)` (the fixed source pairing is
`O(lambda)`), while the sign of `lambda` can make (23) positive.  Letting
`|lambda|` tend to infinity contradicts the estimate unless `a=b`.

This is a rigorous no-go for the globally quadratic two-sector class.  It
does not prohibit a local small-radius estimate, a nonquadratic functional,
or a more general operator satisfying a special Euler-invariance identity.
For a local ball the cubic term must be retained and its coefficient must
enter the radius gate.

When (24) holds, (14) reduces to the scalar storage in Section 3.  Therefore
no choice of time-dependent positive weights on `E_2` and `I-E_2` can both
change the low/high geometry and retain a global quadratic Navier--Stokes
energy inequality.

## 5. The exact launch return defeats a triangular block assumption

Write the linearized operator in the fixed `P/R` split as

```text
L=[A B],
  [C D],

A=PLP,   B=PLR,
C=RLP,   D=RLR.                                          (25)
```

The Laplacian is block diagonal, so the off-diagonal blocks come only from
`DN(c)`.  B126's independent exact launch probe uses the exterior direction
supported at `+-(1,0,3)` with polarization `e_2` and proves

```text
||P DN(U_0)h||_2^2=170/81,

SHA256(P DN(U_0)h)
=327b58e84a07dfc2d74a3ae20a3ddc9b7cdde5e988d7d8906f967ac0dac4e4c1.
                                                               (26)
```

Thus

```text
B(0) != 0.                                                 (27)
```

This is stronger than grade arithmetic.  Any Schur or Feshbach construction
which treats the exterior sector as feeding no retained component is false
for the exact datum already at launch.

## 6. Exact Feshbach graph elimination and its price

A natural response to (27) is a time-dependent graph which absorbs the
high-to-low block.  Let `J(t):RH -> PH`, set

```text
x=Pw,
y=Rw,
z=x-Jy,                                                   (28)
```

and require the operator Riccati equation

```text
J_dot=AJ+B-JD-JCJ.                                        (29)
```

Subject to the usual common-domain and boundedness hypotheses, direct
substitution into (1) gives the exact triangularized equations

```text
z_t=(A-JC)z+P Q(w,w)-Jg-JR Q(w,w),

y_t=Cz+(D+CJ)y+g+R Q(w,w),

w=z+Jy+y.                                                 (30)
```

If `J(0)=0`, equations (27) and (29) imply

```text
J_dot(0)=B(0) != 0.                                       (31)
```

Thus the graph which actually eliminates the exact return cannot remain the
identity graph.

Use the Euclidean graph storage

```text
W_J=||z||_2^2+||y||_2^2
   =||x-Jy||_2^2+||y||_2^2.                              (32)
```

If `kappa=||J||`, it is positive and satisfies the explicit norm equivalence

```text
(1+kappa)^(-2)||w||_2^2
 <=W_J
 <=(1+kappa)^2||w||_2^2.                                 (33)
```

The exact derivative is

```text
1/2 W_J'
 =<z,(A-JC)z>+<y,Cz+(D+CJ)y>
  +<g,y-J^*z>+N_J(w),                                    (34)

N_J(w)
 =<z,PQ-JRQ>+<y,RQ>
 =-<Jy,PQ>-<J^*z,RQ>.                                    (35)
```

The second form of (35) uses the physical energy cancellation

```text
<z+Jy,PQ>+<y,RQ>=0.                                      (36)
```

Equation (35) is the exact triad/commutator price of graph elimination.  It
cannot be dropped.  It scales cubically, changes sign with `w`, and must be
bounded on a reachable small ball unless it vanishes by an additional exact
identity.

For these two canonical graph storages there is an exact comparison:

1. The pullback of physical energy,

   ```text
   ||z+Jy||_2^2+||y||_2^2,
   ```

   retains exact cancellation, but it is identically `||w||_2^2`; the graph
   change has produced no new storage geometry.
2. The Euclidean graph energy (32) changes the linear geometry, but pays
   exactly (35).

This comparison is not a classification of every cancellation-preserving
graph metric.  There is an explicit finite-dimensional counterexample to such
a classification.  On a fixed Fourier box with maximum wave number
`Lambda_box`, periodic curl is self-adjoint and the projected Euler system
preserves both energy and helicity.  Therefore, whenever

```text
0<|epsilon|<1/Lambda_box,
S_epsilon=I+epsilon curl,                                 (36a)
```

`S_epsilon` is positive on that box and

```text
<S_epsilon w,Q(w,w)>
 =<w,Q(w,w)>+epsilon<curl w,Q(w,w)>=0.                   (36b)
```

Pulling `S_epsilon` through the graph coordinates gives a
cancellation-preserving graph metric different from physical energy.  This
does not give a uniformly positive full-space storage: curl has unbounded
signed spectrum, so no fixed nonzero `epsilon` makes (36a) positive on all
Fourier modes.  It does prove that (35) may be declared mandatory only for the
Euclidean graph storage, or for another metric after excluding a separate
Euler-invariance identity.

The same nonlinear accounting issue appears in direct causal elimination.  Variation of
constants for the high block gives

```text
y(t)=U_D(t,0)y(0)
 +integral_0^t U_D(t,s)[Cx(s)+g(s)+RQ(w,w)(s)] ds,        (37)
```

so the retained equation contains a Schur memory term `B U_D Cx`, a source
memory `B U_Dg`, and the nonlinear return `B U_D RQ(w,w)`.  Deleting the last
term is the memory-form version of deleting (35).

## 7. Stress test against the B113 transient-growth witness

B113 concerns a different center and a different split: the frozen B96
first-Picard center at

```text
t*=1/168575810,
vertical cutoff M=100000,
horizontal cutoff K_h=77910.                             (38)
```

It certifies an exact direction `q` with

```text
-||grad q||_2^2-Re<q,(q dot grad)a(t*)>
 >3,000,000,000 ||q||_2^2.                              (39)
```

For scalar storage `V=alpha(t)||q||_2^2` applied to that homogeneous frozen
linearization, (39) implies at `t*`

```text
V'(t*)
 >alpha(t*)[6,000,000,000+alpha'(t*)/alpha(t*)]
             ||q||_2^2.                                  (40)
```

Therefore nonincrease in that direction requires the necessary condition

```text
alpha'(t*)/alpha(t*)<-6,000,000,000.                     (41)
```

This proves three limited points.

- A time-independent scalar metric fails on the B113 sector.
- Any successful dynamic metric must include its derivative in the certified
  inequality; a frozen positive numerical range cannot simply be renamed
  contraction.
- A bounded dynamic scalar metric is not ruled out by one instant.  If a
  lower growth rate `gamma(t)>0` were certified on an interval `I`, its
  coercivity ratio would have to pay

  ```text
  sup alpha/inf alpha >=exp(2 integral_I gamma(t)dt).     (42)
  ```

B113 certifies no such time interval, so (42) is a conditional consequence,
not a new B113 claim.  Also, the numerical rate in (41) belongs to the B96
center, not the B125 center.  It is a hostile method test, not a transferred
estimate for `c_2`.

The observability metric (7) is logically compatible with B113 because
`S_dot` can offset transient numerical-range growth.  The price is exactly
the uniform coercivity and endpoint accounting demanded after (9).

## 8. Falsifiable strong-storage theorem packet

The following gives the route a pass/fail target rather than an aspiration.
It is stated abstractly so that either the observability metric (7), the graph
metric (32), or another explicitly represented operator can be tested.

Let `V(w)=<w,S(t)w>` be a quadratic form coercive in a continuation space
`X` (the intended choice is mean-zero divergence-free `H1`), and let
`mathcal D(w)` be a fixed nonnegative quadratic form controlling the next
parabolic norm (intended `H2`).  The storage is predeclared independently of
`w`, is strongly absolutely continuous, and is strongly `C1` after restriction
to every Galerkin core.  The scalar bound functions below have continuous
representatives on every closed slab, and all inequalities hold for every
time on that slab.  This regularity makes the first-contact derivative used
below literal; a merely measurable version would require a separate integral
comparison lemma.

On a Galerkin core, certify constants/functions

```text
0<m<=M<infinity,
eta(t)>0,
mu(t) real,
rho(t)>=0,
beta(t)>=0,                                               (43)
```

such that for every core state

```text
m||w||_X^2<=V(w)<=M||w||_X^2,                            (44)

<w,K_S(t)w><=-eta(t) mathcal D(w)+mu(t)V(w),              (45)

|<S w,g(t)>|<=rho(t) sqrt(mathcal D(w)),                  (46)

|T_S(w)|<=beta(t) sqrt(V(w)) mathcal D(w).                (47)
```

In addition, freeze and certify one cutoff- and slab-independent constant

```text
kappa_D>0,
mathcal D(w)>=kappa_D||w||_X^2                           (47a)
```

for every Galerkin core state.  The value of `kappa_D` is part of the
certificate; it may not be silently normalized after the radius is chosen.

For an order-two `H1` storage, B126's `g in L2_tL2_x` is the correct source
space for (46), provided the represented `S` has the stated mapping bound.
The clean `H^-1` source estimate alone is insufficient for every such strong
metric.

Fix `R>0` and put

```text
d(t)=eta(t)-beta(t)R.                                    (48)
```

Assume, for every time,

```text
d(t)>0,
kappa_D d(t)/M>2mu(t),

rho(t)^2
 <d(t)[kappa_D d(t)/M-2mu(t)]R^2.                        (49)
```

Then the ball

```text
V(w)<R^2                                                   (50)
```

is forward invariant for a strong Galerkin solution starting at `w(0)=0`.
Indeed, on the first boundary contact, (4), (45)--(47), and Young give

```text
1/2 V'
 <=-d mathcal D+mu R^2+rho sqrt(mathcal D)
 <=-(d/2)mathcal D+mu R^2+rho^2/(2d).                    (51)
```

Since the certified hypothesis (47a) and upper metric bound (44) give

```text
mathcal D>=kappa_D||w||_X^2
          >=kappa_D V/M=kappa_D R^2/M,                  (51a)
```

equation (49) makes (51) strictly negative, contradicting first contact.
Taking `kappa_D=1` recovers the earlier normalized special case, but no such
normalization is assumed here.

For repeated closed slabs `I_j=[t_(j-1),t_j]`, let `S_j` and `R_j` denote the
predeclared metric and certified radius on slab `j`.  At every common endpoint
freeze one of the following exact rules before propagating the solution:

```text
S_(j+1)(t_j)<=S_j(t_j)                                   (51b)
```

in quadratic-form order, which permits `R_(j+1)=R_j`, or certify the outward
conversion factor

```text
chi_j>=sup_(v!=0)
  <v,S_(j+1)(t_j)v>/<v,S_j(t_j)v>,

V_(j+1)(t_j)<=chi_j V_j(t_j),
R_(j+1)^2>=chi_j R_j^2.                                  (51c)
```

The chosen `R_(j+1)` must also satisfy the new slab's strict gate (48)--(49);
endpoint conversion is not permission to enlarge a radius past its nonlinear
margin.

Uniform `m,M` without (51b) or (51c) is not endpoint closure.  Free scalar
rescaling after observing the preceding slab is forbidden.  Every `S_j`,
bound function, radius, and `chi_j` is fixed and outward certified before it
is used, independently of the unknown correction trajectory.

If (44)--(51c) pass uniformly on all slabs and `X=H1` is genuinely controlled,
the usual parabolic continuation argument would give a global strong
correction for the B56 datum.  This implication still requires the standard
Galerkin-limit, endpoint, and uniqueness passages to be written and checked;
it is not asserted merely from a finite matrix pass.

### The exact quantities still missing

For the B125 correction, none of the following may be omitted:

1. **Uniform metric bounds:** rigorous `m,M` for the full infinite-dimensional
   storage, including vertical, horizontal, and mean sectors, together with
   one frozen endpoint rule (51b) or outward factor (51c) at every slab join.
2. **Complete linear form:** `eta,mu` for (45), including `S_dot`, both Schur
   portals, the finite transition block, and all Fourier tails.  The B113
   witness forbids assuming frozen scalar dissipation.
3. **Metric cubic defect:** a finite certified `beta` in (47).  The six-mode
   identity (23) proves that it is nonzero for unequal two-sector weights;
   equation (35) gives the exact defect for Euclidean graph storage.  If
   `beta` is certified only on the proposed ball rather than globally, the
   closed-ball quantifier and its outward enclosure must be frozen in the
   same certificate.
4. **Metric-weighted source:** an actual `rho(t)` ledger for `g_2`, preferably
   slabwise.  B126 proves finiteness but its global explicit `L2` bound is
   enormous and does not establish (49).
5. **A strict radius:** one predeclared `R` satisfying (49), with the source,
   nonlinear term, roundoff, truncation, and endpoint conversion all inside
   the same norm.
6. **Dissipation domination:** one certified `kappa_D>0` in (47a), uniform in
   cutoff and slab; describing `mathcal D` as a controlling norm is not a
   numerical hypothesis.
7. **PDE passage:** uniform Galerkin bounds in `H1` and `H2`, compactness,
   uniqueness, and identification of `u=c_2+w` with the full periodic
   Navier--Stokes solution.

Failure to certify `beta<infinity`, or failure of (49) after outward rounding,
is a falsification of that proposed storage, not evidence of blowup.

## 9. Recommended next computation

Do not search over free endpoint metrics.  On a short, predeclared slab:

1. freeze a finite low/high box and reconstruct the exact `A,B,C,D` blocks
   along a validated approximation to `c_2(t)`;
2. solve the finite Riccati equation (29) or backward Lyapunov equation (8)
   with a fixed endpoint metric;
3. report the coercivity ratio, `kappa_D`, the complete symmetric linear
   margin, and the **Euclidean graph cubic defect ratio** from (47) on the same
   basis; if another metric uses an exact Euler-invariance identity, prove and
   replay that identity instead of assuming it;
4. inject the exact B126 return direction (26), the six-mode triad (18), and a
   B113-style wavepacket as mandatory hostile probes;
5. accept the metric only if an independently bounded tail, the strict radius
   gate (49), and a predeclared endpoint conversion (51b) or (51c) survive.

The key experimental observable is not the smallest eigenvalue of a finite
linear block.  It is the triplet

```text
(gate margin kappa_D[eta-beta R]/M-2mu,
 cubic defect beta,
 source dual rho)                                             (52)
```

in one uniformly coercive strong norm.

## 10. Truth boundary

This note proves:

- the exact dynamic-storage identity (4);
- a bounded scalar integrating-factor storage equivalent to the B126 energy
  estimate;
- an exact six-mode Euler transfer and the resulting no-go for every globally
  quadratic two-weight `E_2/(I-E_2)` storage with unequal weights;
- the exact Riccati/Feshbach graph equations and the explicit Euclidean graph
  cubic defect;
- a precise sufficient invariant-ball gate, conditional on certifying the
  listed full-PDE quantities, including `kappa_D`, temporal regularity, and
  exact endpoint conversion;
- the necessary scalar derivative rate imposed by the B113 witness in its own
  B96 setting.

It does **not** classify every cancellation-preserving graph metric: on each
fixed Fourier box `I+epsilon curl` gives a positive energy-plus-helicity
counterexample for sufficiently small nonzero `epsilon`, although no fixed
nonzero `epsilon` is uniformly positive on the full Fourier space.  It also
does **not** prove that a non-diagonal storage satisfying (44)--(51c) exists;
that the B125 correction is small, strong, or unique; that the B56
unprojected trajectory is globally regular; that a finite truncation controls
the Fourier tails; that any estimate is uniform in the vertical-band cutoff;
arbitrary-data three-dimensional regularity; or a Clay Millennium problem
solution.
