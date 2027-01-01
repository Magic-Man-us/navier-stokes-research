# B183: the exact backward-range frontier of the B182 contact

## Result and boundary

Let `u_*` be the ray-optimal one-packet Gaussian state certified in B182 at
`lambda=10^7`. This note proves six exact facts.

1. The terminal-value problem has viscosity- and concentration-free operator
   coefficients in critical variables; the normalized target and its torus
   still depend on the concentration.
2. The B182 target belongs to the range of the **linear** heat semigroup for
   exactly the scale-free backward times `0<=sigma<1/4`.
3. Its contact reference satisfies

   ```text
   32<z_*<100,
   E_ref/E_*<2^(-32),
   1-E_ref/E_*>1-2^(-32).
   ```

4. A heat/shear/Beltrami ray has an exact full-PDE first upward canonical
   contact with its actual launch enstrophy, but only at `z=-3/2` and
   `E'<0`.
5. For every actual 2D3C trajectory, varying only the vertical scalar
   amplitude reduces the necessary dangerous-contact gate to the endpoints
   and positive roots of one explicit quadratic.
6. Applying that screen with the existing exact B51--B52 Hilbert enclosure
   excludes every scalar amplitude of the B46 orbit on its strongest common
   certified horizon.

The first two facts do **not** combine into a nonlinear backward solution. A
fixed Gaussian Fourier weight is not a convolution algebra, and no Banach-
scale compatibility construction is supplied here. Consequently B183 proves
neither that the B182 pair has a forward preimage nor that it does not. It
does not certify or exclude a dangerous first contact, continuation, blowup,
regularity for arbitrary data, or the Clay theorem.

## 1. Critical backward variables

B182 uses

```text
V_lambda(x)=lambda^(1/2) sum_(m in Z^3)
              W(lambda(x-x0+2pi m)),
c_theta=4nu D(V_lambda)/(3S(V_lambda)),
u_*=c_theta V_lambda.
```

Put

```text
alpha_lambda=4D(V_lambda)/(3lambda^(1/2)S(V_lambda)),
U_lambda(y)=alpha_lambda sum_m W(y+2pi lambda m).
```

Then, identically rather than asymptotically,

```text
u_*(x)=nu lambda U_lambda(lambda(x-x0)).                 (1)
```

For a putative solution ending at `u_*` at time `t_*`, define

```text
sigma=nu lambda^2(t_*-t),
v(sigma,y)=u(t_*-sigma/(nu lambda^2),x0+y/lambda)/(nu lambda).
```

Writing `Q(v,v)=P(v dot grad v)`, the forward equation is

```text
U_s-Delta U+Q(U,U)=0,
```

and the terminal-value equation is

```text
v_sigma+Delta v=Q(v,v),       v(0)=U_lambda.             (2)
```

Its formal backward mild form is

```text
v(sigma)=exp(-sigma Delta)U_lambda
 +integral_0^sigma exp(-(sigma-r)Delta)Q(v(r),v(r))dr.   (3)
```

The differential operator in `(sigma,y)` has no explicit `nu` or `lambda`, but
this does not remove concentration from the terminal-value problem:
`U_lambda` still depends on `lambda` and lives on the torus of side
`2pi lambda`. Changing viscosity only changes the clock. Increasing `lambda`
could change nonlinear range compatibility through the target or growing
domain, and B183 proves no monotonicity in that parameter.

## 2. Exact linear inverse-heat radius

Use the B182 raw Fourier convention

```text
hat f(k)=V_T^(-1) integral_T3 f(x)exp(-ik dot x)dx,
V_T=(2pi)^3.
```

Unfolding the periodization gives

```text
hat V_lambda(k)=V_T^(-1)lambda^(-5/2)
 exp(-ik dot x0)hat W(k/lambda).                         (4)
```

Since every component of `W` is a polynomial times `exp(-|x|^2)`, Gaussian
Fourier differentiation gives

```text
hat W(xi)=P(xi)exp(-|xi|^2/4)                            (5)
```

for a nonzero polynomial vector `P`. On the first coordinate axis the third
component is explicit:

```text
hat W_3(xi,0,0)
 =pi^(3/2) xi^2(xi^2-6)exp(-xi^2/4)/16.                 (6)
```

The harmless global sign depends on the Fourier/curl sign convention and has
no role below; the displayed B182 convention gives (6).

The inverse heat multiplier in the `y` variables is
`exp(sigma |k|^2/lambda^2)`. Equations (4)--(5) show that for every
`0<=sigma<1/4` the remaining Gaussian

```text
exp[-(1/4-sigma)|k|^2/lambda^2]
```

dominates the finite polynomial, so the inverse is square summable.

The endpoint and exterior fail, not merely the available estimate. Take
`k=(n,0,0)`. The factor in (6) could vanish for a positive integer `n` only
if `n^2=6lambda^2`. For `lambda=10^7`,

```text
v_2(6lambda^2)=15,
```

which is odd, whereas the two-adic valuation of an integer square is even.
Thus the axis coefficient is nonzero for every positive `n`. At `sigma=1/4`
the Gaussian cancels and the coefficients grow polynomially; for
`sigma>1/4` they grow exponentially. Therefore

```text
exp(-sigma Delta_y)U_lambda is in L2
iff 0<=sigma<1/4.                                       (7)
```

In physical time the strict window is

```text
0<T<1/(4nu lambda^2)=2.5*10^(-15)/nu.                   (8)
```

This is an exact statement about the linear heat range only.

## 3. Why (7) is not a nonlinear preimage theorem

For the fixed Gaussian Fourier weight `w_a(k)=exp(a|k|^2)`, convolution would
require a uniform bound on

```text
w_a(p+q)/(w_a(p)w_a(q))=exp(2a p dot q).                (9)
```

Taking `p=q=ne_1` makes (9) tend to infinity, so the fixed Gaussian-weighted
sequence space is not a convolution algebra. The same obstruction survives
the divergence-free Navier--Stokes symbol. Take

```text
p=(n,0,0),     u_p=e_2,
q=(n,1,0),     u_q=e_3.
```

Both coefficients are divergence free, `q dot u_p=1`, and
`P_(p+q)u_q=u_q`; the reverse ordered interaction vanishes. Thus the
quadratic coefficient at `p+q` is nonzero while its Gaussian-weight ratio is
`exp(2an^2)`. The generic quadratic estimate in (3) therefore loses Gaussian
exponent, so the forward analytic-strip/Wiener argument cannot be reversed by
replacing an exponential weight with this fixed Gaussian weight.

This failure is a no-go for that fixed-weight proof architecture.
It is not a range obstruction for Navier--Stokes. A decreasing Gaussian scale,
a compatibility hierarchy, or another Banach-scale construction could in
principle behave differently.

## 4. The contact requires an extreme backward enstrophy drop

B182 gives the exact upper bound

```text
Theta <
736787189516525344656695172797353164800000000
--------------------------------------------------------
3615173706106759134270210474796053923331123562673933301279
<33(4/11)^32.                                           (10)
```

The elementary bounds `2<e<11/4` imply

```text
33(4/11)^32<33e^(-32)=g(32),
g(z)=(1+z)e^(-z).
```

Since `g` is strictly decreasing for `z>0`, and B182 already proved
`z_*<100`,

```text
32<z_*<100.                                             (11)
```

Consequently

```text
e^(-100)<E_ref/E_*=e^(-z_*)<e^(-32)<2^(-32),           (12)
1-E_ref/E_*>1-2^(-32).                                  (13)
```

The terminal vector field points in the necessary backward direction. At the
ray optimum,

```text
E'(u_*)=nu c_theta^2 D(V_lambda)/3>0.
```

Therefore a strong backward branch, if it exists, has endpoint derivative

```text
d/dsigma log E(v)|_(sigma=0)
 =-D(V_lambda)/(3lambda^2E(V_lambda)).                  (14)
```

The two-sided B182 one-percent bounds give

```text
D(V_lambda)/(lambda^2E(V_lambda))
 >=(99/101)(d0/e0)=9657406/325927,

D(V_lambda)/(lambda^2E(V_lambda))
 <=(101/99)(d0/e0)=88672546/2875257,

-88672546/8625771
 <=d/dsigma log E(v)|_0
 <=-9657406/977781.                                     (15)
```

If that endpoint slope were frozen, the time for a logarithmic drop of `32`
would lie in the exact interval

```text
138012336/44336273
 <=T_frozen
 <=15644496/4828703,

3<T_frozen<4.                                           (16)
```

scale-free time units to obtain the logarithmic drop in (11), while the
linear radius is `1/4`. Equation (16) is deliberately labeled diagnostic: an
actual backward derivative need not remain fixed. It cannot prove
nonreachability.

## 5. An actual first upward contact exists in the wrong sector

Let `Lambda v=lambda v` and `P(v dot grad v)=0`. A one-mode shear or a
same-eigenvalue Beltrami field supplies such a smooth periodic `v`. The exact
solution

```text
u(t)=a exp(-nu lambda t)v
```

has `E(t)=E0 exp(-s)` with `s=2nu lambda t`. Put

```text
kappa=2nu^4lambda/(gamma E0^2).
```

Direct substitution in the canonical gap gives

```text
F/C0=s-1-kappa exp(s).                                   (17)
```

Choose

```text
E0^2=4nu^4lambda exp(3/2)/gamma,
kappa=exp(-3/2)/2.
```

At `s_*=3/2`, equivalently `t_*=3/(4nu lambda)`,

```text
F=0,
z=-3/2,
r=exp(-3/2),
theta r=-1/2,
d/dt(F/C0)=nu lambda>0.                                 (18)
```

Moreover `d_s(F/C0)=1-kappa exp(s)>0` on `[0,3/2]`, while
`F(0)<0`. Hence (18) is the first upward contact on that orbit.

This closes a quantifier loophole: an actual-`E0` first upward contact is
possible if negative `z` and negative production are allowed. It says nothing
against a barrier restricted to `z>=0` or `E'>0`.

## 6. Exact all-amplitude 2D3C screen

Let `(v,b)` be any smooth solution of the 2D Navier--Stokes/passive-scalar
system. For every real `alpha`,

```text
u_alpha=(v,alpha b)
```

is an exact global 2D3C solution. At a fixed time put `a=alpha^2`. The
kinetic energy, enstrophy, and enstrophy production are affine:

```text
H=Hv+aHb,       E=Ev+aEb,       R=Rv+aRb.               (19)
```

Every dangerous canonical contact must pass the B181 kinetic gate

```text
Xi_H(a)=nu^3R/[gamma E^2H]>=1.                           (20)
```

On every interval where `E,H>0`, differentiation of (20) gives a positive
denominator times

```text
P(a)=Rb E H-2Eb R H-Hb R E.                             (21)
```

This is the explicit quadratic

```text
P_0=Rb Ev Hv-2Eb Rv Hv-Hb Rv Ev,

P_1=Rb(Ev Hb+Eb Hv)
    -2Eb(Rv Hb+Rb Hv)-Hb(Rv Eb+Rb Ev),

P_2=-2Rb Eb Hb.                                         (22)
```

Thus the exact maximum over `a>=0` is decided by `a=0`, the positive roots of
(22) that retain `R>0`, and the limit `a->infinity`. No amplitude grid is
needed.

### Exact B46 all-amplitude no-go on the B52 horizon

For B46, use parabolic time `s=L^2t`, `L=2197`, and the strongest existing
common Hilbert horizon

```text
0<=s<=S_H=19/20000000000.                                (23)
```

Write `b_alpha=alpha b_1`. The B51 center and support-uniform Hilbert tail
were constructed at scalar scale `20`; every primitive scalar quadratic
therefore rescales exactly by `1/400`. Exact Horner interval evaluation and
the B52 common-horizon error radius give, uniformly on (23),

```text
P_b>540000000000000000000,
T_b<1000000.                                             (24)
```

Here `P_b` is scalar palinstrophy and `T_b` is scalar stretching. Hence

```text
R_b=T_b-P_b<-539999999999999000000<0.                   (25)
```

The planar one-shell base has `R_v=-P_v<0`, so for every finite `a>=0`,

```text
R(a,s)=R_v(s)+aR_b(s)<0,
Xi_H(a,s)<0<1.                                          (26)
```

As `a->infinity`, `Xi_H` approaches zero from below, so its supremum is zero
and is not attained.

The stationary quadratic also has exact geometry. Put
`A=E_v,B=E_b,C=H_v,K=H_b,U=-p,V=-q`, where `p,q>0`. Its coefficients can be
written

```text
c0=VAC-U(2BC+KA),
c1=-B(VC+3UK),
c2=-2VBK.
```

The one-shell base gives `p/A=20L^2` and `p/C=200L^4`. Scalar energy decay,
(25), and the launch values imply

```text
B<900000000000,       K<3000,

40L^2B+200L^4K
 <187743975073488600000<q.                               (27)
```

Therefore `c0<0<c1,c2`; the quadratic has one negative root and one positive
root, and the positive root is a strict minimum of `Xi_H`. Equations
(24)--(27) discharge the all-amplitude gate without sampling.

This result excludes only the B46 scalar-amplitude orbit on (23). It does not
decide later B46 times or other 2D3C profiles.

## 7. Truth boundary and next gate

B183 certifies the exact coefficient-normalized backward equation, the sharp **linear**
inverse-heat radius, the contact's `2^-32` enstrophy-ratio gap, an actual first
contact in the irrelevant negative sector, the all-amplitude 2D3C quadratic
screen, and the B46 all-amplitude no-go on (23).

It does not construct a nonlinear backward solution, a forward preimage of
the B182 target, a positive-production first contact, or a full-PDE range
obstruction. The next falsifiable steps are:

1. apply (22) with rigorous trajectory enclosures to an actual 2D3C orbit;
2. if it passes, promote the crossing to a genuinely 3D neighborhood by
   quantitative local continuous dependence;
3. otherwise optimize the genuinely 3D accumulated-action functional from
   B160 rather than continuing static state searches.

The exact verdict is

```text
EXACT_B182_LINEAR_BACKWARD_RADIUS_AND_POSITIVE_SECTOR_REACHABILITY_FRONTIER_ONLY
```

The 3D Navier--Stokes Clay problem remains unsolved.
