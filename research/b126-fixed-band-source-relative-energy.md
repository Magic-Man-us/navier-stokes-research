# B126: fixed-band center source and relative-energy audit

Date: 2026-08-29

## Verdict

**GO for unconditional global source and relative-energy estimates; NO-GO for
a strong correction or a global-regularity conclusion.**

Let `c` be the global `K=2` center proved in B125,

```text
c_t=Delta c+E_2Q(c,c),             c(0)=U_0,
g=(I-E_2)Q(c,c).                                          (1)
```

Then, unconditionally,

```text
g in L2([0,infinity);H^-1(T3))                            (2)
```

with an explicit bound derived only from B125's bandlimited `L4` estimate.
The stronger statement `g in L2_tL2_x` also follows from B125's global `H1`
and `L2H2` bounds, with a much worse explicit constant. The exact source
grades `+-3,+-4` give a factor `1/3` when the latter bound is paired against
the correction.

For every Leray--Hopf solution `u` of the full periodic equation with the
same datum, `w=u-c` satisfies a global relative-energy inequality and an
explicit bound in

```text
L_infinity_tL2_x intersect L2_tH1_x.                      (3)
```

This does not improve `u` or `w` beyond the Leray energy class. The source
is not zero, has no sign against `w`, and its high-grade gap is not invariant:
one interaction with the grade-two center can return grade three to grade one
and grade four to grade two. No positive modulated energy found here preserves
a propagated high-grade coercivity beyond the source-pairing gain already used
below while also retaining the exact cancellation of `Q(w,w)`.

## Frozen evidence and provenance

| artifact | SHA-256 |
| --- | --- |
| [proofs/b125-fixed-vertical-band-global-center.md](../proofs/b125-fixed-vertical-band-global-center.md) | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` |
| [tests/test_b125_fixed_vertical_band_global_center.py](../tests/test_b125_fixed_vertical_band_global_center.py) | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` |

The independently reviewed scratch derivation promoted here was
`/tmp/b126_band_center_relative_energy.md`, SHA-256
`fa03543d7a504c08012f696be3551320c7a803b9a9388c2e9fea270208cdf62c`.
The scratch artifact is a provenance record, not a runtime dependency of this
permanent packet.

## 1. Constants inherited from the fixed-band proof

It is useful to retain `K` temporarily and specialize to `K=2` afterward.
Put

```text
N=2K+1,
M=||c_0||_2,
X(t)=||grad c(t)||_2^2,
Z(t)=||Delta c(t)||_2^2.                                  (4)
```

The conserved mean may be removed by a Galilean translation. All estimates
below concern the mean-zero fluctuation; for B56 the mean is already zero.
Let `C_L` be the periodic two-dimensional Ladyzhenskaya constant used in
B125. Its fixed-band inequality is

```text
||F||_4^4
 <=C_L N ||F||_2^2
      (||F||_2^2+||grad_hF||_2^2).                        (5)
```

Define

```text
G_4=(3/4)C_L N M^4,
B=(81/32)C_L^2N^2M^4,
S=X(0)exp(B),
A_0=(27/8)C_LN,
H=X(0)+A_0 S G_4.                                         (6)
```

The direct B125 proof gives

```text
integral_0^infinity ||c||_4^4 dt <=G_4,
sup_(t>=0)X(t)<=S,
integral_0^infinity X(t)dt<=M^2/2.                        (7)
```

Integrating B125's inequality

```text
X'+Z<=A_0||c||_4^4X
```

also gives the explicit global estimate

```text
integral_0^infinity Z(t)dt<=H.                            (8)
```

These constants are finite for each fixed `K`; they are deliberately not
called small.

For `K=2`,

```text
N=5,
G_4=(15/4)C_LM^4,
B=(2025/32)C_L^2M^4,
A_0=(135/8)C_L,
H=X(0)+B S.                                                (9)
```

## 2. A clean energy-level source space

In convective form,

```text
g=-(I-E_K)P_sigma div(c tensor c).                         (10)
```

The three operators `I-E_K`, `P_sigma`, and
`|grad|^-1 div` are contractions on their Fourier Hilbert spaces, with the
tensor norm used for the last operator. Hence, with homogeneous `H^-1`
on mean-zero fields,

```text
||g(t)||_(H^-1)
 <=||c(t) tensor c(t)||_2
 =||c(t)||_4^2.                                           (11)
```

Combining (11) with (7) proves

```text
integral_0^infinity ||g(t)||_(H^-1)^2 dt
 <=G_4=(3/4)C_L(2K+1)M^4.                                (12)
```

In particular, for `K=2`,

```text
||g||_(L2_tH^-1_x)^2<=(15/4)C_LM^4,
||g||_(L2_tH^-1_x)<=sqrt(15C_L/4) M^2.                    (13)
```

This is the strongest clean estimate that uses only energy and the B125
`L4` spacetime bound. It is global in time and does not use the enormous
pointwise `H1` constant `S`.

## 3. A stronger source space with a worse constant

Projection is contractive and the pointwise convective product gives

```text
||g||_2^2<=||c||_4^2||grad c||_4^2.                       (14)
```

Applying (5) to `c` and to the nine components of `grad c`, and using
`X<=Z` and `||grad_h grad c||_2^2<=Z`, yields

```text
||c||_4^2
 <=[C_LN ||c||_2^2(||c||_2^2+X)]^(1/2),

||grad c||_4^2<=[2C_LN XZ]^(1/2).                         (15)
```

Since `||c(t)||_2<=M exp(-t)`, equations (14)--(15) imply

```text
integral_0^infinity ||g||_2^2 dt
 <=C_L N M [S(M^2+S)H]^(1/2).                            (16)
```

Indeed, after taking the suprema of `X` and `M^2+X`, the remaining integral
is `integral ||c||_2 Z^(1/2)`, bounded by
`(M^2/2)^(1/2)H^(1/2)`. Thus

```text
g in L2([0,infinity);L2(T3)).                              (17)
```

This is strictly stronger as a function-space statement than (2), but its
constant contains the exponentially large `S` and is not expected to be the
useful numerical bound.

## 4. Exact orthogonality and the grade-gap gain

The center has grades `|n|<=K`, while

```text
supp_3 g subset {n:K<|n|<=2K}.                            (18)
```

Therefore, for every field `phi` in the retained band and every
vertical-diagonal Sobolev multiplier `A`, whenever the pairing is defined,

```text
<g,A phi>=0.                                               (19)
```

In particular,

```text
<g,c>=<g,c_t>=<g,Delta c>=0,
<g,E_Kw>=0.                                                (20)
```

These are exact signed orthogonalities, not estimates. They explain why the
center energy identity is unaffected by its full-equation defect.

Let `w_>=(I-E_K)w`. Since every grade of `w_>` paired with `g` has
`|n|>=K+1`, vertical Poincare gives

```text
|<g,w>|
 =|<g,w_>}|
 <=(1/(K+1))||g||_2||partial_3w_>||_2
 <=(1/(K+1))||g||_2||grad w||_2.                          (21)
```

For `K=2`, the exact gain is `1/3`. Combining (12), (16), and (21), define

```text
Gamma_K^2
 =min{
      G_4,
      [C_L N M sqrt(S(M^2+S)H)]/(K+1)^2
     }.                                                    (22)
```

Then the source pairing can always be bounded in time using a dual forcing
whose squared norm integrates to at most `Gamma_K^2`. The first entry uses
the direct `H^-1` estimate; the second uses the exact grade gap and the
stronger `L2` source estimate.

Equivalently, one may take the pointwise effective forcing

```text
G_eff(t)=min{||g(t)||_(H^-1), ||g(t)||_2/(K+1)},           (23)
```

for which `integral G_eff^2<=Gamma_K^2`.

For `K=2`,

```text
Gamma_2^2
 =min{
      (15/4)C_LM^4,
      (5/9)C_LM sqrt(S(M^2+S)H)
     }.                                                    (24)
```

There is no favorable sign in `<g,w_>` itself.

## 5. Relative energy against an arbitrary Leray--Hopf solution

Let `u` be any periodic Leray--Hopf solution of

```text
u_t=Delta u+Q(u,u),                 u(0)=c_0,              (25)
```

and set `w=u-c`. Since `c` is smooth and `g` belongs to `L2H^-1`, `c` is an
admissible comparison field in the standard Leray relative-energy argument.
Using

```text
c_t=Delta c+Q(c,c)-g,
```

one obtains, for almost every `t`,

```text
(1/2)||w(t)||_2^2+integral_0^t||grad w||_2^2 ds
 <=-integral_0^t integral (w dot grad)c dot w dx ds
    +integral_0^t <g,w> ds.                               (26)
```

Thus the correction source has the same **plus** sign as in the exact smooth
correction equation

```text
w_t=Delta w+DN(c)w+g+Q(w,w).                              (27)
```

The `Q(w,w)` energy contribution cancels; the transport part
`(c dot grad)w` also cancels. Only the displayed strain term remains.

Let `C_3` be a fixed three-dimensional periodic Gagliardo--Nirenberg constant
such that, for mean-zero `w`,

```text
||w||_4^2<=C_3||w||_2^(1/2)||grad w||_2^(3/2).             (28)
```

Writing `Y=||w||_2^2` and `D=||grad w||_2^2`, equations (28) and
`aD^(3/4)<=D/4+(27/4)a^4` give

```text
|integral (w dot grad)c dot w|
 <=D/4+(27/4)C_3^4X^2Y.                                  (29)
```

The effective forcing in (23) gives

```text
|<g,w>|
 <=D/4+G_eff(t)^2,        integral_0^infinity G_eff^2<=Gamma_K^2. (30)
```

Consequently the weak relative inequality implies

```text
Y'+D<=A_3X^2Y+2G_eff^2,
A_3=(27/2)C_3^4.                                          (31)
```

Because

```text
J:=integral_0^infinity X^2dt<=S M^2/2,                    (32)
```

Gronwall gives the explicit global estimate

```text
sup_(t>=0)||u(t)-c(t)||_2^2
 <=2 Gamma_K^2 exp(A_3J).                                 (33)
```

The correction dissipation is also finite. For example, integrating (31)
and using (33) gives

```text
integral_0^infinity ||grad(u-c)||_2^2dt
 <=2Gamma_K^2[1+A_3J exp(A_3J)].                          (34)
```

Equations (33)--(34) are independent of which Leray--Hopf solution `u` is
chosen. They are enormous finite energy bounds, not smallness estimates.

They are not even the best unconditional size bounds in the energy class.
The separate Leray energy inequality for `u`, the exact energy identity for
`c`, and the triangle inequality already give

```text
ess sup_(t>=0)||u(t)-c(t)||_2^2<=4M^2,
integral_0^infinity ||grad(u-c)||_2^2dt<=2M^2.             (35)
```

Unless an independently sharper source estimate makes `Gamma_K` small,
(33)--(34) are quantitatively weaker than (35). Their value is that they
retain the exact source sign and strain mechanism needed by any later
signed or perturbative refinement; they do not improve the unconditional
energy-class size of `w`.

## 6. Why the grade gap does not propagate

Although `g` starts outside the retained band, the correction does not remain
there. The linear term `DN(c)w` shifts vertical grade by any center grade in
`[-K,K]`. For `K=2`, the allowed one-step returns include

```text
3+(-2)=1,            3+(-1)=2,            4+(-2)=2.       (36)
```

The Leray projector preserves the output grade and therefore does not prevent
these returns. The quadratic term `Q(w,w)` can also combine opposite high
grades into grade zero. Hence neither `(I-E_2)w=w` nor a positive distance
from low grades is an invariant statement.

This blocks a direct use of the vertical Poincare factor as a permanent
damping mechanism. A proof would need a signed mode-resolved return estimate,
not merely the initial support gap.

## 7. Modulated-functional audit

The ordinary relative energy is special because

```text
<w,Q(w,w)>=0.                                              (37)
```

A vertical weight that rewards grades `+-3,+-4`, a negative Sobolev metric,
or a separate high-grade energy generally changes (37) into a nonzero triad
transfer. The interactions in (36) then appear as uncontrolled low/high
exchange terms. Helicity supplies another formal Euler cancellation but is
not positive definite and cannot control `H1`.

The exact orthogonality `<g,E_2w>=0` is already fully used in (21). Adding a
cross term with `c` does not remove the remaining work, because `<g,c>=0`
but `<g,w_>` has no sign. Thus no coercive signed/modulated functional was
found that improves (31) without introducing a transfer term at least as hard
as the original three-dimensional correction nonlinearity.

This is a route-level NO-GO, not a classification theorem for every possible
nonlocal normal form.

## 8. Why these estimates do not upgrade regularity

The class in (3) is exactly the three-dimensional energy class already
available for Leray--Hopf solutions. Even the stronger forcing statement
`g in L2_tL2_x` does not make the nonlinear forced correction equation (27)
globally strong for arbitrary forcing size. To continue a strong correction
one would need, for example, a closed `L_infinity H1 intersect L2H2` bound or
a Serrin-class estimate. Neither follows from (31).

If `g` were zero, (31) with `Y(0)=0` would recover weak--strong uniqueness
against the exact strong center. Here `g` is generally nonzero after launch,
so (33) proves only finite distance from the center, not equality or
uniqueness among Leray solutions.

The constants are also unusable for a limiting argument. `S` contains
`exp(C(2K+1)^2M^4)`, while the direct source bound (12) grows at least
linearly in `2K+1`. No strong estimate uniform in `K` is obtained.

## Truth boundary

B126 proves unconditional global estimates for the prescribed defect source
of the fixed-band projected center and a relative-energy bound against every
Leray--Hopf solution with the same datum. It proves exact band orthogonality,
the high-grade Poincare gain, the correction sign, and the failure of the
high-grade subspace to remain invariant.

It does not prove that the source or correction is small; that the correction
is unique or strong; that Leray--Hopf solutions are unique; that the full B56
trajectory is regular; that any estimate is uniform in `K`; a B106 or B95
handoff; arbitrary-data three-dimensional regularity; or a Clay Millennium
problem solution.
