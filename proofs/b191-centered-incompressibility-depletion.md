# B191 centered incompressibility depletion and closed small-data continuation

## Statement and scope

Let `u` be a nonzero smooth, real, mean-zero, divergence-free solution of the
unforced three-dimensional Navier--Stokes equations on the periodic cube of side
`2*pi`. Use B190's notation

```text
H=(1/2)||u||_2^2, E=(1/2)||grad u||_2^2, D=||Delta u||_2^2,
S=integral (u dot grad)u dot Delta u,
alpha=E/H, x=D/(2E), p=EH/nu^4.
```

Conditional on the same scalar periodic Agmon lemma explicitly sourced by B190,
this packet proves the nonsharp, scale-free depletion

```text
|S| <= (49/50)(2^(5/4)/pi)E^(3/4)D^(3/4)sqrt(1-alpha/x).      (1)
```

It is strict when `x>alpha`. At `x=alpha`, its two sides are both zero, so a
globally strict display would falsely assert `0<0`.

It consequently proves global smooth continuation for the closed class

```text
E(0)H(0) <= (6250000/5764801)pi^4 nu^4.                      (2)
```

The constant `49/50` is certified but not claimed sharp. This is neither an
all-data continuation theorem nor a Clay result.

## 1. Fixed-direction defect

Put `C_A=sqrt(2)/pi` and `F=(u dot grad)u`. Choose `x0` with
`|u(x0)|=||u||_infinity`, let `e=u(x0)/|u(x0)|`, and decompose

```text
u=e f+w,  f=e dot u,  e dot w=0.
```

Both `f` and `w` are mean-zero. The scalar Agmon premise applies to each. Define

```text
r=||grad w||_2^2/||grad u||_2^2,
s=||Delta w||_2^2/||Delta u||_2^2,
a=||u||_infinity/[C_A||grad u||_2^(1/2)||Delta u||_2^(1/2)].
```

Orthogonality of the constant-vector splitting and scalar Agmon give

```text
a <= g:=(1-r)^(1/4)(1-s)^(1/4).                              (3)
```

Since `div u=0`, `partial_e f=-div w`. Fourier Cauchy--Schwarz yields
`||div w||_2<=||grad w||_2` with constant one. Expanding the four `ef/w`
interactions in `F` and applying Agmon to `w` gives

```text
Q:=||F||_2/[C_A||grad u||_2^(3/2)||Delta u||_2^(1/2)]
 <= min{a, 2a sqrt(r)+(rs)^(1/4)[sqrt(1-r)+sqrt(r)]}
 <= m(r,s),                                                    (4)

m(r,s)=min{g, 2g sqrt(r)+(rs)^(1/4)[sqrt(1-r)+sqrt(r)]}.
```

This is the incompressibility defect. It precedes both Leray contraction and
the centered Cauchy--Schwarz step.

## 2. Exact nonsharp constant

Let `kappa=49/50`, `d=1-kappa^4=485199/6250000`. If `m(r,s)>=kappa`, then
`g>=kappa`, so `r,s<=d`. The second branch of `m` is then at most

```text
(2+sqrt(2))sqrt(d) < sqrt(12d) < 49/50,                      (5)
```

because

```text
12d=5822388/6250000 < 6002500/6250000=(49/50)^2.             (6)
```

This contradiction proves `m(r,s)<49/50`. With
`N=P(u cross curl u)=-P F`, centered energy cancellation gives
`S=((-Delta-alpha)u,N)` and

```text
||(-Delta-alpha)u||_2^2=D(1-alpha/x).
```

Leray contraction and Cauchy--Schwarz now give (1). When `x>alpha`, the
centered vector is nonzero and the strict `m<49/50` factor makes (1) strict.
When `x=alpha`, the centered vector vanishes, so `S=0`; the one-shell shear
`u=(sin(x3),0,0)` realizes exactly this harmless equality case.

## 3. Generalized B190 envelope

Set `X=81rho^2/(16pi^4)`, `delta=alpha/X=16pi^4/(81p)`, and `q=x/X`.
Equation (1) gives

```text
theta <= 4kappa q^(1/4)sqrt(q-delta)-3q.                     (7)
```

There is nevertheless a strict optimized conclusion. If `q>delta`, (1) is
strict, hence so is (7). If `q=delta`, the centered vector and `S` vanish, so

```text
theta=Phi_kappa(delta)=-3delta<M_kappa(p).                   (7a)
```

The last inequality holds because the derivative of `Phi_kappa` tends to
`+infinity` at `q=delta` and its unique maximizer is interior. Thus every
nonzero state obeys `theta<M_kappa(p)`.

At `y=1-delta/q` the unique stationary point is

```text
delta=kappa^4(y+2)^4(1-y)/(81y^2),
q_*=kappa^4(y+2)^4/(81y^2),
M_kappa=kappa^4(y+2)^3(3y-2)/(27y^2),
p=16pi^4y^2/[kappa^4(y+2)^4(1-y)].                           (8)
```

At `y=2/3`,

```text
p0=27pi^4/(64kappa^4)=10546875pi^4/23059204,
M_kappa=0.                                                    (9)
```

Thus `p<=p0` implies `E'<=0`. The kinetic clock satisfies

```text
dp/dtau=p(gamma p theta-2),
gamma p M_kappa=2(3y-2)/[(y+2)(1-y)].                        (10)
```

The coupling changes sign at `y0=2(sqrt(2)-1)`, where

```text
p1=pi^4/kappa^4=6250000pi^4/5764801.                         (11)
```

Hence `p<=p1` is forward invariant. For `p(0)<p1`, B190's finite-clock
argument reaches (9) and then uses `E'<=0` and the standard strong-solution
continuation criterion.

The equality endpoint is covered here. The strict optimized conclusion after
(7a), not a false globally strict version of (1), gives `dp/dtau<0` at
`p=p1`. Local smooth existence therefore moves a datum with `p(0)=p1`
immediately into `p<p1`, where the strict argument applies. The zero datum is
identically zero.

## 4. High-product boundary

As `p` tends to infinity, `y` tends to one and

```text
M_kappa(p) -> kappa^4=5764801/6250000.
```

Thus `gamma p M_kappa-2` is asymptotic to `gamma kappa^4 p-2`, which is
positive at sufficiently high product. This scalar comparison has no decreasing
all-data barrier. It constructs no saturating NSE field, no blowup solution,
and does not solve the three-dimensional Navier--Stokes Clay problem.

## Truth boundary

B191 certifies the explicit nonsharp depletion (1), its generalized product
envelope, and the closed continuation class (2), conditional on B190's stated
scalar Agmon premise. It does not certify the sharp depletion constant, package
the primary-source bytes, construct saturating fields, prove all-data
continuation, settle regularity or blowup, or solve the Clay problem.
