# B158 bubble-tree boundary for a compact certificate atlas

## Scope and truth boundary

This note asks whether the necessary super-Osgood concentration at a
hypothetical finite singular time can be combined with critical Euclidean
rescaling and local B156 spacetime certificates to produce a finite atlas over
all dangerous normalized states.

The answer for a single-profile atlas is no.  The exact normalization leaves an
unbounded coefficient, translation and scale dichotomy prevent strong
single-profile compactness, and the unconditional compactness available on the
expanding tori is only weak and local.  A finite-cover argument becomes valid
only after assuming a substantially stronger compactification by complete
profile trees and a robust extension of the logarithmic-barrier contact
functional to every boundary tree.

The note proves the scaling identities, two explicit noncompactness
constructions, a weak local compactness lemma, and the exact conditional
finite-cover implication.  It does not prove the required profile-tree theorem,
the barrier inequality, global regularity, or the Clay Millennium problem.  It
makes no novelty claim.

The inputs are the necessary blowup concentration in
[super-osgood-blowup-concentration.md](super-osgood-blowup-concentration.md),
the expanding-torus reduction in
[euclidean-profile-threshold-reduction.md](euclidean-profile-threshold-reduction.md),
the coefficient retained by critical rescaling in
[critical-rescaled-centered-p1-residence.md](critical-rescaled-centered-p1-residence.md),
the logarithmic barrier in
[critical-efficiency-osgood-criterion.md](critical-efficiency-osgood-criterion.md),
and the open one-datum certificate design in
[the B156 preflight](../research/b156-spacetime-radii-polynomial-preflight.md).

## 1. Notation

Let `u` be a smooth, real, divergence-free solution on the periodic cube
`T_L^3`, with viscosity `nu>0`, and write

```text
E(u) = (1/2) integral |curl u|^2,
D(u) = integral |grad curl u|^2,
S(u) = integral omega_i omega_j partial_j u_i,
omega = curl u.                                             (1)
```

With `N(u)=Q(u,u)` denoting the projected quadratic nonlinearity, the equation
and enstrophy identity are

```text
u_t=-nu Lambda u+N(u),
E'=S-nu D.                                                   (2)
```

The critical efficiency and its material numerator are

```text
A=L nu E'/E^2,
mathfrak Q=E E''-2(E')^2,
A_dot=L nu mathfrak Q/E^3.                                  (3)
```

The script letter `mathfrak Q` in (3) is a scalar and is not the Fourier
bilinear form `Q`.

## 2. Exact critical normalization at a dangerous time

Fix a smooth time `t_*` with `E_*=E(u(t_*))>0`.  Define

```text
c=sqrt(2E_*),
v=u(t_*)/c,
e(v)=E(v)=1/2,
d=D(v)=D(u(t_*))/c^2,
q=sqrt(d).                                                   (4)
```

The number `q` is a positive real scale.  It need not be an integer.  Choose
any center `x_*` and, while the original solution exists, put

```text
V(y,tau)
 =q^(-1/2)c^(-1)
   u(x_*+y/q,t_*+tau/q^2),

alpha=c/sqrt(q),
y in T_(qL)^3.                                               (5)
```

### Proposition 1: normalized equation and observables

The rescaled field satisfies exactly

```text
V_tau=-nu Lambda V+alpha Q(V,V),
E(V(0))=1/2,
D(V(0))=1.                                                   (6)
```

At the center time,

```text
S(V)=q^(-3/2)S(v),
E_*=alpha^2 q/2,
D(u(t_*))=alpha^2 q^3,
alpha^4=8E_*^3/D(u(t_*)).                                  (7)
```

If `s=S(V(0))`, then

```text
E'(t_*)=alpha^2 q^3(alpha s-nu),

A(t_*)
 =4L nu q(alpha s-nu)/alpha^2.                              (8)
```

In particular, positive enstrophy production is equivalent to

```text
alpha s>nu.                                                  (9)
```

#### Proof

Set

```text
U(y,tau)=alpha V(y,tau)
        =q^(-1)u(x_*+y/q,t_*+tau/q^2).                      (10)
```

Direct differentiation shows that `U` solves the ordinary viscosity-`nu`
Navier--Stokes equation on `T_(qL)^3`.  Since `alpha` is constant on this
window, division by `alpha` gives (6).

For a field `W_q(y)=q^(-1/2)W(y/q)`, the domain Jacobian is `q^3`, while

```text
curl_y W_q=q^(-3/2)curl_x W,
grad_y curl_y W_q=q^(-5/2)grad_x curl_x W.                  (11)
```

Thus enstrophy is invariant, dissipation is multiplied by `q^(-2)`, and
stretching is multiplied by `q^(-3/2)`.  Equations (4)--(5) give the first line
of (6) and the first identity in (7).  Substitution of `c=alpha sqrt(q)` and
`d=q^2` gives the remaining identities in (7).  Finally,

```text
S(u(t_*))=c^3 S(v)=alpha^3q^3s,
D(u(t_*))=alpha^2q^3.                                      (12)
```

Equations (2)--(3) now give (8)--(9). `square`

### Proposition 2: physical scaling and invariant material ratio

For the physical rescaling `U` in (10), with derivatives taken in `tau`,

```text
E_U=q^(-1)E_u,
(E_U)'=q^(-3)E_u',
(E_U)''=q^(-5)E_u'',
mathfrak Q_U=q^(-6)mathfrak Q_u.                            (13)
```

The rescaled side length is `L_U=qL`, and hence

```text
A_U=A_u,
mathfrak Q_U/(E_U')^2=mathfrak Q_u/(E_u')^2.                (14)
```

#### Proof

The first identity in (13) follows from (11) with the physical amplitude
`q^(-1)` in (10).  Each `tau` derivative contributes another factor `q^(-2)`.
The formula for `mathfrak Q` then gives its factor `q^(-6)`.  Substitution in
(3), with `L_U=qL`, proves (14). `square`

### The surviving coefficient and the Euler boundary

The scale normalization `E(V)=1/2`, `D(V)=1` does not control `alpha`.  Indeed,
(7) expresses it as the critical modulus

```text
alpha^4=8E^3/D.                                             (15)
```

It is invariant under the one-bubble Euclidean rescaling across the changing
domains in Proposition 2.  It is not an amplitude symmetry of the
fixed-viscosity equation.

If `alpha_n->infinity`, use nonlinear time `sigma=alpha_n tau`.  Equation (6)
becomes

```text
partial_sigma V_n
 =Q(V_n,V_n)-(nu/alpha_n)Lambda V_n.                        (16)
```

Thus the compactified endpoint `alpha=infinity` is a zero-viscosity Euler
boundary.  A heat-based B156 inverse cannot be assumed uniform there.

## 3. What hypothetical blowup supplies

Suppose, only for contradiction analysis, that the maximal smooth time `T` is
finite.  For every Osgood control `g`, the exact result in
[super-osgood-blowup-concentration.md](super-osgood-blowup-concentration.md)
states

```text
limsup_(t->T-) A_+(t)/g(E(t))=infinity.                     (17)
```

Equivalently, for every `C>0` and `t_0<T`, there is `t in (t_0,T)` with
`A_+(t)>Cg(E(t))`.  Taking `C=n` and `t_0>T-1/n` constructs a sequence
`t_n->T` along which the quotient in (17) diverges.  The same proof packet gives

```text
E(t_n)->infinity,
D(v_n)->infinity                                            (18)
```

for the enstrophy-normalized shapes `v_n`.  Therefore the critical scales in
(4) satisfy

```text
q_n->infinity.                                              (19)
```

No current estimate supplies an upper bound for

```text
alpha_n=sqrt(2E(t_n))/sqrt(q_n).                            (20)
```

For a sublinear Osgood first-contact sequence, the same source proves that the
cubic saturation tends to zero.  In the variables of Proposition 1 it is

```text
theta_n
 =nu^3 E_n'/(gamma E_n^3)
 =8nu^3(alpha_nS(V_n)-nu)/(gamma alpha_n^4).                (21)
```

Hence a bounded-`alpha` subsequence approaches the production threshold
`alpha S(V)=nu`, while the alternative `alpha_n->infinity` enters (16).  A
classification of near-maximizers of the cubic stretching inequality does not
cover either alternative by itself.

## 4. Exact failure of single-profile compactness

The next two constructions use compactly supported smooth divergence-free
Euclidean fields placed in disjoint charts of sufficiently large tori.  Such a
field has zero mean.  Amplitude and critical spatial scaling can arrange
simultaneously

```text
E(W)=1/2,
D(W)=1.                                                     (22)
```

All equalities below are exact once the supports are disjoint.

### 4.1 Translation dichotomy

Let `W` satisfy (22) and choose translations with disjoint supports and
separation `2R`.  Put

```text
v_R(x)=2^(-1/2)[W(x-Re_1)+W(x+Re_1)].                       (23)
```

Locality of the three integrands in (1) gives

```text
E(v_R)=1/2,
D(v_R)=1,
S(v_R)=2^(-1/2)S(W).                                       (24)
```

For every recentering of `v_R`, one of the two bubbles eventually lies outside
each fixed ball and carries exactly enstrophy `1/4` and dissipation `1/2`.
Thus the family is not spatially tight and has no strongly convergent global
`H^1`-vorticity subsequence modulo one translation.

### 4.2 Scale dichotomy with positive normalized stretching

Let `W_0,W_1` be compactly supported smooth divergence-free fields, translated
so that their supports are disjoint, with

```text
E(W_j)=1/2,
S(W_j)=S_j>0,
D(W_j)=D_j>0.                                               (25)
```

For `lambda>1`, define the critical copy

```text
W_(1,lambda)(x)
 =lambda^(1/2)W_1(lambda(x-x_1))                            (26)
```

and, for fixed `0<vartheta<1`,

```text
v_lambda
 =sqrt(vartheta)W_0
  +sqrt(1-vartheta)W_(1,lambda).                            (27)
```

Critical scaling and disjoint support give

```text
E(v_lambda)=1/2,

D(v_lambda)
 =vartheta D_0+(1-vartheta)lambda^2D_1,

S(v_lambda)
 =vartheta^(3/2)S_0
  +(1-vartheta)^(3/2)lambda^(3/2)S_1.                       (28)
```

Consequently

```text
S(v_lambda)^4/D(v_lambda)^3
 ->(1-vartheta)^3 S_1^4/D_1^3>0.                           (29)
```

Normalize the total dissipation in (28) by the scale
`q_lambda=sqrt(D(v_lambda))`.  The high-frequency bubble then remains at a
finite scale, while the `W_0` component escapes to infinite relative spatial
scale and still carries enstrophy `vartheta/2`.  A normalization that instead
keeps `W_0` tight forces the second bubble to concentrate.  Since the relative
scale is `lambda`, no single common rescaling makes both fixed enstrophy masses
tight.  Thus even a positive lower limit in (29) does not give strong
single-profile compactness modulo one translation and one scale.

### 4.3 The fixed-torus symmetry warning

The continuous rescaling in (5) maps between tori of side lengths `L` and
`qL`.  It is not a scaling group acting on one fixed periodic phase space.
Same-torus integer dilation is an injective replication map into the proper
Fourier sublattice and is not surjective on the full phase space.  A valid
atlas must therefore be equivariant over the changing-domain scaling groupoid;
it may not silently quotient a fixed torus by arbitrary positive scales.

## 5. The unconditional weak local compactness that remains

### Lemma 3: expanding-torus local compactness

Let `L_n->infinity`, and let `Omega_n` be divergence-free vorticities on
`T_(L_n)^3` satisfying

```text
||Omega_n||_L2<=M,
||grad Omega_n||_L2<=M.                                    (30)
```

Choose arbitrary centers `x_n`.  After passing to a subsequence, there is
`Omega in H^1_loc(R3)` such that, after lifting the centered tori to Euclidean
balls,

```text
Omega_n(x_n+.) -> Omega weakly in H^1(B_R),
Omega_n(x_n+.) -> Omega strongly in L^p(B_R),               (31)
```

for every finite `R` and every `2<=p<6`.  Moreover,

```text
div Omega=0,
||Omega||_L2(R3)<=M,
||grad Omega||_L2(R3)<=M.                                  (32)
```

#### Proof

For fixed `R` and sufficiently large `n`, the ball `B_R(x_n)` embeds in the
centered periodic chart.  The global bounds (30) give a common `H^1(B_R)`
bound.  Weak compactness in `H^1(B_R)` and Rellich compactness into `L^p(B_R)`,
`p<6`, give a subsequence.  A diagonal choice over integer radii gives one
subsequence for every `R`.  The divergence constraint passes to distributions.
Lower semicontinuity on each ball followed by monotone convergence in `R`
proves (32). `square`

### Why Lemma 3 does not give an atlas

The limit in Lemma 3 may be zero.  Translation dichotomy can lose a fixed
fraction of both quadratic norms, and scale dichotomy can lose norm at zero or
infinite relative frequency.  The lemma gives neither global strong `H^1`
convergence nor convergence of the periodic Biot--Savart operator to its
Euclidean counterpart.  Spatial tightness plus a separate frequency-tightness
condition would be needed even for global strong `H^1` compactness.

The profile bridge proposed in
[euclidean-profile-threshold-reduction.md](euclidean-profile-threshold-reduction.md)
is itself conditional and allows multiple asymptotically orthogonal profiles.
It asks for decoupling of enstrophy, dissipation, and stretching.  A B158 atlas
would need more: the complete material scalar `mathfrak Q`, every profile
interaction in `E''`, and the spacetime solution operator.

Finally, the B156 topology is a coefficientwise-sup weighted Wiener topology,
possibly combined with a finite-block metric.  Bounded normalized vorticity in
`H^1` is not precompact in that stronger topology.  Compactness must be proved
in the same topology in which the certificate neighborhoods are open.

## 6. Exact logarithmic contact identity

Let `E_0=E(0)>0`, assume the verified cubic coefficient `gamma`, and define

```text
C_0=gamma L E_0/nu^2,
B(E)=C_0[1+log(E/E_0)].                                     (33)
```

On the region `E>=E_0`, define the barrier defect

```text
mathcal D=A-B(E).                                           (34)
```

At every point with `E'>0`, put

```text
Psi=A mathfrak Q/(E')^2.                                   (35)
```

### Proposition 4: contact derivative

At every such point,

```text
boxed:
mathcal D'=(E'/E)(Psi-C_0).                                (36)
```

#### Proof

Using `A=L nu E'/E^2`,

```text
(E'/E)Psi
 =(E'/E)[A mathfrak Q/(E')^2]
 =L nu mathfrak Q/E^3
 =A_dot.                                                    (37)
```

Also `B'(E)E'=C_0E'/E`.  Subtracting proves (36). `square`

At a first upward contact with `mathcal D=0`, one has `A=B(E)>=C_0>0` and
therefore `E'>0`.  A first crossing would require `mathcal D'>=0`, hence

```text
Psi>=C_0.                                                   (38)
```

Thus it is enough to prove `Psi<C_0` on every possible first-contact state.
The equivalent division-free favorable inequality is

```text
C_0(E')^2-A mathfrak Q>0.                                  (39)
```

The normalization in Proposition 2 preserves the sign of (39), since both
terms acquire the same positive factor `q^(-6)`.

## 7. Conditional compact-atlas theorem

The following statement isolates exactly when finite-cover promotion is valid.
It is a conditional topological theorem, not a proved Navier--Stokes estimate.

### Conditional Theorem 5

Fix one smooth periodic initial datum and its parameters `L`, `nu`, `E_0`, and
`C_0`.  Suppose there is a compact metrizable space `mathfrak C` with all of
the following properties.

1. **Sequential completeness of contacts.** Every possible first
   logarithmic-barrier contact is represented in `mathfrak C`.  Every sequence
   of such contacts either has bounded normalized dissipation and a subsequence
   converging in a declared compact core, or has unbounded normalized
   dissipation and, after the normalization in Section 2, a subsequence
   converging to a boundary point of `mathfrak C`.
2. **Complete boundary objects.** Points of `mathfrak C` include all required
   translation and scale profiles, their relative parameters, the expanding-
   domain background, a controlled remainder, the coefficient `alpha`, the
   threshold approach rate, and every interaction defect.  A finite list of
   profiles is sufficient only when the omitted profile tail has a proved
   uniform defect bound; otherwise the boundary object must retain the complete
   countable tree or an equivalent defect measure.
3. **Correct topology.** Convergence in `mathfrak C` controls every input to the
   certificate and the material quantities `E`, `E'`, and `E''`.  It also owns
   periodic-to-Euclidean Leray/Biot--Savart convergence and all cross-profile
   terms.
4. **Boundary functional.** `Psi` has a finite upper-semicontinuous extension
   to `mathfrak C`, or the division-free favorable defect in (39) has a
   lower-semicontinuous extension with an equivalent positive normalization.
5. **Robust local certificates.** For every `z in mathfrak C`, there is an open
   neighborhood `U_z` and a directed positive margin `delta_z` such that every
   realized contact represented in `U_z` satisfies

   ```text
   Psi<=C_0-delta_z.                                        (40)
   ```

   These neighborhoods and margins include every finite, tail, interface,
   rounding, and profile-interaction error.

Then no first logarithmic-barrier crossing occurs.  The existing Osgood theorem
therefore bounds enstrophy and continues this solution globally.

#### Proof

Compactness gives points `z_1,...,z_m` whose neighborhoods cover
`mathfrak C`.  Put

```text
delta=min_(1<=j<=m)delta_(z_j)>0.                           (41)
```

Every realized first contact belongs to some `U_(z_j)`, so (40) gives
`Psi<=C_0-delta`.  Equation (36) then gives

```text
mathcal D'<=-(E'/E)delta<0                                  (42)
```

at that contact, contradicting the necessary first-crossing condition in
(38).  The cubic estimate controls the entries through `E=E_0` and the region
`E<E_0` exactly as in
[critical-efficiency-osgood-criterion.md](critical-efficiency-osgood-criterion.md).
The barrier is forward invariant, and its Osgood growth bounds enstrophy.
`square`

### Why the hypotheses are load bearing

A weakly compact set does not become compact for an open cover formed in a
strong certificate topology.  A cover by single-profile charts does not cover
the two constructions in Section 4.  Pointwise control on every finite profile
does not control a countable remainder.  Decoupling the cubic `S` does not
decouple `mathfrak Q`, because `E''` contains higher material interactions and
the total expression also contains products of sums.

At a sublinear first-contact sequence, the normalized production excess can
approach zero while `q` diverges.  A limiting pair `(alpha,V)` alone loses the
rate in the product

```text
q[alpha S(V)-nu],                                          (43)
```

which appears in (8).  The compactified contact object must therefore retain a
rate coordinate or an equivalent spacetime germ.  At the other end,
`alpha=infinity` requires control of the Euler boundary (16) or a proof that
the branch cannot occur.

No theorem currently in this repository supplies Properties 1--5.

## 8. Why a finite family of B156 local charts is insufficient

B156 proposes a strict radii-polynomial certificate around one exact B56
datum.  Strict radii inequalities could, after a separate parameterized
stability proof, define one robust chart.  They do not themselves provide the
compact set to be covered.

There are five independent gaps.

1. **One datum versus all contacts.** The current operator, approximate center,
   inverse design, and tails are tied to B56.  An atlas requires a common
   parameterized operator and norm for arbitrary contact data and changing
   domains.
2. **Topology.** The normalized `H^1`-vorticity bounds give only Lemma 3, not
   compactness in the B156 Wiener/hybrid norm.
3. **Local time does not cross `T`.** Even if a finite cover supplied a common
   normalized lifespan `tau_*>0`, continuation past a hypothetical terminal
   time from `t_n` would require

   ```text
   q_n^2(T-t_n)<tau_*.                                      (44)
   ```

   Neither super-Osgood concentration nor the finite dissipation measure gives
   (44).
4. **No uniform kinetic toll.** The exact periodic dilations in
   [threshold-local-trajectory-crossings.md](threshold-local-trajectory-crossings.md)
   transport the same normalized threshold-crossing path to increasing
   frequency while its normalized kinetic change is multiplied by `n^(-2)`.
   Local residence or departure cannot therefore be summed using a positive
   scale-independent kinetic cost derived from the endpoint identities alone.
5. **Reachability.** An arbitrary instantaneous smooth state need not be a
   first contact reachable from the fixed initial datum.  Proving an inequality
   on an enlarged state class is valid but potentially too strong.  Excluding
   unreachable adverse states requires a compactification of histories or
   spacetime germs, which is stronger than state compactness.

Accordingly, a B156 atlas must certify the signed contact defect in (39), not
merely local strong existence.

## 9. First falsifiable two-profile defect gate

Before attempting a general profile-tree theorem, test its first nontrivial
boundary: two separated profiles with either diverging translation or diverging
relative scale.

For the fields in Section 4, introduce a physical amplitude `c>0`.  Since
`E(v)=1/2`, the exact instantaneous quantities are

```text
E(cv)=c^2/2,
E'(cv)=c^3S(v)-nu c^2D(v),
A(cv)=4L nu[cS(v)-nu D(v)]/c^2.                            (45)
```

The gate must do all of the following.

1. Choose or exclude parameters satisfying the exact contact equation

   ```text
   A(cv)=C_0[1+log(c^2/(2E_0))],
   c^2/(2E_0)>=1,
   E'(cv)>0.                                                (46)
   ```

2. Reconstruct the complete material scalar
   `mathfrak Q(cv)=E(cv)E''(cv)-2E'(cv)^2` from the full
   Navier--Stokes vector field.  Separate-profile values of `S` are
   insufficient.
3. Pass to the translation and scale boundaries while enclosing every Leray,
   pressure, and cross-profile interaction.
4. Determine the sign of the exact contact defect

   ```text
   G=C_0E'(cv)^2-A(cv)mathfrak Q(cv).                       (47)
   ```

5. Retain a quantitative positive lower bound after the normalized boundary
   passage, not merely convergence of central floating values.

One realized or proved-reachable two-profile contact boundary with `G<=0`
defeats the proposed contact atlas, although it would not by itself prove
blowup.  An admissible state whose reachability is unknown defeats only the
stronger all-state inequality.  A uniform directed `G>0` for the complete
two-profile parameter space would be the first evidence for a bubble-tree
induction.  Logarithms in (46) require directed enclosures; they do not
authorize floating equality.  Threshold pruning or omission of profile
interactions has no theorem effect.

## 10. Established conclusion

The exact bridge now has a sharp boundary.

- Super-Osgood concentration forces critical scales `q_n->infinity` but does
  not bound `alpha_n`.
- The critical normalization produces the coefficient equation (6); its
  unbounded endpoint is an Euler limit.
- Fixed-mass translation and scale dichotomy rule out compactness modulo one
  center and scale.
- Normalized vorticity is unconditionally compact only weakly and locally.
- A finite-cover promotion is correct under Conditional Theorem 5, whose
  missing content is a complete contact-profile compactification and a robust
  favorable barrier defect on every boundary tree.
- Local B156 existence charts do not supply that content and do not alone cross
  a hypothetical terminal time.

Therefore the single-profile compact-atlas route is obstructed.  The
profile-tree/contact-defect theorem and its two-profile gate remain open.  No
regularity theorem, blowup theorem, arbitrary-data result, novelty claim, or
Clay-problem solution follows from this note.
