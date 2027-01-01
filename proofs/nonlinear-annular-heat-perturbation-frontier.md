# Nonlinear annular heat absorption is conditional on source-to-signal coherence

## Exact scope

The B26 heat theorem has a strict high-frequency margin on a parabolic window. This note gives
an explicit perturbation lemma for one annular block and identifies a viable Navier--Stokes route
to its hypotheses. The route uses velocity Duhamel estimates and then reconstructs the normalized
covector and material velocity. Directly perturbing the covector equation would discard a
same-order covector defect and is not justified.

The perturbation estimate is conditional on a relative source-to-signal bound. An exact B23
Fourier state shows why that condition is independent of an upper Sobolev or Gevrey tail: an
initially zero high block can be generated with a strictly positive high correction pairing. The
result below is therefore neither a trajectory closure theorem nor a continuation or regularity
criterion. It does not solve the Clay Millennium problem.

All Hilbert norms below are enstrophy norms. In the exact block identities, `Delta_K` is the
orthogonal Fourier projection onto the annulus

```text
K<=|k|<=2K,
```

and `Lambda=-Delta`. When a spatially varying transport or paradifferential conjugation is
introduced, the estimates use a smooth cutoff supported on a slightly enlarged annulus and then
recover the orthogonal interior block with a guard band. Without that separation, a sharp-cutoff
commutator needs an explicit boundary-source term.

## A conditional annular absorption lemma with constants

Fix `c>0`, put `T=c/K^2`, and let `g_K=Delta_K h(theta_0)` be the exact base covector block
supported in the annulus. Write

```text
G_K=||g_K||_E>0,                 kappa=D_0/2>0,
a(s)=exp(-s Lambda)g_K,          0<=s<=T.                (1)
```

For the B24 history, let `Pi_s^S` denote sphere parallel transport from `theta_0+s` back to the
base point and keep `R_0=R_(v(theta_0))` fixed. The exact block fields are

```text
bar h_K(s)=Delta_K Pi_s^S h(theta_0+s),
q_K(s)=Delta_K R_0 Pi_s^S W(theta_0+s).                  (1a)
```

Orthogonality of `Delta_K` makes the pairings below the literal contribution of this annulus to
the B24 corrected and raw histories; no principal-symbol replacement has yet been made.

Suppose the transported covector block and the base-horizontal material-velocity block have the
decompositions

```text
bar h_K(s)=a(s)+r_K(s),
q_K(s)=kappa a(s)+z_K(s),                                (2)
```

and, for some `eta_K>=0`,

```text
||r_K||_(Linf_s E)+K||r_K||_(L2_s E)<=eta_K G_K,
||z_K||_(Linf_s E)+K||z_K||_(L2_s E)<=eta_K kappa G_K.  (3)
```

Define the corrected signal, correction, and raw signal by

```text
m_tilde_K(s)=(g_K,q_K(s))_E,
c_K(s)=(bar h_K(s)-g_K,q_K(s))_E,
m_raw,K(s)=(bar h_K(s),q_K(s))_E=m_tilde_K(s)+c_K(s).   (4)
```

The heat comparison pair is

```text
m_0(s)=kappa(g_K,a(s))_E,
c_0(s)=kappa(a(s)-g_K,a(s))_E.                           (5)
```

B26 gives

```text
||c_0||_(L2(0,T))<=rho(c)||m_0||_(L2(0,T)),
rho(c)=1/sqrt(6(1-exp(-2c))).                            (6)
```

The annular upper edge also gives, for every `0<=s<=T`,

```text
(g_K,a(s))_E>=exp(-4c)G_K^2.
```

Consequently

```text
||m_0||_L2>=kappa exp(-4c)G_K^2 sqrt(c)/K.               (7)
```

Set

```text
C_c=exp(4c)/sqrt(c).                                    (8)
```

Cauchy--Schwarz, contractivity of the heat semigroup, and (3) give

```text
||m_tilde_K-m_0||_L2
 <=G_K||z_K||_L2
 <=C_c eta_K ||m_0||_L2,                                (9)

||c_K-c_0||_L2
 <=||a-g_K||_Linf||z_K||_L2
   +kappa||a||_Linf||r_K||_L2
   +||r_K||_Linf||z_K||_L2
 <=C_c(3 eta_K+eta_K^2)||m_0||_L2.                     (10)
```

Here `||a-g_K||_Linf<=2G_K`; this is the source of the coefficient three. If
`C_c eta_K<1`, (6), (9), and (10) prove the explicit conditional estimate

```text
||c_K||_L2/||m_tilde_K||_L2
 <=[rho(c)+C_c(3 eta_K+eta_K^2)]/[1-C_c eta_K].         (11)
```

It is strictly absorbable under the hand-checkable condition

```text
c>(1/2)log(6/5),
C_c(4 eta_K+eta_K^2)<1-rho(c).                          (12)
```

The second inequality implies `C_c eta_K<1`, so (11) has a positive denominator. No asymptotic
notation is hidden in (11)--(12).

## The principal raw history is even stronger

There is an exact comparison in the unperturbed model that does not subtract the correction. Put

```text
phi(s)=(g_K,exp(-s Lambda)g_K)_E.
```

Then

```text
m_0(s)=kappa phi(s),
m_raw,0(s)=m_0(s)+c_0(s)=kappa phi(2s).                 (13)
```

Since `phi` is positive and decreasing,

```text
||m_raw,0||_L2(0,T)^2
 =(1/2) integral_0^(2T)|m_0(u)|^2 du,

(1/2)||m_0||_L2(0,T)^2
 <=||m_raw,0||_L2(0,T)^2
 <=||m_0||_L2(0,T)^2.                                  (14)
```

This holds for every `T>0`; it needs no lower threshold on `K^2T`. For nonzero positive spectral
measure and finite `T`, both inequalities in (14) are strict. The constants are nevertheless
uniformly sharp: the upper ratio tends to one as `T` tends to zero, while a single spectral rate
tends to the lower squared ratio `1/2` as `T` tends to infinity. The latter is exactly the B25
isolated-mode infinite-window ratio.

The perturbed raw signal differs from `m_raw,0` by at most

```text
C_c(2 eta_K+eta_K^2)||m_0||_L2.                         (15)
```

In particular, the explicit lower bound is

```text
||m_raw,K||_L2
 >=[1/sqrt(2)-C_c(2 eta_K+eta_K^2)]||m_0||_L2.          (15a)
```

Thus `C_c(2 eta_K+eta_K^2)<1/sqrt(2)` transfers raw-history coercivity. Formula (14) is stronger
than estimating `m_tilde` and `c` separately in the principal heat model. It still does not
prevent cancellation between different scalar frequency blocks, and it does not manufacture the
missing source-to-signal lower bound in (3).

## Why the nonlinear route starts from velocity

Use the exact viscous clock `theta=nu(t-t_0)`. The normalized shape equation is

```text
v_theta+Lambda v=F(v,y),
F(v,y)=a(v,y)N(v)-b(v,y)v,
a=(y+3)D/(3S),                  b=yD/3.                  (16)
```

The direct covector equation is not a heat equation plus a lower-order forcing. In the repository
notation `C_H=A_v[Lambda v-Dv]-P_v Lambda h`, it is exactly

```text
nabla_theta h+P_v Lambda h
 =[2D(y+3)/3]nabla_Y h-C_H.                             (17)
```

The field `C_H` is a same-order covector defect. B18 supplies exact states where its pairing has
both signs and where it defeats a naive strict relative absorption. Treating the right side of
(17) as a lower-order Duhamel error would therefore be circular.

Instead, solve (16) and reconstruct the two high symbols from velocity. With `s=grad_E S`,

```text
h=-(2/D)Lambda v+L_h,                  L_h=s/S-v,
W=v_theta=-Lambda v+F.                                  (18)
```

At a base time `theta_0`, freeze `D_0=D(theta_0)`. Distinguish the exact B24 covector block from
its order-two velocity symbol:

```text
g_K=Delta_K h(theta_0)=g_K^p+ell_K,
g_K^p=-(2/D_0)Lambda Delta_K v(theta_0),
ell_K=Delta_K L_h(theta_0),

q_heat,K(s)=-Lambda exp(-sLambda)Delta_Kv(theta_0)
           =(D_0/2)exp(-sLambda)g_K^p.                  (19)
```

The abstract comparison in (1)--(5) must use the exact `g_K`, because that is what appears in the
B24 corrected observation. Rewriting (19) relative to `g_K` adds
`-kappa exp(-sLambda)ell_K` to `z_K`. Likewise, rewriting the transported covector relative to
`exp(-sLambda)g_K` adds
`Delta_K L_h(theta_0+s)-exp(-sLambda)ell_K` to `r_K`, besides the Duhamel and coefficient-
variation errors. Since `L_h` is in `H^(2+sigma)` below, both additions have exactly the
`K^(-1-sigma)` enstrophy bound used in (23). Thus the velocity principal symbol proves the
abstract decomposition without replacing the exact B24 base covector by a different field.

## A proof-ready velocity-Duhamel route

Let `0<sigma<=1`. On `[theta_0,theta_0+T]`, assume a smooth constant-rank normalized solution and
fixed constants

```text
0<S_*<=S<=S^*,        0<D_*<=D<=D^*,
|y|+|y_theta|+|D_theta|<=M,
sup_s ||v(theta_0+s)||_(H^(3+sigma))<=M,
||Gamma_(v(theta_0))^(-1)||<=M.                         (20)
```

The last assumption and the three-dimensional product theorem give

```text
F in Linf H^(2+sigma),             L_h in Linf H^(2+sigma), (21)
```

with constants depending only on the displayed chart bounds and `M`. This is the natural integer
threshold for this route: one derivative in the quadratic nonlinearity followed by the two-
derivative heat resolvent leaves one ultraviolet power. No `H^4` or `H^5` hypothesis is needed if
one estimates the endpoint difference in (18), rather than estimating `A_theta[W]` pointwise.
The last condition in (20) is the quantitative fixed-translation-chart hypothesis; constant rank
without a lower Gram eigenvalue would not provide a uniform projector constant.

Duhamel's formula, the annular spectral gap, and (21) yield

```text
||Delta_K(v(theta_0+s)-exp(-sLambda)v(theta_0))||
    _(Linf_s H^3)
 <=C M K^(-1-sigma),

||Delta_K(v(theta_0+s)-exp(-sLambda)v(theta_0))||
    _(L2_s H^3)
 <=C M K^(-2-sigma).                                   (22)
```

Indeed `||Delta_K F||_(H^3)<=C K^(1-sigma)||F||_(H^(2+sigma))`, while
`integral_0^s exp(-(s-r)K^2)dr<=K^(-2)`; the second line gains `sqrt(T)=sqrt(c)/K`.
The exact regression also evaluates a literal manufactured one-mode Duhamel integral. For
`f_K(r)=1+K^2r`, the scalar mode with zero initial value satisfies

```text
integral_0^s exp(-K^2(s-r))(1+K^2r)dr=s.                (22a)
```

This follows by evaluating `[r exp(-K^2(s-r))]_0^s`. On `0<=s<=c/K^2`, its exact norms are

```text
||s||_Linf=c/K^2,              ||s||_L2^2=c^3/(3K^6).  (22b)
```

Thus the test compares the literal finite-window Duhamel response at several `K`, including the
extra `sqrt(T)` in `L2`, rather than encoding only the infinite-window divisor `K^(-2)`.
Using (18), the bounded scalar rates in (20), and the high tail of (21) gives the same absolute
orders for the covector remainder `r_K` and material-velocity remainder `z_K`:

```text
||r_K||_(Linf_s E)+K||r_K||_(L2_s E)
 +kappa^(-1){||z_K||_(Linf_s E)+K||z_K||_(L2_s E)}
 <=C_(c,M,S_*,D_*) K^(-1-sigma).                        (23)
```

To obtain (2)--(3), (23) must be combined with the relative envelope condition

```text
eta_K:=C_(c,M,S_*,D_*)K^(-1-sigma)/G_K,
G_K>0.                                                   (24)
```

The conclusion is useful only along cutoffs for which `eta_K` satisfies (12). An upper
`H^(3+sigma)` or Gevrey tail does not imply this relative nondegeneracy: it controls the numerator
in (24), not the possibly zero or much smaller denominator.

### Transport, quotient, and cutoff bookkeeping

For the B24 observation, sphere-parallel-transport the moving vector back to the base state and
then apply the fixed translation projector `R_0`. Under (20), the sphere connection differs from
the identity by `O(T)=O(K^-2)` in the relevant bounded operator norms. The fixed projector changes
an annular field only through its pairings with the three base translation directions; their
annular tails obey the same `H^(3+sigma)` estimate. These contributions fit inside (23).

Every Fourier cutoff commutes exactly with `Lambda` and the Leray projector. If a spatially
varying transport coefficient is isolated, a smooth enclosing dyadic cutoff has an order-zero
commutator `[Delta_K,a] grad`, whose accumulated contribution on the `K^-2` window is one power
smaller than its order-one transport term. The exact orthogonal interior block is then recovered
through the guard band. A sharp cutoff alone has no such smooth-symbol estimate. A moving cutoff
`K(s)` introduces `dot Delta_K`; for `K(s)` proportional to `s^(-1/2)` that term is heat-order,
not a perturbation.

A Lagrangian or paradifferential conjugation may absorb the skew leading transport, but it turns
`Lambda` into a variable, generally non-self-adjoint operator and changes the spectral kernel
behind (6) and (14). It can improve the additive estimate (23); it cannot by itself prove the
relative lower bound (24).

## Exact source-to-zero-signal certificate

Take the first common-fiber field `exclude_nonnegative_1` from B23, with conjugate negative modes,
and normalize `v=w/sqrt(Q)`. Its homogeneous exact invariants are

```text
Q=13600,                  S_raw=6052,                  D_raw=63200. (25)
```

At `y=0`, reconstruct (18), differentiate both fields along the actual `theta` dynamics, and use
the complete finite Fourier convolution domains. Both endpoint fields `h` and `W` are supported
at squared shells at most `21`. Their material derivatives have the identical high support

```text
{|k|^2: |k|^2>21}
 ={24,25,26,29,30,33,34,35,38,46,49},                  (26)
```

containing exactly 26 signed modes. Nevertheless exact coefficient-sum Parseval gives

```text
(P_>21 h_theta,P_>21 W_theta)_E
 =1331487386163356112197071939840000
  /6478882259436382570707933
 >0.                                                     (27)
```

The calculation differentiates the full stretching gradient, the `S,D` coefficients, the
amplitude coordinate, and the nonlinear term. Applying the sphere connection subtracts only a
multiple of the base field, so it does not change (26)--(27). The translation Gram determinant is
positive. Applying the fixed translation projector `R_0` subtracts only the three base
translation directions, again supported below the cutoff, and therefore leaves the high block
and (27) unchanged.

Thus the high endpoint signal is exactly zero while its nonlinear time derivative is not: a
source can populate the correction block without a pre-existing principal high signal. This is a
finite Fourier certificate that an absolute smoothing estimate alone cannot imply
`eta_K->0`. It does not contradict a conditional relative estimate imposed as an independent
frequency-envelope hypothesis.

Under the critical enstrophy isometry

```text
(U_n f)(x)=n^(-1)f(nx),
```

the exact fields scale as

```text
h(U_n v)=U_n h(v),                  W(U_n v)=n^2 U_n W(v),
h_theta(U_n v)=n^2 U_n h_theta(v),
W_theta(U_n v)=n^4 U_n W_theta(v).                       (28)
```

The support in (26) is multiplied by `n`, its signed-mode count stays 26, and (27) is multiplied
by `n^6`. This dilation is not a bounded countersequence under (20): the `H^(3+sigma)` norm grows,
and any fixed positive prior smoothing age rescales like `n^-2`.

## Positive prior age, Gevrey tails, and the escape-time hybrid

A positive prior viscous age can prove an additive tail. If, for some `rho>0`,

```text
||exp(rho Lambda^(1/2))v(theta_0)||_(H^3)<=M_rho,
```

then annular velocity leakage is exponentially small, and the Duhamel contribution above a
slightly smaller analytic radius is `O(K^(-1)exp(-rho'K))`. This is still an upper bound. Without
a matching lower envelope for `G_K`, it does not imply (24).

The sibling theorem `escape-time-parabolic-window-alignment.md` supplies a different conditional
architecture. For a subcritical Besov size `M_B` and `0<epsilon<1`, its cited local lifespan and
upper essential frequency have the reciprocal scales

```text
T_* proportional to M_B^(-2/(1-epsilon)),
K_high proportional to M_B^(1/(1-epsilon)),
K_high^2 T_*=constant.                                  (29)
```

At `K=A K_high`, the transport-to-diffusion ratio has the super-high decay

```text
O(A^(-(1-epsilon))).                                    (30)
```

Equation (30) controls only the low--high transport piece. The dyadic bookkeeping relevant to a
high output block is

| interaction | model term | differentiated scale | what remains to prove |
| --- | --- | --- | --- |
| low--high | `u_low grad u_K` | `K` | sum the low coefficient bound uniformly in the cutoff |
| high--low | `u_K grad u_low` | `K_low` | control the high amplitude and the low-shell sum |
| high--high | `u_K grad u_K'` | `K` | control resonant output and leakage across the guard band |

The exact test ledger records the corresponding derivative-to-heat ratios `1/K`, `K_low/K^2`,
and `1/K` at one representative pair of shells. Those powers do not themselves prove a bilinear
estimate: the amplitudes and the sum over dyadic partners are different in the three rows.

The escape-time scaling therefore suggests a proposed route toward replacing the global
hypothesis (20); it does not replace (20) in the present theorem. Such a theorem still needs a
periodic analogue, quantitative normalized-chart bounds, and cutoff-uniform Besov/paraproduct
Duhamel estimates for the low--high, high--low, and high--high pieces. It also needs reconstruction
and guard-band estimates that carry the resulting velocity bounds through `L_h`, the exact `h`
and `W`, sphere transport, and the fixed translation projector without losing uniformity in the
cutoff. At the essential edge `A=1`, the ratio is only order one. More importantly, even those
additive estimates would control dyadic velocity blocks, not the scalar B24 history, and would not
supply the source-to-signal condition (24), prevent cancellation among blocks, or give a
finite-window Gramian lower bound.

The exact part of the combined frontier is narrower: parabolic time is long enough for strict
principal heat absorption, and (22) gives additive smoothing under (20). Escape-time alignment is
a proposed mechanism for recovering comparable super-high estimates from weaker data, subject to
the cutoff-uniform obligations above. What remains open is that analytic step and a relative
frequency-resolved observability bridge on the finite essential window, together with
low-frequency history coercivity and scalar cancellation control. No such bridge is asserted
here, so this packet proves no trajectory closure, continuation, blowup, or global regularity
theorem and does not solve the Clay Millennium problem.
