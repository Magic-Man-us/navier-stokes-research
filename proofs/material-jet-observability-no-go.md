# Material-jet hierarchy and finite observability

## Scope

This note derives every scalar material derivative of the normalized shape functional in the
log-enstrophy clock. It then separates two questions:

1. corrected material jets do give a finite-frame estimate when the full residual is already
   known to lie in a framed finite-dimensional subspace;
2. raw scalar time derivatives alone do not reveal those corrected evaluations, even when the
   covariant material vectors form a basis of the whole tangent space.

The second statement is proved by an exact smooth countermodel. It is not a Navier--Stokes
trajectory and does not change the need for a PDE-specific spacetime alignment theorem identified
in [log-enstrophy-history-action-no-go.md](log-enstrophy-history-action-no-go.md). Nothing here
proves regularity or blowup, and this note does not solve the Clay Millennium problem.

## Abstract normalized shape geometry

Let `H_E` be a real Hilbert space, written with the enstrophy-style inner product, and let

```text
S_E={v in H_E: ||v||_E=1}.
```

Let `f` be any `C^m` scalar functional on an open subset of this Hilbert sphere and put

```text
mathcal R_0=df.                                                 (1)
```

Let `v(sigma)` be any `C^m` curve in this open subset. The calculation below is abstract; its
application to `f=log Theta` for Navier--Stokes requires the additional domain and dual-extension
hypotheses stated in the final section. Let `nabla` be the Levi--Civita connection of `S_E` and
define the tangent material vectors and covector jets by

```text
V_1=v_sigma,                 V_(j+1)=nabla_sigma V_j,
mathcal R_(k+1)=nabla_sigma mathcal R_k.                    (2)
```

Every `V_j` is tangent. The covariant derivative in the second line differentiates both the base
point of the covector and its parallel-transported test argument.

## The exact material-jet hierarchy

### Theorem 1

For every integer `n` with `1<=n<=m`,

```text
partial_sigma^n f(v(sigma))
 =sum_(k=0)^(n-1) binom(n-1,k) mathcal R_k[V_(n-k)].        (3)
```

In particular,

```text
f'   =mathcal R_0[V_1],
f''  =mathcal R_0[V_2]+mathcal R_1[V_1],
f''' =mathcal R_0[V_3]+2mathcal R_1[V_2]+mathcal R_2[V_1],
f''''=mathcal R_0[V_4]+3mathcal R_1[V_3]
       +3mathcal R_2[V_2]+mathcal R_3[V_1].                 (4)
```

#### Proof

The first line is the chain rule. If (3) holds at order `n`, metric compatibility and the product
rule give

```text
partial_sigma {mathcal R_k[V_(n-k)]}
 =mathcal R_(k+1)[V_(n-k)]+mathcal R_k[V_(n-k+1)].          (5)
```

Collect adjacent terms and use Pascal's identity. This produces (3) at order `n+1`. `square`

The first covector derivatives show explicitly what enters the hierarchy. If
`H_f=nabla df` is the intrinsic Hessian, then

```text
mathcal R_1[xi]=H_f[V_1,xi],

mathcal R_2[xi]
 =(nabla_(V_1)H_f)[V_1,xi]+H_f[V_2,xi].                    (6)
```

Consequently

```text
f''=mathcal R_0[V_2]+H_f[V_1,V_1],

f'''=mathcal R_0[V_3]+3H_f[V_1,V_2]
      +(nabla_(V_1)H_f)[V_1,V_1].                          (7)
```

Thus the second scalar jet does not isolate the residual evaluation on the tangent acceleration;
the Hessian can cancel it. Every additional scalar derivative introduces a new covector jet as
well as one new material vector.

## What a finite frame can prove

### Theorem 2 (corrected finite-frame observability)

Define the corrected measurements

```text
Y_j
 =partial_sigma^j f
  -sum_(k=1)^(j-1) binom(j-1,k) mathcal R_k[V_(j-k)]
 =mathcal R_0[V_j],                  1<=j<=m.                (8)
```

Let `g` be the Riesz representative of `mathcal R_0`. Suppose there is a closed subspace `X` of
the tangent space such that

```text
g in X,
sum_(j=1)^m |(w,V_j)_E|^2 >= kappa ||w||_E^2
    for every w in X,       kappa>0.                        (9)
```

Then (8)--(9) give the exact observability inequality

```text
||mathcal R_0||_(E*)=||g||_E
 <=kappa^(-1/2)[sum_(j=1)^m |Y_j|^2]^(1/2).                (10)
```

This is a genuine finite-jet theorem. Its hypotheses say both that the residual has no component
outside the observed subspace and that the material vectors frame that subspace. On the full
infinite-dimensional tangent space, no finite collection can satisfy (9): any nonzero vector
orthogonal to `span{V_1,...,V_m}` violates it.

There is also a precise sufficient condition using the raw scalar jets. Put

```text
Z_j=partial_sigma^j f,
C_j=sum_(k=1)^(j-1) binom(j-1,k) mathcal R_k[V_(j-k)].      (11)
```

If (9) holds and, for fixed `0<=eta<1` and `B>=0`,

```text
[sum_j |C_j|^2]^(1/2)
 <=eta sqrt(kappa)||mathcal R_0||_(E*)+B,                  (12)
```

then the triangle inequality in (8)--(10) yields

```text
||mathcal R_0||_(E*)
 <=([sum_j |Z_j|^2]^(1/2)+B)/[(1-eta)sqrt(kappa)].        (13)
```

Condition (12) is the missing covector-jet control. Linear independence of the `V_j` does not
imply it.

## A framed countermodel with every scalar jet zero

### Theorem 3 (raw-jet no-go)

There is a fixed smooth curve whose first two material vectors frame its complete tangent space,
but for every `delta>0` there is a smooth positive functional with residual norm `delta` at the
base point and with every raw scalar material jet equal to zero. Hence no bound depending only on
the raw scalar jets and the material-vector frame constant can control the full residual.

#### Proof

The failure of raw-jet observability is already exact in a two-dimensional tangent space. Work on
the unit sphere `S^2` in `R^3`. Fix `b!=0` and define near `sigma=0`

```text
w(sigma)=(1,sigma,b sigma^2),
v(sigma)=w(sigma)/|w(sigma)|.                               (14)
```

At `sigma=0`,

```text
v=e_1,       V_1=e_2,       V_2=2b e_3.                    (15)
```

Indeed, the ordinary second derivative is `v_(sigma sigma)=(-1,0,2b)`. Its radial component is
`-e_1`, so tangent projection leaves `2b e_3`. Therefore `{V_1,V_2}` frames the complete tangent
plane with lower frame bound

```text
kappa=min(1,4b^2)>0.                                       (16)
```

On the patch `z_1>0`, choose any `delta>0` and put

```text
f(z)=delta[z_3-b z_2^2/z_1].                               (17)
```

Since

```text
v_3=b sigma^2/|w|,
b v_2^2/v_1=b sigma^2/|w|,
```

one has

```text
f(v(sigma))=0                                               (18)
```

identically. Every scalar material derivative, not merely a fixed finite list, vanishes. But at
`v=e_1`,

```text
df=delta dz_3,
g=delta e_3,
||df||=delta>0.                                             (19)
```

The residual lies in the framed tangent plane. The order-two cancellation is literal:

```text
H_f[V_1,V_1]=-2b delta,
df[V_2]=2b delta,
f''=0.                                                      (20)
```

The function `Theta_0 exp(f)` is positive. Extending it by `z -> z/||z||` makes it
amplitude-invariant on the corresponding conic patch. Hence positivity and amplitude invariance
do not repair the raw-jet failure. `square`

Equations (15)--(20) prove more than the infinite-dimensional rank objection. Even when finitely
many covariant material vectors frame the entire tangent space, and even when all scalar time
derivatives are known, derivatives of the residual covector can cancel every direct residual
evaluation. Only the corrected data (8), a closure expressing the covector jets through known
quantities, or an estimate such as (12) yields observability.

## Consequence for the Navier--Stokes route

For an actual smooth normalized Navier--Stokes shape on a positive-production interval, put

```text
sigma=log(E/E_0),       v=u/sqrt(2E),       f=log Theta(v).
```

The functional `Theta` contains `D(v)`, an `H2`-scale quantity. It is not continuous, let alone
`C^m`, on the bare `H1`-type enstrophy sphere. Therefore Theorems 1--2 apply to this `f` only on a
specified stronger smooth manifold and only if `df` and every covector jet used in the corrected
measurements extend continuously to the enstrophy dual along the trajectory. Those are substantive
PDE hypotheses, not consequences of formal smoothness of `u(t,x)`.

Under those explicit hypotheses, the first scalar observation is the exact identity

```text
partial_sigma log Theta(v)
 =Q/R^2-1-[phi'(x)/phi(x)]x_sigma.                          (21)
```

Differentiating it generates the left sides of (3), but does not remove the covector-jet terms on
the right. Without the extension hypotheses, even the enstrophy-dual hierarchy is not defined.
With them, a nonzero Gram determinant of `{V_1,...,V_m}` is still not a full-residual observability
theorem.

A viable finite-jet route must prove a PDE-specific statement of one of the following forms:

1. the residual and all required covector jets close in a known finite-dimensional subspace, with
   the corrected measurements in (8) computable from the scalar data;
2. the material vectors frame a known residual subspace and the correction estimate (12) holds
   uniformly in the ultraviolet scaling limit;
3. an infinite family of material directions satisfies a genuine frame inequality, together with
   summable control of every covector-jet correction.

None of the current energy, cubic, Euclidean compactness, or state-only identities supplies the
required dual extensions or the three observability hypotheses. The countermodel does not show
that the specific Navier--Stokes residual realizes the failure; it shows exactly what additional
structure a proof must exploit after the functional domain has been justified.
