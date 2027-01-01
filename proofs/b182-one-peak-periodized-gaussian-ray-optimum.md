# B182: a one-peak kinetically compatible algebraic contact

## Result

Here “one-peak” means one periodized Euclidean packet per fundamental cell. It
does not assert that the resulting vector field has a unique spatial critical
maximum. The primitive Fourier test below excludes only nontrivial isotropic
integer replication `T_nU(x)=U(nx)`.

There is a real smooth mean-zero divergence-free field `V` on the side-`2*pi`
torus such that its ray-optimal saturation has

```text
Xi_D=Theta(V)D(V)/(2E(V))>1,
Xi_H=Theta(V)E(V)/H(V)>136.
```

For the unique `z_*>0` satisfying

```text
(1+z_*)exp(-z_*)=Theta(V),
```

we moreover have `z_*<100`. At the ray-optimal state `u_*=c_theta V`, set
`E_ref=E_*exp(-z_*)`. Then

```text
F/C0=Theta(V)exp(z_*)-(1+z_*)=0,
H(u_*)<E_ref.
```

Thus this exact algebraic contact passes the actual kinetic-energy budget that
excluded the B175/B180 pair. It is a static compatibility theorem. It does not
construct a forward preimage or trajectory, certify a first contact, determine
`F'`, or prove continuation, blowup, regularity, or the Clay problem.

## 1. Zero-error compact-support existence core

The sealed compact-profile theorem gives a real
`W in C_c^infinity(R3;R3)` with

```text
div W=0,       E(W)=e>0,       S(W)=s>0,       D(W)=d>0.
```

Put `supp W` in a ball of radius `R_supp`. Place its center at `x_0` in one
flat torus chart. Whenever

```text
lambda>R_supp/pi,
```

the field

```text
V_lambda(x)=lambda^(1/2)W(lambda(x-x_0))
```

is supported strictly inside that chart and extends by zero to a smooth
periodic field. There is no cutoff or image error. The sealed localized
critical-scaling proof gives

```text
E(V_lambda)=e,
D(V_lambda)=lambda^2 d,
S(V_lambda)=lambda^(3/2)s.
```

At the positive-production ray optimum,

```text
c_theta=4nu D/(3S),
Theta(V)=pi^4 S(V)^4/(32E(V)^3D(V)^3),
Xi_D=Theta(V)D(V)/(2E(V))
    =lambda^2 pi^4 s^4/(64e^4d^2).
```

Hence every choice

```text
lambda>max(R_supp/pi,8e^2d/(pi^2s^2))
```

gives `Xi_D>1` exactly. This proves existence independently of the explicit
infinite image calculation below.

## 2. Explicit periodized Gaussian witness

Define on `R3`

```text
A(x,y,z)=-(0,x^3z^2,x^3y^3z^2)exp(-(x^2+y^2+z^2)),
W=curl A.
```

Fix

```text
lambda=10000000
```

and any center `x_0` on the torus. Define

```text
A_lambda(x)=lambda^(-1/2) sum_(m in Z3)
             A(lambda(x-x_0+2pi m)),
V_lambda=curl A_lambda.
```

All differentiated image series converge absolutely and locally uniformly.
Therefore `A_lambda` and `V_lambda` are real and smooth. The curl makes
`V_lambda` divergence-free, and the integral of a periodic derivative is zero,
so it is mean zero.

### Pairing and Fourier normalization

All physical quantities use the torus integral. If `V_T=(2pi)^3`, raw Fourier
coefficients and the B181 unitary coefficients are related by

```text
hat f_k=V_T^(-1) integral_T3 f(x)exp(-ikx)dx,
f_k=sqrt(V_T) hat f_k.
```

Consequently Parseval reproduces the physical integral. The unfolded
Euclidean moments below carry no hidden `(2pi)^-3` factor.

## 3. Exact Euclidean invariants

Write `omega=curl W`. Exact polynomial differentiation and even Gaussian
moments give

```text
h0=(1/2)int_R3 |W|^2
  =8013/65536 (pi/2)^(3/2),
e0=(1/2)int_R3 |omega|^2
  =87129/65536 (pi/2)^(3/2),
d0=int_R3 |grad omega|^2
  =1316919/32768 (pi/2)^(3/2),
s0=int_R3 omega_i partial_i W_j omega_j
  =185/7776 (pi/3)^(3/2)>0.
```

The calculation uses

```text
int_R t^(2n)exp(-a t^2)dt/sqrt(pi/a)
=(2n-1)!!/(2a)^n.
```

The exact coefficient scans are

```text
|W|coeff,1=19<40,                 degree 9,
|omega|coeff,1=146<880,           degree 10,
|grad omega|coeff,1=1870<31680,   degree 11,
|grad W|coeff,1=236<1320,         degree 10.
```

## 4. Exact unfolding formulas

For a two-factor quantity, expand both image sums, fix the first image index
`m`, and put `h=n-m`. Translation and the change of variable
`y=lambda(x-x_0+2pi m)` give

```text
int_T3 sum_m P(lambda(x-x0+2pi m))
       sum_n P(lambda(x-x0+2pi n)) dx
=lambda^(-3) sum_(h in Z3)
 int_R3 P(y)P(y+2pi lambda h)dy.                         (1)
```

If `a_h=2pi lambda h` and `z=y+a_h/2`, then

```text
|y|^2+|y+a_h|^2=2|z|^2+|a_h|^2/2.                      (2)
```

The `h=0` term is the Euclidean main term.

For stretching, expand three image sums, fix `m`, and put
`p=n-m`, `q=l-m`. With `a_p=2pi lambda p`, `a_q=2pi lambda q`, exact unfolding
gives a double sum over `(p,q) in Z3xZ3`. Centering at
`z=y+(a_p+a_q)/3` gives

```text
|y|^2+|y+a_p|^2+|y+a_q|^2
=3|z|^2+(|a_p|^2+|a_q|^2+|a_p-a_q|^2)/3.              (3)
```

Only `(p,q)=(0,0)` is the Euclidean stretching term.

## 5. Fully rational image-tail bounds

Use the elementary enclosure `3<pi<4`. On the max-norm shell `j>=1`,

```text
N2(j)=(2j+1)^3-(2j-1)^3=24j^2+2<=26j^2,
N3(j)=(2j+1)^6-(2j-1)^6<=729j^6.                      (4)
```

Equations (2)--(3) yield the penalties

```text
exp(-18lambda^2j^2),       exp(-12lambda^2j^2).         (5)
```

The shifted polynomial arguments are bounded respectively by
`1+|z|_1+12lambda j` and `1+|z|_1+24lambda j`.

For even `N`, normalized Gaussian moments give the rational bound

```text
E_a[(1+|z|_1)^N]
<=2^(N-1)[1+3^N(N-1)!!/(2a)^(N/2)].                   (6)
```

The order-40 exponential series gives, for every `T>0`,

```text
exp(-Tj^2)<=40!/(Tj^2)^40.                             (7)
```

After multiplying by a shell polynomial `j^K`, the remaining power is
`j^(-(80-K))`. The correctly oriented integral test is

```text
sum_(j>=1)j^(-p)<=1+int_1^infinity x^(-p)dx=p/(p-1),
p>1.                                                   (8)
```

No reciprocal of `j^K<=2^(K(j-1))` is used.

Applying (4)--(8) to `W`, `omega`, `grad omega`, and the cubic
`omega_i partial_i W_j omega_j` produces explicit rational relative errors,
each strictly below `1/100`. Therefore

```text
99 lambda^(-2)h0/100 <=H_lambda<=101 lambda^(-2)h0/100,
99 e0/100             <=E_lambda<=101 e0/100,
99 lambda^2d0/100     <=D_lambda<=101 lambda^2d0/100,
99 lambda^(3/2)s0/100 <=S_lambda<=101 lambda^(3/2)s0/100.
                                                               (9)
```

In particular `S_lambda>0`.

## 6. Exact `Xi_D`, `Xi_H`, and `Theta` bounds

The Euclidean ratios simplify to

```text
q_D=177009501798029142866914181120000
    /254051444187062923611805981900241552808587289,
q_H=177009501798029142866914181120000
    /353142848046167144634886775570590434067623363.
```

Using (9), `pi>3`, and `lambda^2=10^14`,

```text
Xi_D>=3q_D 10^14 (99/100)^4/(101/100)^6>1,             (10)
Xi_H>=3q_H 10^14 (99/100)^4/(101/100)^6
    =2591596115824944680714490525777920000000000000000000000
     /19045280152498775896643964800196943823500153092003561
    >136.                                               (11)
```

The same two-sided bounds give

```text
Theta_lower
=25915961158249446807144905257779200000000
 /207088008786604997516372395991059468163951683358689413
>10^-14,

Theta_upper
=736787189516525344656695172797353164800000000
 /3615173706106759134270210474796053923331123562673933301279
<1.                                                     (12)
```

Thus `10^-14<Theta(V_lambda)<1`.

## 7. Algebraic contact and kinetic compatibility

Let

```text
g(z)=(1+z)exp(-z).
```

It decreases strictly from one to zero on `z>0`, so (12) gives a unique
`z_*>0` with `g(z_*)=Theta`. The positive exponential series implies

```text
exp(100)>100^20/20!,
g(100)<101*20!/100^20
      =1499774797521/61035156250000000000000000000000
      <10^-14<Theta.                                   (13)
```

Monotonicity gives `z_*<100`, hence `1+z_*<101`.

At `u_*=c_theta V_lambda`, ray reduction gives `theta(u_*)=Theta`. Define

```text
E_ref=E_*exp(-z_*),       r_*=E_*/E_ref=exp(z_*).
```

For completeness, the canonical quantities are

```text
gamma=27/(8pi^4),
theta=nu^3 E'/(gamma E^3),
Acal=Lnu E'/E^2,
C0=gamma L E_ref/nu^2,
F=Acal-C0(1+log(E/E_ref)).
```

Then the exact canonical-gap identity is

```text
F/C0=Theta r_*-(1+z_*)=0.                              (14)
```

Moreover, by (11),

```text
E_ref/H(u_*)
=(E_*/H(u_*))exp(-z_*)
=Xi_H/(1+z_*)
>136/101>1.                                            (15)
```

Therefore `H(u_*)<E_ref`. The static pair passes the actual kinetic-energy
budget. Equation (15) is necessary compatibility, not a semigroup preimage.

## 8. Primitive Fourier coefficient

At `k=(1,0,0)`, put `xi=1/lambda`. Direct one-dimensional Gaussian Fourier
differentiation shows that the second component of the transformed potential
is a nonzero imaginary multiple of

```text
xi(6-xi^2)exp(-xi^2/4).
```

Since `0<lambda^-2<6`, this is nonzero. Hence the third component of
`hat V_lambda(1,0,0)=ik cross hat A_lambda(k)` is nonzero. Any isotropic
replication `T_nU(x)=U(nx)` has Fourier support in `nZ3` for an integer
`n>=2`; the primitive coefficient excludes that construction. It does not
exclude anisotropic replication in only the `y` or `z` directions.

## 9. Strict truth boundary

Certified:

- a zero-image-error compact-support existence core;
- the explicit periodized Gaussian at `lambda=10^7`;
- exact `Xi_D>1`, `Xi_H>136`, and `10^-14<Theta<1`;
- an algebraic `F=0` state/reference pair with `H(u_*)<E_ref`;
- a nonzero primitive Fourier coefficient.

Not certified: a forward preimage, reachability, a trajectory realizing the
pair, a first contact, `DlogTheta=0`, a sign of `F'`, continuation, blowup,
Navier--Stokes regularity, or the Clay problem.

Verdict:

```text
EXACT_ONE_PEAK_PERIODIZED_GAUSSIAN_KINETICALLY_COMPATIBLE_ALGEBRAIC_CONTACT_ONLY
```
