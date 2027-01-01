# A rational Wiener majorant gives the B46 launch an explicit residence

## Result and exact boundary

The B46 datum has more structure than a generic three-dimensional Navier--Stokes datum. It is
2D3C: its horizontal part is a planar one-shell Euler steady state, and its vertical part is a
passive scalar. This permits a noncircular, exact rational estimate of the launch residence.

Let `L=2197`, `q=4L`, and use the B46 values of `rho=61`, `epsilon`, `alpha`, and the scalar
amplitudes. There is a rational number

```text
S_*=10^(-52)                                                (1)
```

such that the actual smooth solution satisfies, for every

```text
0<t<=tau_*=S_*/L^2,
```

```text
T(t)>0,       G(t)>0,       H_gamma(t)>0,
q^2 X(t)-P(t)>0.                                        (2)
```

Here

```text
G=2 T E_q-F_q X,       H_gamma=P G-X^2T.                (3)
```

Since the horizontal enstrophy is strictly positive, `X>0`. Thus `B_q=G/X>0`, the normalized
signal `J_q` has the same positive sign, and

```text
Gamma=P G/(X^2 T)>1.                                    (4)
```

The exact fixed-packet parabolic residence is

```text
q^2 tau_*=16 S_*=1.6*10^(-51).                          (5)
```

This is a certificate for the fixed B46 orbit. It is deliberately tiny and is not claimed sharp.
It is no centered-P1 theorem, no parabolic Morrey theorem, no continuation criterion, and no
weak-solution theorem. It provides no datum-independent residence constant.
It does not solve the Clay problem.

## Exact 2D3C reduction

Write the solution as

```text
u(x,y,t)=(v_1(x,y,t),v_2(x,y,t),b(x,y,t)).               (6)
```

All five horizontal Fourier pairs lie on `|p|^2=10L^2`. For any planar one-shell field the
vorticity is proportional to its stream function, so its projected Euler nonlinearity vanishes.
Consequently

```text
v(t)=rho exp(-10L^2 t) v_0,
b_t=Delta b-v(t) dot grad b.                             (7)
```

The second equation is linear with a smooth, explicit coefficient. Hence this argument does not
invoke a hypothetical three-dimensional regularity estimate: the B46 trajectory is a global
smooth 2D3C trajectory independently of the residence calculation.

Use the parabolic time

```text
s=L^2 t.                                                 (8)
```

Let `A(s)=-v(s) dot grad/L^2` and `H=-Delta/L^2`. Then

```text
b_s=-H b+A(s)b,       A^(j)(s)=(-10)^j A(s).             (9)
```

## A rational weighted-Wiener estimate

For an integer `0<=m<=8`, set

```text
W_m(f)=sum_k (1+|k|_1/L)^m |f_hat(k)|.                  (10)
```

Absolute value may be replaced by `|Re|+|Im|`; all B46 scalar coefficients are real or purely
imaginary, so the initial values below remain exact. The ten signed base modes give the rational
operator constant

```text
C_m=2[
  3 alpha 5^m+3 5^m
 +(41/13) epsilon (57/13)^m
 +(477/169) epsilon (887/169)^m
 +(5277/2197) epsilon (11993/2197)^m].                  (11)
```

Indeed, for a signed base mode `p` and source mode `ell`,

```text
|p^perp dot ell|/L^2
 <= (|p|_infinity/L)(|ell|_1/L),

(1+|p+ell|_1/L)^m
 <= (1+|p|_1/L)^m(1+|ell|_1/L)^m.                      (12)
```

If `x=|ell|_1/L`, then `|ell|_2^2/L^2>=x^2/2`. Taking the upper Dini derivative coefficient by
coefficient and completing the square gives

```text
dW_m(b)/ds
 <= sum_ell weight_m(ell)|b_ell|[-x^2/2+rho C_m x]
 <= (rho^2 C_m^2/2) W_m(b).                            (13)
```

The constants increase with `m`. At `m=8`,

```text
C_8=
4610905229871564200813590345629610014194118300
-------------------------------------------------
983161492595855356299763814281675299001,               (14)

W_8(b_0)=(43*10^8+6*12^8)/25=6879890176/25.            (15)
```

Choose the exact moment window

```text
S_mom=1/(4 rho^2 C_8^2)

=966606520523310146586778387424684075090047922461993318667601273695302751598001
 /316440493726346729247389722479098672581045122159285047059289402508037311905709831375453542760000.
                                                               (16)
```

On this window the exponential exponent is at most `1/8`. Since
`exp(x)<1/(1-x)` for `0<x<1`, it follows that

```text
W_m(b(s))<2 W_8(b_0)       (0<=m<=8, 0<=s<=S_mom).      (17)
```

This intentionally replaces every lower scalar moment by the one common rational cap

```text
W=2 W_8(b_0).                                            (18)
```

## Time-jet majorants

Write `B_(j,r)` for an upper bound on `W_r(partial_s^j b)`. Differentiating (9), using
`||Hf||_r<=||f||_(r+2)` and `||A(s)f||_r<=rho C_r||f||_(r+1)`, and monotonically rounding every
remaining scalar moment upward to (18), gives

```text
B_(j,r)=d_(j,r) W,

d_(0,r)=1,
d_(1,r)=1+rho C_r,

d_(2,r)=(1+rho C_r)d_(1,r+2)+10 rho C_r,

d_(3,r)=(1+rho C_r)d_(2,r+2)
         +20 rho C_r d_(1,r+1)+100 rho C_r.             (19)
```

Only pairs with `r+2j<=8` are used. Thus `W_8` is sufficient for all third derivatives below;
no unrecorded higher Sobolev or analytic norm enters.

## Functional bounds with no quotient

Let

```text
V=2(10 alpha^2+10+30 epsilon^2).                         (20)
```

The absolute `j`th derivatives of the horizontal contributions to `E_q`, `X`, and `P` are bounded
exactly by

```text
L^2  (rho^2 V/2) 20^j,
L^4  (10 rho^2 V) 20^j,
L^6 (100 rho^2 V) 20^j.                                 (21)
```

For the scalar contribution, the regression uses the following binomial bounds:

```text
E_j^b=(1/2) sum_i binom(j,i) B_(i,0) B_(j-i,0),
X_j^b=      sum_i binom(j,i) B_(i,0) B_(j-i,2),
P_j^b=      sum_i binom(j,i) B_(i,2) B_(j-i,2).          (22)
```

In `E_j^b` the full scalar Wiener norm deliberately bounds the low projection. This is
conservative, but it avoids any false finite-support assumption after launch.

The transport functionals obey

```text
T_j^* =L^4 sum_(i+r+k=j) multinomial(j;i,r,k)
              B_(i,2) 10^r rho C_0 B_(k,1),

F_j^* =L^2 sum_(i+r+k=j) multinomial(j;i,r,k)
              B_(i,0) 10^r rho C_0 B_(k,1).             (23)
```

The normalized scalar bounds acquire the physical derivative factors omitted from `H=-Delta/L^2`:

```text
E_j^*=E_j^horizontal+E_j^b,
X_j^*=X_j^horizontal+L^2 X_j^b,
P_j^*=P_j^horizontal+L^4 P_j^b.                          (22a)
```

Here the horizontal terms are the three quantities in (21). If

```text
(a*b)_j=sum_i binom(j,i)a_i b_(j-i),                    (24)
```

then exact rational third-derivative caps are

```text
G_j^*=2(T^**E^*)_j+(F^**X^*)_j,

H_j^*=(P^**G^*)_j+(X^**X^**T^*)_j.                     (25)
```

The plus signs in (25) are absolute-value bounds; the actual definitions retain the minus signs in
(3). Similarly,

```text
M_1^*=q^2 X_1^*+P_1^*                                  (26)
```

bounds the first derivative of `M=q^2X-P`. Every quantity in (19)--(26) is rational.

## Launch jets and the rational window

B46's exact actual-vector-field engine gives

```text
T(0)=T_s(0)=0,
G(0)=G_s(0)=0,
H_gamma(0)=(H_gamma)_s(0)=0.                            (27)
```

The positive second derivatives in `s` are

```text
a_T=T_tt(0)/L^4,
a_G=X(0)(B_q)_tt(0)/L^4,

a_H=[P(0)X(0)(B_q)_tt(0)-X(0)^2T_tt(0)]/L^4.           (28)
```

The last sign is the delicate one. Its exact relative margin is

```text
Gamma(0+)-1
=4334040338974992697274906424545078612444820458404442105562327064126674184760039
 /191457958234163296803774646193686754910917636094612986073971859944401771970827357193669961
>0.                                                       (29)
```

Thus `a_H>0`; positivity of `G` alone would not have established `Gamma>1`.

Taylor's theorem in integral form says that if `f(0)=f_s(0)=0`, `f_ss(0)=a>0`, and
`|f_sss|<=M`, then

```text
f(s)>=s^2(a/2-Ms/6).                                    (30)
```

It is therefore enough to impose `s<=3a/(2M)`, for which the right side is at least
`a s^2/4`. For the P2 margin, `M(s)>=M(0)-M_1^*s`, so `s<=M(0)/(2M_1^*)` leaves half the launch
margin.

The five exact admissible windows are

```text
S_mom                         ~=3.054623348424e-18,
3a_T/(2T_3^*)                 ~=6.277723000527e-31,
3a_G/(2G_3^*)                 ~=7.439973068403e-37,
3a_H/(2H_3^*)                 ~=8.836845724235e-52,
M(0)/(2M_1^*)                 ~=2.084664909400e-10.      (31)
```

All comparisons are performed as exact `Fraction` comparisons in the regression. The gamma window
is the minimum, and the simple rational choice `S_*=10^(-52)` lies strictly below it. Equations
(30)--(31) prove (2) on the entire punctured interval, including the endpoint.

## Infinite-support passage

Although B46 launches from finite Fourier support, transport immediately generates additional
modes. The estimate does not freeze that support. Apply (13) first to the Fourier--Galerkin scalar
equations with the fixed finite base and an output projection. The Dini-derivative estimate is
uniform in the Galerkin radius. Standard compactness for this linear parabolic equation gives the
actual scalar solution, and Fatou lower semicontinuity passes (17) to the limit. Uniqueness of the
linear advection--diffusion equation identifies that limit with the vertical component of the
actual 2D3C Navier--Stokes solution.

This closes a quantitative local gap for one exact packet. It does not supply a universal
parabolic persistence lemma, a scale-summed observation theorem, or any Clay-relevant regularity
conclusion.
