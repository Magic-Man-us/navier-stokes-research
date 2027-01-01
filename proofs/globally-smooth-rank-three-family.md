# A globally smooth rank-three perturbation family

## Theorem

Let the periodic cube be `T^3=(R/2pi Z)^3`, let `L=2pi` and `nu=1/100`, and use

```text
u(x) = sum_k u_hat(k) exp(i k.x),              V=(2pi)^3.
```

Set

```text
s = (sqrt(17)-1)/8,       Z = 1/sqrt(V(2+s)),
a_star = 8 nu (1+2s) sqrt(V(2+s))/sqrt(2s).
```

Define the real planar field `Phi` by

```text
Phi_hat(1,0,0)   = Z (0,1,i)/sqrt(2),
Phi_hat(0,1,0)   = Z (1,0,i)/sqrt(2),
Phi_hat(-1,-1,0) = Z (i sqrt(s)/2,-i sqrt(s)/2,sqrt(s)/sqrt(2)),
Phi_hat(-k)      = conjugate(Phi_hat(k)),
```

with every other coefficient zero, and put `v_0=a_star Phi`. This is exactly the datum certified
in `certified-local-persistence.md`. For

```text
psi(x) = 2 e_1 cos(x_3),                 u_0^epsilon = v_0 + epsilon psi,
```

there is an `epsilon_star>0` such that every real `epsilon` with
`0<|epsilon|<epsilon_star` has all of the following properties.

1. The three-dimensional periodic Navier--Stokes equations with datum `u_0^epsilon` have a unique
   global smooth solution `u^epsilon`.
2. The initial Fourier support has integer rank three and no nonzero common normal. Moreover, the
   mixed mode `(1,0,1)` is generated immediately, with the exact repository-convention identity

   ```text
   u_hat_t(1,0,1)|_0 = -i epsilon B e_2,
   B = 4 nu (1+2s)/sqrt(s) > 0.
   ```

3. On the full closed interval `0 <= t <= 1e-6`,

   ```text
   E(t) > 0,      Q(t) > 10,      A(t) > 0,      A_dot(t) > 0,
   Q = E E'' - 2(E')^2,           A = 2pi nu E'/E^2.
   ```

4. The solution leaves the positive, nondecreasing-efficiency regime before time 40: either E
   reaches zero first or A_dot becomes negative. In the first alternative `A` has left its domain
   of definition; this theorem does not silently replace that alternative by a claim that
   `A_dot<0`.

This is an explicit full-rank family inside Iftimie's near-2D perturbative class. It is outside the
common-normal and 2D3C Fourier-lattice subclasses, but it is not asserted to be outside all
invariant or previously known regular classes. It does not prove generic three-dimensional
regularity and does not solve the Clay Millennium problem.

## The exact planar certificate

The orthonormal coefficient is `u_k=sqrt(V) u_hat(k)`, so the homogeneous Sobolev norms and
enstrophy are

```text
||u||_n^2 = sum_(k != 0) |k|^(2n) |u_k|^2,
E(u) = (1/2)||curl u||_L2^2 = (1/2)||u||_1^2.
```

Direct Parseval substitution in the six displayed coefficients gives `K(Phi)=1`; hence
`K(v_0)=a_star^2` and `||v_0||_L2^2=2a_star^2`.

The exact proof in `certified-local-persistence.md` constructs the global 2D3C solution `v(t)`
from `v_0` and proves, on `0 <= t <= 1e-6`,

```text
||v(t)-v_0||_3 <= 6e-6,                 ||v(t)||_3 < 10,
Q(v(t)) > q_star := 119724053/10000000,
E(v(t)) > (1/2)(5-6e-6)^2,
A(v(0)) = s/[32(2pi)^2(1+2s)(1+s)^2] > 0.
```

It also proves that `Q` is Lipschitz on the closed homogeneous `H3` ball of radius ten, with

```text
|Q(f)-Q(g)| <= L_Q ||f-g||_3,           L_Q = 6758649/20,
```

and that the base datum's forced-exit time is strictly below forty. All of these inputs are exact
outward `Fraction` bounds; decimal approximations are not used here.

## Global smoothness for every sufficiently small nonzero perturbation

The perturbation has exactly two nonzero coefficients,

```text
psi_hat(0,0,1)=psi_hat(0,0,-1)=e_1.
```

It is therefore real, mean zero, divergence free, and smooth. Averaging in `x_3` gives

```text
M u_0^epsilon = v_0,             (I-M)u_0^epsilon = epsilon psi.
```

[Iftimie, Theorem 2.2](https://www.numdam.org/item/10.24033/bsmf.2358.pdf) proves global existence
and uniqueness for sufficiently small three-dimensional perturbations of an arbitrary
square-integrable two-dimensional datum. Crucially for the present datum, the theorem explicitly
describes `v` as the solution of the "2D (with three components)" Navier--Stokes equations. The
nonzero third velocity component of `v_0` is therefore allowed. Iftimie's result is stated in the
larger anisotropic spaces `H^(delta,delta,1/2-delta)`, with `0<delta<1/2`; the trigonometric
polynomial `psi` belongs to every one of these spaces.

[Miller, Theorem 5.6](https://arxiv.org/abs/1909.09125) records the following clean isotropic
restatement of Iftimie's theorem: for some constant `C>0`, a datum `v_0+w_0` generates a unique
global smooth solution whenever

```text
v_0 in L2_df(T^2;R^3),       w_0 in H^(1/2)_df(T^3;R^3),
||w_0||_(Hdot 1/2) exp(||v_0||_L2^2/(C nu^2)) <= C nu.
```

In the present normalization,

```text
||psi||_(Hdot 1/2) = sqrt(2V),             ||v_0||_L2^2 = 2 a_star^2.
```

For example, if `C` is the theorem's constant, then

```text
epsilon_I = [C nu/(2 sqrt(2V))] exp(-2 a_star^2/(C nu^2)) > 0
```

is a sufficient existential radius. The unknown numerical value of `C` prevents a numerical
radius, but does not affect the existence of a positive one. In particular, `C` is non-explicit,
so `epsilon_star` is proved positive but is not numerically certified. The condition depends on
`|epsilon|`, so it treats positive and negative perturbations identically. Smooth initial data,
local classical uniqueness, and parabolic bootstrapping identify Iftimie's global solution with
the unique global smooth solution asserted here.

## Rank and the exact mixed interaction

For nonzero `epsilon`, the initial support is exactly

```text
+/-(1,0,0),  +/-(0,1,0),  +/-(1,1,0),  +/-(0,0,1).
```

The determinant of `(1,0,0)`, `(0,1,0)`, and `(0,0,1)` is one. Hence the support generates
`Z^3`, has rank three, and has no nonzero common normal over either the integers or the reals.

It remains to check that the transverse shear is not dynamically decoupled from the planar
datum. For `p=(1,0,0)`, the exact coefficient above gives

```text
v_hat_0(p) = B(0,1,i),          B = 4 nu (1+2s)/sqrt(s).
```

Let `r=(0,0,1)` and `k=p+r=(1,0,1)`. The projected Fourier equation is

```text
partial_t u_hat(k)
  = -nu |k|^2 u_hat(k)
    + Pi_k sum_(alpha+beta=k) u_hat(alpha) cross [i beta cross u_hat(beta)].
```

Initially `u_hat(k)=0`. The only contributing ordered pairs are `(p,r)` and `(r,p)`. Their sum
before the Leray projection is

```text
B epsilon (1,-i,1).
```

Because `Pi_k=I-k k^T/|k|^2` and `k=(1,0,1)`,

```text
Pi_k [B epsilon (1,-i,1)] = -i B epsilon e_2.
```

There is no viscous contribution at an initially absent mode. Thus the derivative in the theorem
has the stated sign and normalization. Classical time differentiability gives

```text
u_hat(1,0,1;t) = -i B epsilon t e_2 + o(t),
```

which is nonzero for every sufficiently small positive `t`. The full-rank geometry is already
present at time zero; this calculation additionally proves nonlinear coupling between the planar
and transverse modes.

## Uniform stability of the strict local certificate

Set `T=1e-6` and `z^epsilon=u^epsilon-v`. Standard `H3` strong-solution estimates for

```text
partial_t z = nu Delta z + P(z,v) + P(v,z) + P(z,z)
```

give continuous dependence on the initial datum in `C([0,T],H3)`. Concretely, the usual Sobolev
product estimate and Gronwall inequality, bootstrapped while `||z||_3` is small, show that for each
`eta>0` there is an `epsilon_stab(eta)>0` such that

```text
sup_(0 <= t <= T) ||u^epsilon(t)-v(t)||_3 < eta
```

whenever `|epsilon|<epsilon_stab(eta)`. Here
`||z^epsilon(0)||_3=|epsilon| sqrt(2V)`. The estimate is uniform on the closed interval because the
base solution is smooth on a neighborhood of `[0,T]`; it is not a pointwise-in-time continuity
claim.

Choose the exact positive tolerance

```text
eta = (q_star-10)/(2 L_Q)
    = 19724053/6758649000000.
```

The base trajectory and every sufficiently close perturbed trajectory then lie in the `H3` ball
of radius ten. Consequently,

```text
Q(u^epsilon(t))
  > q_star - L_Q eta
  = 10 + 19724053/20000000
  > 10.
```

Also, since `||f||_1<=||f||_3` for zero-mean fields on this torus,

```text
E(u^epsilon(t))
  >= (1/2)(5-6e-6-eta)^2
  > 0.
```

At the initial time, `E`, `E'`, and hence `A=2pi nu E'/E^2` are continuous functions of the
Fourier coefficients. Since the exact base value `A(v_0)>0`, a further positive radius
`epsilon_A` makes `A(u_0^epsilon)>0` for both signs of `epsilon`. Finally, the exact identity

```text
A_dot(t) = 2pi nu Q(t)/E(t)^3
```

shows that `A_dot(t)>0`; therefore `A(t)` increases from its positive initial value. This proves
all four strict inequalities on the full closed interval.

## The truthful forced-exit alternative

The planar and transverse supports are disjoint, so at the initial time

```text
E^epsilon(0) = E^0(0) + V epsilon^2.
```

The initial derivative `E^epsilon'(0)` is a polynomial of degree at most three in `epsilon` and is
therefore continuous. It is positive at zero because `A(v_0)>0`. For sufficiently small
`|epsilon|`, define

```text
T_exit(epsilon)
  = 2pi nu/[A^epsilon(0) E^epsilon(0)]
  = E^epsilon(0)/E^epsilon'(0).
```

Continuity gives `T_exit(epsilon) -> T_exit(0)`. The exact rational enclosure in
`critical-efficiency-barrier.md` proves `T_exit(0)<40`, so there is an `epsilon_exit>0` for which

```text
T_exit(epsilon) < 40.
```

The solution is global and smooth. If its enstrophy remains positive through `T_exit(epsilon)`,
the reciprocal-enstrophy identity

```text
1/E(t) = 1/E(0) - [1/(2pi nu)] integral_0^t A(s) ds
```

contradicts `A_dot>=0` on the whole interval at `t=T_exit(epsilon)`. Hence `A_dot(t)<0` at some
`t<=T_exit(epsilon)`. If enstrophy instead reaches zero earlier, `A` ceases to be defined. These
are exactly the two alternatives stated in the theorem, and both occur before time 40.

Take

```text
epsilon_star = min(epsilon_I, epsilon_stab(eta), epsilon_A, epsilon_exit) > 0.
```

All conclusions then hold simultaneously for every `0<|epsilon|<epsilon_star`. The theorem
constructs a rigorously controlled, genuinely rank-three global family. Its global conclusion
comes from the established near-two-dimensional theory and supplies no generic three-dimensional
continuation estimate.
