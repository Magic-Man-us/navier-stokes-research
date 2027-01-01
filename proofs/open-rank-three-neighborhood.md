# An explicit open rank-three persistence neighborhood

## Theorem

Work on the periodic cube of side length `2pi` with viscosity `nu=1/100`.
Let `u_*` be the exact genuinely rank-three datum in
[certified-genuinely-3d-persistence.md](certified-genuinely-3d-persistence.md),
and set

```text
delta = 1/1000000.
```

Every real mean-zero divergence-free `v` in homogeneous `H5` satisfying

```text
||v-u_*||_5 <= delta
```

has positive distance from every rotated 2D3C Fourier-support subspace. Its
unique strong continuum Navier--Stokes solution exists on `0 <= t <= 1e-6`
and satisfies

```text
E(t) > 0,    Q(t) > 10,    A(t) > 0,    A_dot(t) > 0.
```

Here

```text
E=(1/2)||curl u||_L2^2,
Q=E E''-2(E')^2,
A=2pi nu E'/E^2,
A_dot=2pi nu Q/E^3.
```

This is an explicit local theorem for an `H5` neighborhood. It does not prove
global regularity, does not prove blowup, and does not solve the Clay problem.

## Fourier normalization

Write `V=(2pi)^3` and use the orthonormal coefficients
`u_k=sqrt(V) u_hat(k)`, where the repository uses
`u_hat=fftn(u)/N^3`. For real, mean-zero, divergence-free fields,

```text
||u||_n^2 = sum_(k != 0) |k|^(2n) |u_k|^2.
```

Hence `||u||_j<=||u||_n` for `0<=j<=n`. The Leray projector is an
orthogonal multiplier in these norms. Put `A_S=-Delta` for the Stokes operator
and `F(u)=-nu A_S u-B(u,u)`, where the sign of `B` is chosen so that the
repository's equivalent vorticity form is

```text
F(u)_k = -nu |k|^2 u_k
         + V^(-1/2) Pi_k sum_(p+q=k) u_p cross (i q cross u_q).
```

All norm estimates below use this normalization.

## Exact distance from the planar union

A rotated 2D3C Fourier-support subspace consists of fields supported on
`{k in Z^3:k dot n=0}` for some nonzero real vector `n`; all three velocity
components are allowed. For a fixed plane, orthogonal Fourier projection keeps
exactly the coefficients whose modes lie in that plane.

The five representative modes and their signed-pair kinetic-energy shares in
the unit shape are

```text
a=(1,0,0): P,       b=(0,1,0): P,       c=(1,1,0): sP,
d=(0,0,1): 1/25,    e=(1,0,1): 1/100,
s=(sqrt(17)-1)/8,   P=(19/20)/(2+s).
```

Here `3/8<s<1/2`, so `19/50<P<19/40`. Direct determinants show that the only
rank-two triples are `{a,b,c}` and `{a,d,e}`. A plane containing no such triple
contains at most two representatives. Since `sP<P` and `P>19/50>1/25`, its
captured share is less than `2P<19/20`. The second rank-two triple captures

```text
P+1/25+1/100 = P+1/20 < 21/40 < 19/20.
```

The plane `k_z=0` captures the first triple and exactly
`P(2+s)=19/20`. It is therefore a closest planar subspace. Since the datum
amplitude is `lambda=39/10` and kinetic energy is half the squared `L2` norm,

```text
dist_L2(u_*, union of planar subspaces)^2
  = 2 lambda^2 (1/20)
  = 1521/1000,

dist_L2(u_*, union of planar subspaces)
  = 39/(10 sqrt(10)).
```

Thus the proposed value is exact. If `h=v-u_*`, homogeneous norm nesting and
the triangle inequality give, for every rotated 2D3C field `w`,

```text
||v-w||_0 >= 39/(10 sqrt(10)) - ||h||_0
           > 1-delta
           = 999999/1000000.
```

The whole closed radius-`delta` ball is separated from the planar union.

## Initial norm and residual margins

The outward-rational certificate gives the deliberately coarsened bounds

```text
||u_*||_1^2 > 35,       ||u_*||_3^2 < 66,
||u_*||_4^2 < 106,      ||u_*||_5^2 < 187,
||F(u_*)||_3^2 < 18373252/1000000.
```

For `||h||_5<=delta`, the exact squared margins are

```text
35-(5+delta)^2   =  9999989999999/1000000000000,
(9-delta)^2-66   = 14999982000001/1000000000000,
(11-delta)^2-106 = 14999978000001/1000000000000,
(14-delta)^2-187 =  8999972000001/1000000000000.
```

They are positive, so

```text
||v||_1>5,    ||v||_3<9,    ||v||_4<11,    ||v||_5<14.       (1)
```

The published orthonormal-Fourier product estimate used by the existing MPP
certificate is [Morosi--Pizzocchero, Eq. (3.23) and Appendix
C](https://arxiv.org/abs/1007.4412):

```text
||B(x,y)||_3 <= K3 ||x||_3 ||y||_4,    K3=323/1000.
```

Because `B(v,v)-B(u_*,u_*)=B(h,v)+B(u_*,h)` and
`||A_S h||_3=||h||_5`, (1) gives

```text
||F(v)-F(u_*)||_3
 <= [nu+K3(11+9)] ||h||_5
 = L_F ||h||_5,

L_F = 647/100.                                             (2)
```

Consequently

```text
||F(v)||_3 < 43/10,
43/10-L_F delta = 429999353/100000000,

(43/10-L_F delta)^2-18373252/1000000
  = 1166923580418609/10000000000000000 > 0.                (3)
```

This proves the residual inequality directly; no qualitative continuity
argument is used.

## Lipschitz constants for `E'` and `Q`

Let `C=335/1000`. The certificate's lattice sum proves

```text
||f||_infinity <= C ||f||_2,
||grad f||_infinity <= C ||f||_3.
```

On the ball `||u||_3,||v||_3<=M=10`, the vorticity identity

```text
E'(u) = integral omega_i omega_j partial_j u_i
        - nu ||grad omega||_L2^2
```

has three stretching factors and two viscous quadratic factors. Expanding one
factor at a time gives

```text
|E'(u)-E'(v)| <= (3 C M^2+2 nu M) ||u-v||_3,
L_Ep = 3 C M^2+2 nu M = 1007/10.                            (4)
```

The bound on `Q` requires the full second derivative rather than only the
bilinear estimate. Write `H(u)=curl F(u)`. The vorticity equation gives

```text
||H(u)||_L2 <= H_M,
||H(u)-H(v)||_L2 <= L_H ||u-v||_3,
H_M=nu M+2 C M^2,       L_H=nu+4 C M.
```

With repeated indices summed,

```text
E''(u) = integral [
            (H_i omega_j+omega_i H_j) partial_j u_i
            + omega_i omega_j partial_j F_i
          ]
          + 2 nu integral Delta omega dot H.
```

Expanding differences term by term yields

```text
B_E=M^2/2,                         L_E=M,
B_Ep=C M^3+nu M^2,                 L_Ep=3 C M^2+2 nu M,
B_Epp=H_M(3 C M^2+2 nu M),
L_Epp=3 C L_H M^2+6 C M H_M+2 nu H_M+2 nu M L_H.
```

Since `Q=E E''-2(E')^2`,

```text
|Q(u)-Q(v)|
 <= [L_E B_Epp+B_E L_Epp+4 B_Ep L_Ep] ||u-v||_3.           (5)
```

Every constant in (5) is rational:

```text
H_M=671/10,       L_H=1341/100,
B_E=50,           L_E=10,
B_Ep=336,         L_Ep = 1007/10,
B_Epp=675697/100, L_Epp=2700439/1000,
L_Q = 6758649/20.                                          (6)
```

The exact sparse datum bounds satisfy

```text
E'(u_*) > 446057/1000000,
Q(u_*)  > 14611747/1000000.
```

Equations (4)--(6) therefore imply throughout the radius-`delta` ball

```text
E'(v) > 4459563/10000000 > 0,
Q(v)  > 285476291/20000000 > 14.                           (7)
```

Together with `||v||_1>5`, this proves `E(v)>0`, `A(v)>0`, and
`A_dot(v)>0` at the initial time.

## Uniform MPP control on the neighborhood

For each such `v`, take the constant approximate solution `u_a(t)=v`. It lies
in `C(H5) intersect C1(H3)`, its datum estimator is zero, and (1)--(3) give the
uniform estimators

```text
D3<9,    D4<11,    epsilon3<43/10.
```

The Morosi--Pizzocchero constants, including the
[`G3` estimate](https://arxiv.org/abs/1009.2051), are

```text
K3=323/1000,    G3=219/500,
-nu+G3*9+K3*11 = 1497/200 < 8.
```

For `Rbar(t)=6t` on `0<=t<1/900000`, one has `Rbar<1/150000` and

```text
6-[43/10+(1497/200)(1/150000)+(219/500)(1/150000)^2]
  = 6374812874927/3750000000000 > 0.                       (8)
```

Thus `Rbar` is a strict control supersolution for every datum in the ball.
[Morosi--Pizzocchero, Proposition 4.5 and Eqs.
(4.24)--(4.27)](https://arxiv.org/abs/1104.3832), as specialized in
[certified-local-persistence.md](certified-local-persistence.md), continues the
strong solution through the target interval and gives

```text
||u(t)-v||_3 <= 6t <= 3/500000,    0 <= t <= 1e-6.          (9)
```

In particular, `||u(t)||_3<9+6e-6<10`, so the Lipschitz bounds above remain
valid.

Finally, (5), (7), and (9) give the uniform exact lower bound

```text
Q(u(t))
 > 14611747/1000000-(6758649/20)(delta+3/500000)
 = 244924397/20000000
 = 10+44924397/20000000
 > 10.                                                       (10)
```

Also `||u(t)||_1>5-6e-6`, so `E(t)>0`. Since `E'(v)>0`, initially
`A(v)>0`; and (10) gives

```text
A_dot(t)=2pi nu Q(t)/E(t)^3>0.
```

Therefore `A` remains strictly positive and increasing on the full interval,
which proves all four conclusions.

## Scope and replay

The proof uses the continuum Fourier convolution, the same exact datum and
outward-rational certificate bounds as the fixed-datum theorem, and the
published a posteriori Sobolev estimates. It does not use a Galerkin or
pseudospectral trajectory, a qualitative continuity assertion, 2D3C
invariance, or global smoothness.

The exact arithmetic, determinant classification, distance, and every displayed
margin are replayed by
[test_open_rank_three_neighborhood.py](../tests/test_open_rank_three_neighborhood.py).
