# A state-only obstruction to the trajectory--stationarity bridge

## Scope

This note proves three exact limitations of the current variational route.

1. The full residual of a periodic cap maximizer factors into a scalar multiplier mismatch and an
   independent `H3`-type spectral factor. The bounded cap-defect statement by itself supplies no
   estimate for either factor.
2. Along a Navier--Stokes trajectory, the material observables test only one component of the full
   residual, except for an additional amplitude-coordinate term away from the ray optimum.
3. There is an exact family of smooth periodic initial states whose efficiency outruns every
   Osgood control, whose cubic saturation tends to zero, whose normalized scale tends to infinity,
   and whose full residual stays bounded below.

The third result is a family of different initial data, not one trajectory and not a hypothetical
blowup history. It rules out a state-only implication from large critical efficiency to small full
residual. It does not rule out a genuinely spacetime alignment or exit theorem, or prove blowup or
regularity. It does not solve the Clay Millennium problem.

## Exact cap-KKT residual factorization

On the fixed torus, normalize a positive-stretching shape by

```text
e(v)=1/2,       ||v||_E=1,       s=S(v)>0,       d=D(v).     (1)
```

Its full enstrophy-dual residual is

```text
R_v[h]=D log Theta(v)[h]
 =4DS(v)[h]/s-6De(v)[h]-3DD(v)[h]/d.                        (2)
```

Suppose `v` maximizes the stretching envelope at cap `d`. The KKT identity from
[stretching-envelope-variational-dichotomy.md](stretching-envelope-variational-dichotomy.md) is

```text
DS(v)=alpha De(v)+mu DD(v),       alpha=3s-2mu d.            (3)
```

Substitution in (2) gives the exact covector factorization

```text
(s/4)R_v
 =(mu-3s/(4d))(DD-2d De).                                  (4)
```

Put `kappa=mu-3s/(4d)`. Since

```text
(DD-2d De)[h]=2(h,Lambda v-dv)_E,
```

the full dual norm has the exact case split

```text
r(v)=0                                      if kappa=0,
r(v)=(8/s)|kappa| ||Lambda v-dv||_E         if kappa!=0
                                             and Lambda v-dv is in E,
r(v)=infinity                               otherwise.       (5)
```

The zero-mismatch branch is zero on the dense `H2` test space and therefore extends as the zero
functional even if `DD-2d De` alone is unbounded. If the envelope `M` is differentiable at `d`,
every supporting KKT slope equals `mu=M'(d)`. With

```text
Phi(d)=M(d)^4/d^3,
```

logarithmic differentiation turns (5) into the same case split, abbreviated when the spectral
factor is finite as

```text
r(v)=2|Phi'(d)/Phi(d)| ||Lambda v-dv||_E.                   (6)
```

If `Phi'(d)=0`, equation (6) means `r(v)=0` without requiring the spectral factor to be finite. If
`Phi'(d)!=0` and that factor is not finite, then `r(v)=infinity`.

Thus value asymptotics for `Phi` do not control the residual without both a derivative estimate
and a spectral/coercive estimate. The bounded-defect theorem currently proves

```text
M(d)<=a d^(3/4)+b,       M(d)/d^(3/4)->a,                   (7)
```

not multiplier pinning. Even the stronger abstract two-sided defect would be insufficient. For
`0<epsilon<a`, the increasing scalar envelope

```text
M_epsilon(d)=a d^(3/4)+epsilon sin(d^(3/4))                 (8)
```

has uniformly bounded defect, but with

```text
sigma=M_epsilon(d)/d^(3/4),
mu_bar=d^(1/4)M_epsilon'(d),
```

one obtains

```text
mu_bar-3sigma/4
 =(3epsilon/4)[cos(d^(3/4))-d^(-3/4)sin(d^(3/4))],          (9)
```

which stays away from zero on subsequences. This is an abstract scalar countermodel, not a claim
that (8) is the actual stretching envelope.

## What the material observables actually test

Let a smooth Navier--Stokes state with positive production be written

```text
c=||u||_E=sqrt(2E),       v=u/c,
x=c/c_theta=3cs/(4nu d).                                  (10)
```

The exact ray factorization is

```text
theta(u)=Theta(v)g(x),       g(x)=(4x-3)/x^4.               (11)
```

For the normalized material velocity `v_t`, differentiation gives

```text
R_v[v_t]+[g'(x)/g(x)]x_t
 =(R/E)[Q/R^2-1].                                           (12)
```

Only at the ray optimum `x=1`, where `g'(1)=0`, does this reduce to

```text
R_v[v_t]=(Q-R^2)/(ER).                                      (13)
```

Equations (12)--(13) are one covector evaluation. The exact orthogonal decomposition in
[fixed-ray-tangential-obstruction.md](fixed-ray-tangential-obstruction.md) shows that it supplies
a lower bound for `r(v)`, never an upper bound without a new alignment estimate.

The common time selections do not add the missing directions. At a positive local maximum of
`A`, one has `Q=0`. At a local maximum of `theta`, one has `Q=R^2`. A super-Osgood limsup sequence
has no derivative-sign condition at all. None of these scalar statements controls the orthogonal
residual component.

## A smooth periodic super-Osgood state family with nonzero residual

### Step 1: a compact nonstationary positive shape

Positivity of `C_R3` supplies a compactly supported smooth solenoidal velocity `W_0` on `R3` with
`S(W_0)>0`, after a sign reversal if necessary. Take two translates `W_1,W_2` with disjoint
supports and put

```text
W=W_1+2W_2,       h=W_1.                                    (14)
```

Writing the invariants of `W_0` as `e_0,D_0,S_0`, disjointness gives exactly

```text
e(W)=5e_0,       D(W)=5D_0,       S(W)=9S_0,

De(W)[h]=2e_0,       DD(W)[h]=2D_0,       DS(W)[h]=3S_0.    (15)
```

Therefore

```text
D log Theta(W)[h]
 =12/9-6/5-6/5=-16/15 !=0.                                 (16)
```

Use amplitude and critical dilation to normalize `e(W)=1/2`, retaining the name `W`. Let its
normalized invariants be `s_0>0,d_0>0`. Apply the same transformations to `h`; (16) remains
nonzero. Hence for

```text
delta=|D log Theta(W)[h]|/||h||_E>0                         (17)
```

the full residual of `W` is at least `delta`.

### Step 2: critical concentration inside one torus chart

Fix an interior point `x_0` of a periodic cube. For all sufficiently large `lambda`, define in a
single chart

```text
v_lambda(x)=lambda^(1/2)W(lambda(x-x_0)),                    (18)
```

and subtract its spatial mean. The subtraction changes none of `e,S,D` or their variations. The
support is strictly inside the chart, so ordinary Euclidean change of variables is exact and no
seam or periodic image occurs:

```text
e(v_lambda)=1/2,
S(v_lambda)=s_0 lambda^(3/2),
D(v_lambda)=d_0 lambda^2.                                   (19)
```

The critically scaled test `h_lambda` has the same enstrophy norm as `h`, and

```text
D log Theta(v_lambda)[h_lambda]=D log Theta(W)[h].           (20)
```

Consequently

```text
r(v_lambda)>=delta       for every sufficiently large lambda. (21)
```

### Step 3: large efficiency and vanishing saturation

Choose any exponent

```text
1/2<beta<3/2
```

and set

```text
c_lambda=lambda^beta,       u_lambda=c_lambda v_lambda.     (22)
```

Every `u_lambda` is a smooth real mean-zero divergence-free periodic datum and therefore launches
a smooth local Navier--Stokes solution. Its instantaneous quantities satisfy exactly

```text
E_lambda=(1/2)lambda^(2beta),

A_lambda
 =4Lnu[s_0 lambda^(3/2-beta)-nu d_0 lambda^(2-2beta)],      (23)

theta_lambda
 =nu^3 E_lambda'/[gamma E_lambda^3]
 asymptotic C_theta lambda^(3/2-3beta) ->0,

x_lambda
 =[3s_0/(4nu d_0)]lambda^(beta-1/2) ->infinity.             (24)
```

The first term of `A_lambda` dominates the second because `beta>1/2`, and it diverges because
`beta<3/2`. In terms of enstrophy,

```text
A_lambda asymptotic C_A E_lambda^p,
p=(3/2-beta)/(2beta)>0.                                     (25)
```

Let `g` be any positive continuous nondecreasing Osgood control. If
`A_lambda/g(E_lambda)` were eventually bounded, the continuous parameterization in (22)--(25)
would give `g(r)>=c r^p` for every sufficiently large `r`. Then

```text
integral^infinity dr/[r g(r)] <= C integral^infinity r^(-1-p)dr < infinity,
```

contradicting the Osgood condition. Therefore

```text
limsup_(lambda->infinity) A_lambda/g(E_lambda)=infinity.     (26)
```

Equations (19), (21), (24), and (26) exhibit exact smooth PDE-admissible states with

```text
D(v_lambda)->infinity,       theta_lambda->0,
r(v_lambda)>=delta>0,        super-Osgood A_lambda.          (27)
```

They obey the sharp periodic inequality and its bounded defect because every smooth periodic
field does. Hence that inequality, even together with large `A`, vanishing `theta`, and large `d`,
does not imply small full residual. Equation (12) separately shows why adding one material scalar
still leaves an orthogonal component. Any viable replacement must use trajectory history: for
example, an alignment-or-exit estimate over a barrier-contact interval, or an expanding-domain
modulation theorem controlling the full residual rather than one material projection.
