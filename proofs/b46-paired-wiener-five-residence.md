# A paired `W_5` residence certificate for the B46 launch

## Result and exact boundary

Retain the B46 datum with

```text
L=2197,                 q=4L,
rho=61,                 lambda=11/500.                    (1)
```

Here `lambda` multiplies the vertical passive scalar while the horizontal one-shell base and all
Fourier supports are unchanged. Put `s=L^2t`. The following rational number is admissible:

```text
S_*=121/(5*10^32)=2.42*10^(-31).                         (2)
```

For the actual smooth 2D3C Navier--Stokes trajectory and every `0<s<=S_*`,

```text
T(s)>0,
G(s)=2T(s)E_q(s)-F_q(s)X(s)>0,
H_gamma(s)=P(s)G(s)-X(s)^2T(s)>0,
M_P2(s)=q^2X(s)-P(s)>0.                                  (3)
```

Because `X>0`, (3) implies `B_q=G/X>0`. Because `T>0`, the third inequality gives

```text
Gamma=P G/(X^2T)>1.                                      (4)
```

The physical residence is `tau_*=S_*/L^2`, and its exact parabolic size is

```text
q^2 tau_*=16S_*
            =3.872*10^(-30).                             (5)
```

Relative to B48's promoted parabolic residence, the exact improvement factor is

```text
242000000000000000/9.                                    (6)
```

This remains a certificate for one fixed smooth 2D3C orbit. It is no centered-P1 theorem, no
parabolic Morrey theorem, no continuation criterion, and no weak-solution theorem. It supplies no
datum-independent residence constant and does not solve the Clay problem.

## Why no unresolved regularity input is used

Write the velocity as `u=(v_1,v_2,b)`. All horizontal modes lie on the radius
`|p|^2=10L^2`. The planar one-shell Euler nonlinearity vanishes, hence

```text
v(s)=rho exp(-10s)v_0,
b_s=-Hb+A(s)b,
H=-Delta/L^2,
A(s)=-v(s) dot grad/L^2,
A^(r)(s)=(-10)^rA(s).                                    (7)
```

Thus `b` solves a linear advection--diffusion equation with a prescribed smooth coefficient. The
global smoothness used below belongs to this linear 2D3C reduction, not to a hypothetical
three-dimensional Navier--Stokes regularity theorem.

## Propagating only `W_5`

For an integer `m>=0`, define

```text
w(k)=1+|k|_1/L,
W_m(f)=sum_k w(k)^m |f_hat(k)|.                           (8)
```

The coefficient norm may be the Gaussian rational norm `|Re|+|Im|`. Multiplication by the purely
real or purely imaginary B46 operator coefficients preserves its triangle inequality. The ten
signed horizontal modes give the same rational operator constant as in B47,

```text
C_m=2[
  3 alpha 5^m+3 5^m
 +(41/13) epsilon (57/13)^m
 +(477/169) epsilon (887/169)^m
 +(5277/2197) epsilon (11993/2197)^m].                   (9)
```

At `m=5`,

```text
C_5=
3478251570000666067523451972047100
----------------------------------,
92711730937442656803838901437

W_5(b_0)/|lambda|=172*10^5+24*12^5=23171968.            (10)
```

The coefficientwise upper Dini estimate from B47 applies verbatim:

```text
dW_5(b)/ds <=(rho^2 C_5^2/2)W_5(b).                     (11)
```

On

```text
S_mom=1/(4rho^2C_5^2),                                  (12)
```

the exponential exponent is at most `1/8`, so the elementary bound
`exp(x)<1/(1-x)` gives

```text
W_5(b(s))<2W_5(b_0)
          =46343936 |lambda|.                           (13)
```

For completeness, apply (11) first to Fourier--Galerkin truncations of the scalar equation. The
constant is independent of the truncation radius. Standard compactness for the linear parabolic
equation identifies the limit with the actual scalar, and Fatou lower semicontinuity passes (13)
to that limit. Transport creates infinite Fourier support after launch, but no frozen-support
assumption is made.

## The finite-shift word lemma

The improvement over B47 comes from retaining output matching until two scalar factors are paired.
A finite-shift word is a triple `(delta,c,d)` with the following meaning: if its source is the mode
`ell`, then its output is `ell+delta` and its absolute coefficient is bounded by

```text
c w(ell)^d |b_hat(ell)|.                                 (14)
```

Start with `I=(0,1,0)`. If `p` is a signed base mode with stream amplitude `a_p`, the two operator
updates are

```text
H:(delta,c,d)
  ->(delta,c w(delta)^2,d+2),

A_p:(delta,c,d)
  ->(delta+p,
     c rho |a_p| (|p|_infinity/L) w(delta),
     d+1).                                                (15)
```

Indeed,

```text
|ell+delta|_2^2/L^2 <=w(ell)^2w(delta)^2,

|p^perp dot (ell+delta)|/L^2
 <=(|p|_infinity/L)w(ell)w(delta).                       (16)
```

Let `J_j` denote the positive word collection bounding `partial_s^j b`. Differentiating (7) and
taking absolute values gives the exact recurrence used by the certificate:

```text
J_0=I,

J_(j+1)=H J_j
        +sum_(r=0)^j binom(j,r)10^r A J_(j-r).            (17)
```

For `j=0,1,2,3`, the word counts are respectively

```text
1, 11, 131, 1561.                                        (18)
```

Now pair a word `(delta_1,c_1,d_1)` with `(delta_2,c_2,d_2)`. Equality of their output modes forces
their source modes `ell` and `m` to satisfy

```text
m=ell+Delta,              Delta=delta_1-delta_2.          (19)
```

The weights obey both `w(ell)<=w(Delta)w(m)` and `w(m)<=w(Delta)w(ell)`. If
`d_1+d_2<=10`, then at most one degree exceeds five, and

```text
w(ell)^d1 w(m)^d2
 <=w(Delta)^e w(ell)^5w(m)^5,

e=max(d_1-5,d_2-5,0).                                   (20)
```

After summing the matched source pairs and enlarging to the positive double sum, (20) proves

```text
|<Word_1 b,Word_2 b>|
 <=c_1c_2 w(Delta)^e W_5(b)^2.                          (21)
```

A fixed sharp low projection only removes output modes, so the same estimate bounds `F_q` and
`E_q`. This is the key step that B47's separate jet norms did not use.

## Complete differential-degree ledger

For a time derivative of total order `j`, the paired degrees are

```text
functional       scalar pairing                       maximum degree at j=3

E                <b,b>                               2j       =6
X                <b,Hb>                              2j+2     =8
P                <Hb,Hb>                             2j+4    =10
T                <Hb,A(s)b>                          2j+3     =9
F_q              <P_qb,A(s)b>                        2j+1     =7.       (22)
```

In the transport rows, time derivatives assigned to `A(s)` contribute factors of ten but no
additional scalar differential degree. Thus every `E`, `X`, `P`, `T`, and `F_q` derivative through
order three is covered by (21). The physical factors are respectively `1`, `L^2`, `L^4`, `L^4`,
and `L^2`, exactly as in B47.

The exact regression independently constructs the signed base set and all word shifts, then checks
(18), the degree ledger, shift reachability, and Hermitian symmetry. With signs restored in (17),
it expands and applies every individual generated word to the exact scalar packet. Their sums agree
through order three with both the unexpanded scalar recursion and the vertical component of the
repository's full vector Navier--Stokes derivative engine. The terminal coefficient is zero through
order two; exactly six third-order words reach it, and their exact Gaussian-rational sum is the
nonzero B46 terminal third jet. Direct exact derivatives of all five functionals are below the
paired bounds. The same check covers `T`, `G`, and `H_gamma` through third order and `M_P2` through
first order.

## Functional majorants and Taylor windows

Let `y=lambda^2`. Since (13) is linear in `|lambda|`, every scalar quadratic bound is linear in
`y`. For `0<=j<=3`, the paired construction gives exact rational polynomials

```text
E_j^*=e_(j,0)+e_(j,1)y,
X_j^*=x_(j,0)+x_(j,1)y,
P_j^*=p_(j,0)+p_(j,1)y,
T_j^*=t_(j,1)y,
F_j^*=f_(j,1)y.                                         (23)
```

Binomial convolution in time and ordinary convolution in `y` give

```text
G_j^*=2(T^**E^*)_j+(F^**X^*)_j,

H_j^*=(P^**G^*)_j+(X^**X^**T^*)_j.                     (24)
```

The plus signs are absolute-value bounds; the actual functionals have the minus signs in (3).
Similarly,

```text
M_1^*=q^2X_1^*+P_1^*                                   (25)
```

bounds the derivative of `M_P2=q^2X-P`.

At launch, `T`, `G`, and `H_gamma` and their first derivatives vanish, while their second
derivatives are positive. If `f(0)=f_s(0)=0`, `f_ss(0)=a>0`, and `|f_sss|<=M`, Taylor's integral
formula gives

```text
f(s)>=s^2(a/2-Ms/6).                                    (26)
```

Therefore `s<=3a/(2M)` leaves the lower bound `as^2/4`. The P2 window is
`M_P2(0)/(2M_1^*)`.

## Re-optimizing the scalar scale

The launch algebra is unchanged from B48. With positive rational coefficients `A,B,C,D,E`,

```text
(H_gamma)_(ss)(0)=Ay^2-By^3,

H_3^*(y)=y(C+Dy+Ey^2).                                  (27)
```

Hence the gamma window is

```text
W_gamma(y)=(3/2)y(A-By)/(C+Dy+Ey^2).                    (28)
```

The sign of its derivative is the sign of

```text
AC-2BCy-(AE+BD)y^2.                                     (29)
```

This quadratic is strictly decreasing on `y>0` and has one positive root. Exact rational sign
evaluation gives the bracket

```text
2195537685739679/10^17
 <lambda_*
 <2195537685739680/10^17.                               (30)
```

The other four windows can be controlled on the entire bracket, not merely sampled at its
endpoints. The moment window is constant. The stretching numerator and denominator are both
positive multiples of `y`, so that window is constant. The signal third-derivative majorant is
`y(g_1+g_2y)` with `g_1,g_2>0`, whereas its launch numerator is a positive multiple of `y`; hence
the signal window is decreasing. Finally, the P2 window has the form

```text
(m_0-m_1y)/(2(d_0+d_1y)),       m_0,m_1,d_0,d_1>0,       (30a)
```

so its derivative has the strictly negative numerator `-m_1d_0-m_0d_1`. Exact coefficient-sign
checks establish each assertion. At the upper endpoint of (30), the moment, stretching, signal,
and P2 windows are respectively above `10^(-20)`, `10^(-20)`, `10^(-21)`, and `10^(-6)`, while
gamma needs an interval bound because its maximum lies inside the bracket. Put
`y_-=lambda_-^2` and `y_+=lambda_+^2` for its endpoints. Exact arithmetic gives

```text
A-2By_+>0,

(3/2)y_+(A-By_+)/(C+Dy_-+Ey_-^2)<10^(-30).              (30b)
```

The first inequality makes `y(A-By)` increasing throughout the bracket, while the denominator in
(28) is increasing. The second inequality therefore bounds gamma by `10^(-30)` at every point in
the bracket, including its interior maximum. Thus every non-gamma window stays strictly above
gamma at the root. Since the minimum of all five windows never exceeds gamma, (29)--(30) identify
the unique positive-scale maximizer of the complete minimum-certificate architecture. Numerically only,

```text
lambda_*=0.02195537685739679049...,
max W_gamma=2.422031884544388*10^(-31).                  (31)
```

The simpler rational choice in (1) has the exact-comparison ledger

```text
window          approximate value

moment          4.7733990015541055*10^(-14)
stretching      3.2140496302627865*10^(-20)
signal          5.24789819906334*10^(-21)
gamma           2.422024725475738*10^(-31)
P2              6.011721236689021*10^(-5).              (32)
```

Gamma is the exact minimum and is strictly larger than (2). Equations (26) and (32) therefore
prove (3) on the whole punctured interval, including its endpoint.

## The precise `W_4` boundary

The claim that `W_5` is necessary is deliberately restricted to this closed statewise pairwise architecture.
Consider the heat equation and one Hermitian high-frequency scalar pair. Normalize
its amplitude like `w(k)^(-4)`. Its `W_4` norm stays bounded, whereas the normalized third
derivative `L^(-4)P_b'''` contains

```text
8 (|k|^2/L^2)^5 |b_hat(k)|^2,                            (33)
```

which grows quadratically with the frequency scale. Thus no uniform statewise estimate of the
`P'''` pairing can be closed from `W_4` alone. This does not rule out a different proof exploiting
special cancellations, time-integrated estimates, or positive-time smoothing. It establishes only
the moment threshold needed by the finite-shift pairwise closure proved here.

The outcome is an exact improvement of one conservative residence calculation, not a global
Navier--Stokes regularity result.
