# B175 exact stationary-shape root

## Statement

Let

```text
f(v)=log Theta(v)=4 log S(v)-3 log e(v)-3 log D(v)
```

on the real, mean-zero, divergence-free space `X=dot H2` on the side-`2*pi`
torus. Let `B:X->R4` be the four fixed unit-mode `X`-coordinate evaluations

```text
mode/component       rho12 index   rho32 index
((0,0,1),0)                   0             0
((0,1,0),2)                  90           250
((1,0,0),1)                1745         12817
((1,0,0),0)                1744         12816
```

and put `K=ker B`. The certificate proves that there is a unique correction
`h in K`, `||h||X<3/250000000000`, in the certified ball such that

```text
Df(v32+h)|K=0.
```

For `w=v32+h`, it then proves `Df(w)=0 in X*`. At this root,

```text
-D2f(w)[k,k] > (20830183/250000000)||k||X^2,   k in K.
```

## Low, cross, and tail blocks

At the exact `v12` center, B172, B173, and B174 give

```text
cL=19/125,       beta<=3/20,       cT>=11/25.
```

For `h=l+t`, where `l` is the fixed-slice rho12 block and `t` is the pure
tail,

```text
-D2f(v12)[h,h]
 >= cL||l||X^2-2 beta||l||X||t||X+cT||t||X^2.
```

The comparison matrix has

```text
det [[19/125,-3/20],[-3/20,11/25]] = 2219/50000 > 0,
mu12 = 37/125-sqrt(10809)/500.
```

Since `10809<104^2`, `mu12>11/125`. B170 bounds the full Hessian transfer by
`93/20000`, so subtracting that perturbation once gives

```text
-D2f(v32)|K > c0 I,
c0=11/125-93/20000=1667/20000>1/12.
```

Lax--Milgram therefore gives

```text
H0=-DF(0)=-D2f(v32)|K > c0 I,
DF(0)^(-1)=-H0^(-1),
||H0^(-1)||_(K*->K) < 20000/1667.
```

The residual norm in B171 is exactly the `K*` norm dual to this same
`X`-Hilbert slice. It is not a full-ambient residual substituted for a
restricted one.

## Hessian Lipschitz bound on the root ball

B170 certifies

```text
epsilon=||v32-v12||X < 381/200000000000.
```

The root radius is

```text
r0=3/250000000000,
R=epsilon_target+r0=1917/1000000000000.
```

The B175 ledger re-evaluates the B170 denominator and third-derivative
formulas on the complete `v12` ball of radius `R`; it does not extrapolate the
B170 endpoint. With `Ccub=143/500`, it uses

```text
S- = S-Ccub(3 D R+3 sqrt(D) R^2+R^3),
s1=3 Ccub x+^2,   s2=6 Ccub x+,   s3=6 Ccub,

K3(R)
 =4(s3/S-+3 s2 s1/S-^2+2 s1^3/S-^3)
 +3(3 e+/e-^2+2 e+^3/e-^3)
 +3(12 x+/D-^2+16 x+^3/D-^3).
```

Exact rational interval arithmetic proves

```text
e- > 597/500,
D- > 833/250,
S- > 8567/200000,
K3(R) < 2439000.
```

The polarized cubic estimate makes this a full operator statement:

```text
|D3f(u)[a,b,c]| <= K3(R)||a||X||b||X||c||X.
```

Integration on line segments in the ball yields

```text
||D2f(u)-D2f(v)||_(X->X*) <= K3(R)||u-v||X.
```

## Restricted Newton theorem

B171 proves

```text
delta=||Df(v32)|K||K* < 1/10^12.
```

With the conservative targets `delta0=1/10^12`, `K0=2439000`, and
`c0=1667/20000`, set

```text
Y=delta0/c0=1/83350000000,
Z2=K0/c0=48780000000/1667.
```

For the exact Newton map with derivative frozen at the center, the signed map
is

```text
T(h)=h-DF(0)^(-1)F(h)=h+H0^(-1)F(h).
```

Taylor's integral remainder gives the factor `1/2`:

```text
p(r)=Y+(1/2)Z2 r^2-r.
```

Equivalently,

```text
q(r)=(K0/2)r^2-c0 r+delta0.
```

The exact discriminants are

```text
c0^2-2 K0 delta0 = 13884689/2000000000,
1-2 Y Z2          = 13884689/13894445.
```

The small root is bracketed by

```text
1/83350000000 < r_minus < 3/250000000000,

q(1/83350000000)
 = 2439/13894445000000000000 > 0,

q(3/250000000000)
 = -3049/125000000000000000000 < 0.
```

The contraction bound is

```text
Z2 r0 = 7317/20837500 < 1.
```

The contraction theorem gives the unique restricted root in the certified
ball. Hessian Lipschitz continuity then gives

```text
-D2f(w)|K
 > (c0-K0 r0)I
 = (20830183/250000000)I.
```

## From the slice to the full equation

Because the four coordinate rows are `X*`-orthonormal, `B` is onto and

```text
ann(K)=ran(B').
```

Restricted stationarity therefore gives a unique `lambda in R4` with

```text
Df(w)=B'lambda in X*.
```

The four rows are unit modes, so B169 gives

```text
||B'lambda||X*=||B'lambda||E*=|lambda|2.
```

Its multiplier estimate uses only `H2` data:

```text
|lambda|2
 <= 4 C_S(w)/|S(w)|+3 sqrt(2e(w))/e(w)+6/sqrt(D(w)).
```

No Ward identity enters this bound. The positive denominator floors above let
the forced B169 theorem prove `w in H3` before any translation Ward identity
is used.

Amplitude invariance gives `Df(w)[w]=0`. Now `partial_j w in H2`, so
translation invariance gives `Df(w)[partial_j w]=0`. Thus

```text
(B Gamma_raw(w))^T lambda=0,
Gamma_raw(w)=(w,partial_1 w,partial_2 w,partial_3 w).
```

B170 proves `sigma_min(B Gamma_raw(v12))>1/2`. At the root,

For a displacement `z`, the amplitude column has squared norm at most
`||z||X^2`. On each selected unit mode, a translation exchanges the real and
imaginary coordinate with multiplier `k_j`; summing the three translation
columns therefore has squared Frobenius norm at most `||z||X^2`. Hence the
complete four-column matrix has operator norm at most `sqrt(2)||z||X`, and

```text
||B(Gamma_raw(w)-Gamma_raw(v12))||2
 <= sqrt(2)||w-v12||X
 < (3/2)R
 = 5751/2000000000000.
```

Therefore

```text
sigma_min(B Gamma_raw(w))
 > 1/2-5751/2000000000000
 = 999999994249/2000000000000 > 0.
```

The Ward matrix is invertible, `lambda=0`, and `Df(w)=0 in X*`.

## Boundary

This proves one full stationary point of the shape functional and local
coercivity on one fixed affine slice. It does not prove quotient or global
maximality, a sharp constant, a stationary Navier--Stokes solution, a
Navier--Stokes trajectory theorem, NSE regularity, or the Clay problem.
