# Independent review of the B158 bubble-tree atlas boundary

Date: 2026-08-30

Status: `GO`

Reviewed artifact:

```text
proofs/b158-bubble-tree-atlas-boundary.md
SHA-256: 2f9071e12263787e4a39104666eb91a0ab928a29367432b71f336ecec20fa9d5
```

## Verdict

No actionable mathematical defect was found in the reviewed bytes.  The
critical rescaling, surviving coefficient, material-ratio invariance,
translation and scale dichotomies, weak local compactness lemma, logarithmic
contact identity, conditional finite-cover argument, and two-profile contact
gate all withstand independent recomputation.

The truth boundary is also correct.  The note proves an obstruction to a
single-profile compact atlas and a conditional topological implication.  It
does not construct the required profile-tree compactification, verify a B156
certificate on that compactification, prove the favorable contact defect, or
derive Navier--Stokes regularity.

This review used exact algebra and read-only inspection.  It ran no solver, no
large FFT, no physical-grid allocation, and no heavy numerical calculation.

## 1. Critical normalization

For a general Euclidean rescaling

```text
W_(a,lambda)(x)=a W(lambda x),
```

direct change of variables gives

```text
E(W_(a,lambda))=a^2 lambda^(-1) E(W),
D(W_(a,lambda))=a^2 lambda D(W),
S(W_(a,lambda))=a^3 S(W).                                  (R1)
```

The normalized field in source lines 68--87 has `a=q^(-1/2)` and
`lambda=q^(-1)` relative to `v=u/c`.  Formula (R1) therefore gives

```text
E(V)=E(v)=1/2,
D(V)=q^(-2)D(v)=q^(-2)d=1,
S(V)=q^(-3/2)S(v).                                         (R2)
```

This independently confirms source lines 90--107 and 137--147.  Differentiating

```text
V(y,tau)=q^(-1/2)c^(-1)u(x_*+y/q,t_*+tau/q^2)
```

gives

```text
V_tau=-nu Lambda_y V+(c/sqrt(q))Q(V,V).
```

Hence the coefficient is exactly

```text
alpha=c/sqrt(q),
```

with no missing power of `q`, viscosity factor, or torus-volume factor.

Since `c=alpha sqrt(q)`, `d=q^2`, and `c^2=2E_*`, the remaining identities are

```text
E_*=alpha^2 q/2,
D(u(t_*))=c^2d=alpha^2q^3,
alpha^4=8E_*^3/D(u(t_*)).                                  (R3)
```

Also, if `s=S(V)`, then

```text
S(u)=c^3S(v)=alpha^3q^3s,
E'=alpha^2q^3(alpha s-nu),
A=4Lnu q(alpha s-nu)/alpha^2.                              (R4)
```

Thus `E'>0` is exactly equivalent to `alpha s>nu`.  These checks confirm source
lines 100--121 and 149--154.

## 2. Physical scaling, alpha, and the Euler boundary

For the physical field

```text
U(y,tau)=q^(-1)u(x_*+y/q,t_*+tau/q^2),
```

formula (R1) uses `a=q^(-1)` and `lambda=q^(-1)`.  Consequently

```text
E_U=q^(-1)E_u,
D_U=q^(-3)D_u,
(E_U)'=q^(-3)E_u',
(E_U)''=q^(-5)E_u''.                                      (R5)
```

It follows exactly that

```text
mathfrak Q_U
 =E_UE_U''-2(E_U')^2
 =q^(-6)mathfrak Q_u.                                     (R6)
```

Because `L_U=qL`, both

```text
A_U=A_u,
mathfrak Q_U/(E_U')^2=mathfrak Q_u/(E_u')^2
```

are invariant.  The modulus in (R3) is invariant as well:

```text
8E_U^3/D_U=8(q^(-1)E_u)^3/(q^(-3)D_u)=8E_u^3/D_u.
```

This verifies source lines 156--192.  It also confirms that `alpha` is not
removed by the critical scaling and is not a fixed-viscosity amplitude
symmetry.

When `sigma=alpha tau`, division of

```text
V_tau=-nu Lambda V+alpha Q(V,V)
```

by `alpha` gives

```text
V_sigma=Q(V,V)-(nu/alpha)Lambda V.                          (R7)
```

Thus an `alpha -> infinity` boundary is genuinely an Euler boundary.  The note
correctly refuses to extend a heat-based B156 inverse to that endpoint without
a separate uniform argument.

Finally, substitution of (R3)--(R4) gives the source's saturation coordinate:

```text
nu^3E'/(gamma E^3)
 =8nu^3(alpha s-nu)/(gamma alpha^4).                        (R8)
```

No power of `q` survives.

## 3. Translation dichotomy

For disjoint translates `W_-` and `W_+` of a field with
`E(W)=1/2`, `D(W)=1`, locality and homogeneity give

```text
E(2^(-1/2)(W_-+W_+))
 =2(2^(-1))E(W)=1/2,

D(2^(-1/2)(W_-+W_+))
 =2(2^(-1))D(W)=1,

S(2^(-1/2)(W_-+W_+))
 =2(2^(-3/2))S(W)=2^(-1/2)S(W).                            (R9)
```

Each bubble carries enstrophy `1/4` and dissipation `1/2`.  One translation can
keep at most one separated bubble in a fixed Euclidean ball.  The other retains
a fixed positive portion of both components of the vorticity `H^1` norm outside
every such ball.  Global strong `H^1` convergence would imply precisely the
tightness that this construction violates.  Source lines 266--286 are correct.

## 4. Scale dichotomy

For the critical copy

```text
W_(1,lambda)(x)=lambda^(1/2)W_1(lambda(x-x_1)),
```

formula (R1) gives

```text
E(W_(1,lambda))=E(W_1),
D(W_(1,lambda))=lambda^2D_1,
S(W_(1,lambda))=lambda^(3/2)S_1.                            (R10)
```

Disjoint support and amplitudes `sqrt(vartheta)` and
`sqrt(1-vartheta)` therefore yield exactly

```text
E(v_lambda)=1/2,
D(v_lambda)=vartheta D_0+(1-vartheta)lambda^2D_1,
S(v_lambda)=vartheta^(3/2)S_0
 +(1-vartheta)^(3/2)lambda^(3/2)S_1.                        (R11)
```

Taking the fourth and third powers of the leading terms gives

```text
S(v_lambda)^4/D(v_lambda)^3
 ->(1-vartheta)^3S_1^4/D_1^3.                              (R12)
```

The exponent and the surviving power of `1-vartheta` are correct.  Moreover,

```text
q_lambda=sqrt(D(v_lambda))
 ~lambda sqrt((1-vartheta)D_1).
```

After dissipation normalization, the high-frequency profile has relative
frequency `lambda/q_lambda`, which has a finite positive limit, whereas the
`W_0` frequency is `1/q_lambda -> 0`.  A normalization keeping `W_0` at finite
scale instead sends the second frequency to infinity.  Since their relative
scale remains `lambda`, no common scale can make both fixed enstrophy masses
tight.  This confirms source lines 288--341.

## 5. Euclidean fields and periodic charts

A compactly supported smooth divergence-free Euclidean field has zero mean.
Componentwise,

```text
integral W_i
 =integral div(x_i W)
 =0,                                                        (R13)
```

because `div W=0` and the vector field `x_iW` is compactly supported.  If the
support lies strictly inside a periodic chart, its periodic extension is smooth,
divergence-free, and has the same zero mean.  This validates the construction
language at source lines 252--264.

The exact additivity of `E`, `D`, and `S` in Sections 4.1--4.2 uses only local
integrands and disjoint supports.  It does not assert additivity of the Leray
projected evolution or of `E''`.  The note explicitly restores those nonlocal
pressure, Leray, and cross-profile interactions in source lines 400--405 and
629--634.  There is therefore no hidden use of disjoint support to discard the
material terms needed by the contact gate.

The fixed-torus warning at source lines 343--350 is also correct.  General
positive critical scaling changes `T_L^3` to `T_(qL)^3`.  Integer same-torus
dilation maps Fourier support into a proper sublattice and is injective but not
surjective on the full phase space.  It cannot justify quotienting a fixed
periodic phase space by arbitrary positive scales.

## 6. Local compactness topology

For every fixed radius `R`, eventually `R<L_n/2`, so the centered ball embeds
in one periodic chart.  The global bounds

```text
||Omega_n||_2<=M,
||grad Omega_n||_2<=M
```

restrict to a common `H^1(B_R)` bound.  Weak compactness gives a weakly
convergent subsequence in `H^1(B_R)`, and Rellich gives strong convergence in
`L^2(B_R)`.  Interpolation against the uniform `L^6(B_R)` bound then gives the
same subsequence strong in every `L^p(B_R)`, `2<=p<6`.  A diagonal extraction
over integer radii supplies one subsequence for all finite radii.

The divergence constraint passes distributionally.  For every `R`, weak lower
semicontinuity gives

```text
||Omega||_(L2(B_R))<=M,
||grad Omega||_(L2(B_R))<=M,
```

and monotone convergence as `R -> infinity` gives the global bounds stated in
source lines 375--378.  Lemma 3 is valid.

The lemma does not imply the missing atlas compactness.  The limit can be zero;
translations can lose mass at spatial infinity; scale separation can lose mass
at zero or infinite relative frequency; and local vorticity convergence alone
does not supply convergence of the domain-dependent Biot--Savart operator.
Nothing in the lemma upgrades to global strong `H^1` or to the stronger
coefficientwise-sup Wiener/hybrid topology used by B156.  Source lines 391--410
state these limitations accurately.

## 7. Logarithmic contact identity

From

```text
A=Lnu E'/E^2,
mathfrak Q=EE''-2(E')^2,
```

one obtains

```text
A_dot=Lnu mathfrak Q/E^3.                                  (R14)
```

At `E'>0`, the definition

```text
Psi=A mathfrak Q/(E')^2
```

therefore satisfies

```text
(E'/E)Psi
 =(E'/E)(Lnu E'/E^2)mathfrak Q/(E')^2
 =Lnu mathfrak Q/E^3
 =A_dot.                                                    (R15)
```

For `B(E)=C_0[1+log(E/E_0)]`, one has

```text
dB/dt=C_0E'/E.
```

Hence the barrier defect obeys exactly

```text
mathcal D'=(E'/E)(Psi-C_0).                                (R16)
```

At an upward contact in `E>=E_0`, `A=B(E)>=C_0>0`, so `E'>0` and division by
`E'` is legitimate.  The necessary contact condition is `Psi>=C_0`.  Its strict
opposite is equivalently

```text
G=C_0(E')^2-A mathfrak Q
  =(E')^2(C_0-Psi)>0.                                      (R17)
```

Under physical rescaling, `(E')^2` and `mathfrak Q` both gain `q^(-6)`, while
`A` and `C_0=gamma L E_0/nu^2` are invariant because `L` gains `q` and `E_0`
loses `q`.  Thus `G` gains one positive factor `q^(-6)` and its sign is
preserved.  Source lines 412--470 contain the correct sign, strictness, and
normalization.

## 8. Conditional finite-cover theorem

The quantifiers in Conditional Theorem 5 are sufficient.

1. Every realized first contact is represented in one compact metrizable space.
2. The compactification owns complete translation/scale trees, remainders,
   `alpha`, approach rates, and interaction defects rather than only a leading
   profile.
3. Its topology controls the certificate inputs, `E`, `E'`, `E''`, and the
   periodic-to-Euclidean nonlocal operators.
4. The contact functional has the required semicontinuous extension.
5. Every compactified point has an open certificate neighborhood with a strict
   directed margin valid for every realized contact in that neighborhood.

Compactness selects a finite subcover `U_(z_1),...,U_(z_m)`.  Since this family
is finite and every `delta_(z_j)>0`,

```text
delta=min_j delta_(z_j)>0.                                 (R18)
```

Every realized first contact then has `Psi<=C_0-delta`, and (R16) yields

```text
mathcal D'<=-(E'/E)delta<0,
```

contradicting the necessary derivative at an upward crossing.  The separate
cubic estimate controls entries at `E=E_0` and the region below it, after which
the cited kinetic-loss Osgood criterion converts the logarithmic bound on
`A_+` into an enstrophy bound.  The finite-cover argument at source lines
477--538 is logically valid and does not confuse weak compactness with
compactness in the certificate topology.

Properties 1--5 are deliberately much stronger than Lemma 3.  In particular,
the rate coordinate in source lines 549--560 is necessary because the state
limit `(alpha,V)` alone does not determine

```text
q[alpha S(V)-nu],
```

and the endpoint `alpha=infinity` requires an Euler-boundary argument.  These
are correctly retained as assumptions, not inferred from the normalized
quadratic bounds.

## 9. Two-profile contact gate

For `E(v)=1/2` and physical amplitude `c`, homogeneity gives

```text
E(cv)=c^2/2,
E'(cv)=c^3S(v)-nu c^2D(v),
A(cv)=4Lnu[cS(v)-nu D(v)]/c^2.                             (R19)
```

The contact conditions in source lines 621--627 therefore impose exactly

```text
A(cv)=C_0[1+log(c^2/(2E_0))],
E(cv)>=E_0,
E'(cv)>0.
```

The note correctly refuses to infer `mathfrak Q` from the separately additive
values of `S`.  Computing `E''` requires the full Navier--Stokes vector field,
including every cross-profile Leray and pressure interaction.  It also requires
directed control of the normalized strict defect (R17), not merely a favorable
central floating value.

A reachable contact with `G<=0` would indeed rule out the proposed strict
contact atlas without proving blowup.  An adverse state of unknown reachability
would refute only the stronger all-state inequality.  Conversely, uniform
directed positivity on the complete two-profile parameter space is described
only as first evidence for an induction, not as a completed profile-tree
theorem.  The gate at source lines 604--651 has the correct logical scope.

## 10. Truth-boundary audit

The reviewed artifact does not claim any of the following:

- strong single-profile compactness;
- compactness of normalized states in the B156 Wiener/hybrid topology;
- convergence of periodic Biot--Savart or Leray operators from Lemma 3 alone;
- a complete profile decomposition or profile-tree compactification;
- a uniform B156 inverse at the Euler endpoint;
- a favorable sign for the complete material contact defect;
- reachability of arbitrary admissible two-profile states;
- a normalized lifespan long enough to cross a hypothetical terminal time;
- global regularity, blowup, an arbitrary-data theorem, novelty, or a Clay
  Millennium solution.

The source explicitly leaves all of these open at lines 18--22, 181--203,
391--410, 540--562, 564--602, 644--651, and 653--673.  Its established result is
exactly the stated boundary: a single-profile compact atlas is obstructed, and
a finite atlas would require a complete contact-profile compactification plus a
robust favorable defect on every boundary tree.

## Review result

`GO`: no revision is required for the mathematical claims or their stated
scope in the reviewed SHA.  Any later byte change requires a new hash-bound
review.
