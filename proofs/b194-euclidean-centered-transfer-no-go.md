# B194 exact Euclidean centered-transfer no-go

## Statement and scope

Let `L=-Delta` and `N=P(u cross curl u)` on `R3`. For a smooth decaying
divergence-free field define

```text
H=(1/2)<u,u>, E=(1/2)<u,Lu>, D=<Lu,Lu>, Q3=<Lu,L^2u>,
S=<Lu,N>, T=<L^2u,N>, x=D/(2E), beta=Q3/D,
V=beta-x, C=2T/D-S/E=2(T-xS)/D, R_flux=C/V.
```

For the polynomial--Gaussian field used by B182, this packet proves exactly

```text
R_flux(c_theta W)=245792366147836/12159142090485>20>2,
c_theta=4D(W)/(3S(W)).                                      (1)
```

Consequently, for every fixed finite `C1>=0` and `0<epsilon<2`, the Euclidean
critical localization family eventually violates

```text
C_lambda <= (2-epsilon)nu V_lambda+C1 E_lambda/nu.           (2)
```

This is a pointwise localized-profile obstruction to the coefficient required
by the B192 history gate. It is not a periodized theorem: no image-tail bounds
for `Q3` or `T` are proved here. It therefore does not refute a Navier--Stokes
trajectory or history and gives no all-data or Clay conclusion.

## 1. Independent polynomial reconstruction

Put `r^2=x^2+y^2+z^2` and

```text
A=-(0,x^3 z^2,x^3 y^3 z^2) exp(-r^2),  W=curl A.
```

The executable reconstructs `W`, `omega=curl W`, `LW`, and `L^2W` using exact
polynomial dictionaries. It does not import B182 at runtime. The inherited
B182 source defining the same potential is nevertheless byte-locked and
rehashed for provenance.

For any monomial, odd powers integrate to zero, while

```text
int_R t^(2n) exp(-a t^2) dt / sqrt(pi/a)
  =(2n-1)!!/(2a)^n.                                         (3)
```

Writing

```text
A2=(pi/2)^(3/2), A3=(pi/3)^(3/2),
```

exact expansion of the quadratic and cubic polynomials gives

```text
H =       8013/65536 A2,
E =      87129/65536 A2,
D =    1316919/32768 A2,
Q3=   24430743/32768 A2,
S =         185/7776 A3,
T =           238/243 A3.                                  (4)
```

The executable also checks independently

```text
E=(1/2)||omega||_2^2=(1/2)<W,LW>,
D=||LW||_2^2=||grad omega||_2^2,
Q3=<LW,L^2W>=||grad LW||_2^2.                               (5)
```

Because `LW` and `L^2W` are divergence-free, self-adjointness of the Leray
projector removes it from the pairings defining `S` and `T`. Direct integration
against `W cross omega` produces the last two lines of (4), with their stated
positive signs.

## 2. Centered-transfer constants

Equations (4) give

```text
x=438973/29043,
beta=8143581/438973,
V=beta-x=43816728254/12749092839>0,                          (6)
T-xS=139981483/225838368 A3.
```

Therefore

```text
C(W)=(2/3)^(3/2) 286682077184/9294088679631,
R_flux(W)=(2/3)^(3/2) 143341038592/15971197448583.           (7)
```

Quadratic quantities scale like amplitude squared and `S,T` like amplitude
cubed. Hence `V(aW)=V(W)`, while `C(aW)=aC(W)`. The B182 ray amplitude is

```text
c_theta=(106670439/47360)(3/2)^(3/2).                        (8)
```

The reciprocal radical factors in (7)--(8) cancel, leaving

```text
C(c_theta W)=1119851864/16118865,
R_flux(c_theta W)=245792366147836/12159142090485.             (9)
```

The strict rational comparison is stronger than required:

```text
R_flux-20=2609524338136/12159142090485>0,
R_flux-2=221474081966866/12159142090485>0.                   (10)
```

## 3. Critical localization and the lower-order energy term

For `a>0`, set

```text
u_lambda(x)=nu lambda a W(lambda x).
```

Changing variables gives the exact scaling table

```text
H_lambda =nu^2 a^2 lambda^(-1) H,
E_lambda =nu^2 a^2 lambda E,
D_lambda =nu^2 a^2 lambda^3 D,
Q3_lambda=nu^2 a^2 lambda^5 Q3,
S_lambda =nu^3 a^3 lambda^3 S,
T_lambda =nu^3 a^3 lambda^5 T.                              (11)
```

It follows that

```text
x_lambda=lambda^2 x, beta_lambda=lambda^2 beta,
V_lambda=lambda^2 V, C_lambda=nu a lambda^2 C,
R_flux(u_lambda)/nu=a R_flux(W).                             (12)
```

Thus the ray value (9) is independent of `lambda`. In contrast,

```text
E_lambda/(nu^2 V_lambda)=a^2(E/V)/lambda,                    (13)
E/V=(1110815709969231/2871573102854144) A2.
```

For `a=c_theta`, write

```text
K=(341266723044017492313920238143877
   /51526809391036145808179200) A2>0.                        (14)
```

Then the rightmost term in the normalized history gate is exactly `C1 K/lambda`.

## 4. Exact pointwise absorption no-go

Assume (2) held uniformly over the ray-localized Euclidean family. Dividing by
the positive quantity `nu V_lambda` and using (9), (12), and (14) would give

```text
R_flux(c_theta W) <= 2-epsilon+C1 K/lambda.                  (15)
```

The elementary bounds `pi<4` and `2sqrt(2)<3` give `A2<3`. Thus the entirely
rational sufficient choice

```text
lambda>
  3 C1 (341266723044017492313920238143877
        /51526809391036145808179200)
  /(R_flux-2+epsilon)                                       (16)
```

makes the right side of (15) strictly smaller than its left side. This proves
the no-go for every fixed finite `C1>=0` and `0<epsilon<2`.

The conclusion is deliberately narrow. It does not refute estimates with an
arbitrarily enlarged `2+epsilon` coefficient and does not refute the standard
small-epsilon Young form. It obstructs exactly the `2-epsilon` coefficient
required by the proposed history gate.

## Truth boundary

B194 certifies exact Euclidean polynomial--Gaussian moments, the exact centered
ray ratio, its critical scaling, and the Euclidean pointwise absorption no-go
above. It does not certify periodized `Q3` or `T` image tails, a finite-lambda
periodic centered-transfer ratio, trajectory reachability or exclusion,
all-data continuation, regularity or blowup, or the Clay problem.
