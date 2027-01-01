# B203: Euler-invariant residual gap

## Theorem

Let `u` be a mean-zero smooth periodic divergence-free field on the
three-torus. Use the physical `L2` pairing, put `L=-Delta`,
`omega=curl(u)`, and `N=P(u cross omega)`, and define

```text
H  = (u,u)/2,             E  = (u,Lu)/2,
D  = (Lu,Lu),             Q3 = (Lu,L^2u),
S  = (Lu,N),              T  = (L^2u,N),
x  = D/(2E),              V  = Q3/D-x,
n  = N-(S/(2E))u,         m  = (L-x)u,
A_c = (n,Ln)/(DE),        C  = 2(T-xS)/D.
```

Assume `H,E,V,A_c>0` and `C>0`. Set

```text
b   = C/(2V),
r   = n-bm,
rho = C^2/(4EA_cV).
```

Then

$$
\|r\|_{\dot H^1}^2=DE A_c(1-\rho).
$$

Let

```text
lambda = E/H,                    A = D-2E^2/H,
y      = (L-lambda)u,            K = (u,omega),
M      = (Lu,omega),             Gamma = M-lambda K,
z      = omega-(K/(2H))u.
```

For `f1=y`, `f2=z`, define the positive-semidefinite matrix

$$
G_{ij}=(f_i,L^{-1}f_j)
$$

and the vector

$$
v=(S-bA,-b\Gamma)^T.
$$

Then `v` belongs to `Range(G)` and

$$
DE A_c(1-\rho)=\|r\|_{\dot H^1}^2\ge v^T G^+v,
$$

where `G+` is the Moore--Penrose pseudoinverse. Consequently

$$
\rho\le 1-\frac{v^TG^+v}{DE A_c}.
$$

This is a state-dependent bound. It supplies no uniform constant below one.

## Residual square

The centered definitions give

```text
(n,Ln) = DE A_c,
(n,Lm) = T-xS = DC/2,
(m,Lm) = DV.
```

The middle equality uses `D=2xE`, which cancels the contribution from the
component `(S/(2E))u`. Expanding `r=n-bm` and substituting `b=C/(2V)` yields

$$
\begin{aligned}
\|r\|_{\dot H^1}^2
 &=DE A_c-2b(DC/2)+b^2DV \\
 &=DE A_c-\frac{DC^2}{4V} \\
 &=DE A_c(1-\rho).
\end{aligned}
$$

In particular this also reproves `0<=rho<=1`.

## Two Euler-invariant constraints

The nonlinear term has the two exact orthogonalities

```text
(N,u)=0,        (N,omega)=0.
```

The first is Euler energy orthogonality. The second follows pointwise from
`(u cross omega) dot omega=0`; the Leray projection can be removed because
`omega` is divergence-free.

Direct calculation gives

```text
(u,y)=0,        (u,z)=0,        (n,z)=0,
(n,y)=S,        (m,y)=A,        (m,z)=Gamma.
```

For example,

$$
(m,z)=M-\frac{KE}{H}-xK+xK=M-\lambda K=\Gamma.
$$

Subtracting `b` times the last two `m` identities from the corresponding `n`
identities proves

$$
(r,y)=S-bA,\qquad (r,z)=-b\Gamma.
$$

## Gram and singular-Gram proof

Because the field is mean-zero, `L^-1` is well defined. Put

```text
h   = L^(1/2)r,
q_i = L^(-1/2)f_i.
```

Then `G` is the ordinary Gram matrix of `q1,q2`, and the two constraints are
`(h,q_i)=v_i`. If `c` lies in `Kernel(G)`, then
`||sum c_i q_i||_2^2=c^T Gc=0`, hence `sum c_i f_i=0` in `H^-1` and
`c dot v=(r,sum c_i f_i)=0`. Thus `v` is orthogonal to `Kernel(G)`, which for
a symmetric matrix is exactly `Range(G)`.

The minimum squared Hilbert norm among vectors with Gram data `v` is
`v^T G+ v`. Orthogonally projecting `h` onto the span of `q1,q2` proves the
claimed inequality. This argument includes singular `G`; it neither divides
by the determinant nor silently assumes independence.

If `G` is positive definite, write its entries as `g11,g12,g22`. Then

$$
v^TG^{-1}v=
\frac{g_{22}v_1^2-2g_{12}v_1v_2+g_{11}v_2^2}
     {g_{11}g_{22}-g_{12}^2}.
$$

Applying one constraint at a time also gives

$$
\rho\le 1-\frac{(S-bA)^2}{g_{11}DE A_c},
\qquad
\rho\le 1-\frac{b^2\Gamma^2}{g_{22}DE A_c}.
$$

The assumptions `V>0` make both diagonal denominators positive. Indeed,
`y=0` would make `u` a single Stokes-shell field. Likewise `z=0` makes `u` a
curl eigenfield and hence a single-shell field. Either case gives `V=0`.

## Strict consequences

Spectral Cauchy--Schwarz gives

$$
A=D-\frac{2E^2}{H}\ge0.
$$

Equality means that all active modes lie on one Stokes shell, so `V=0`.
Therefore `V>0` implies `A>0`. Since `b>0`, either of the following conditions
forces a nonzero constraint vector and hence `rho<1`:

```text
S <= 0,
Gamma != 0.
```

In particular, equality `rho=1` requires both

```text
S=bA>0,       Gamma=0.
```

## Homochiral corollary

Suppose every nonzero helical Fourier coefficient has one fixed curl sign
`sigma`. Let `r_k=|k|`, let `a_k=|u_k|^2`, set `W=sum a_k`, and let `mu_j` be
the `a_k/W` mean of `r_k^j`. Then

$$
K=\sigma W\mu_1,\qquad
M=\sigma W\mu_3,\qquad
\lambda=\mu_2,
$$

so

$$
\Gamma=\sigma W(\mu_3-\mu_1\mu_2)
       =\sigma W\operatorname{Cov}(r,r^2).
$$

For support on more than one shell, the covariance of the two strictly
increasing functions `r` and `r^2` is strictly positive. On one shell `V=0`.
Thus under the B203 hypotheses every strictly homochiral state has
`Gamma!=0`, and therefore `rho<1`. A nondegenerate equality state must contain
both curl chiralities. The gap remains state-dependent and can degenerate near
a one-shell boundary.

## Exact rational witnesses

The certificate contains a three-coordinate helical Hilbert-space witness
with

```text
L eigenvalues       (1,4,9)
curl eigenvalues    (1,-2,3)
u                   (1,1,1)
N                   (-5,2,3)
```

It obeys `curl^2=L`, `(u,N)=0`, and `(omega,N)=0`. Exact reconstruction gives

```text
H=3/2, E=7, D=98, Q3=794, S=30, T=270,
V=54/49, C=60/49, A_c=202/2401, rho=175/303,
b=5/9, A=98/3, Gamma=32/3,
||r||_1^2=512/21=v^T G^(-1)v.
```

This saturates the two-constraint Gram lower bound and checks every factor and
sign. It is an algebraic finite-dimensional witness, not a claim that the
chosen `N` is generated by an NSE Fourier convolution.

A separate rational rank-one example uses
`G=((2,2),(2,2))`, `v=(3,3)`, and a trial vector of squared norm `5`.
Here `v` is in the range, `v^T G+ v=9/2<=5`, and a vector with unequal
coordinates would fail the range condition. This checks the singular dispatch
without pretending the determinant formula applies.

## Truth boundary

B203 proves an exact state-dependent residual bound and exact exclusions for
specific equality classes. It proves no uniform `rho<=kappa<1`, no upper bound
on centered action, no trajectory-history estimate, no continuation theorem,
no global regularity result, no Clay result, and no literature-novelty claim.
