# B184: accumulated kinetic fuel excludes B182 as the first contact

## Result and boundary

Let a smooth mean-zero solution of the unforced three-dimensional periodic
Navier--Stokes equations start with enstrophy `E0>0`. If its first nonnegative
canonical-gap contact occurs at log-enstrophy height

```text
z=log(E/E0)>0,
```

then the exact kinetic-fuel speed limit is

```text
log(1+z)
 <=gamma*E0*H(t0)/(2*nu^4)
 <=gamma*(E0/nu^2)^2/2,                                 (1)
```

where `t0` is the last time before contact with `E(t0)=E0`. This theorem does
not assume that enstrophy is monotone and does not divide by `E'`.

For the B182 reference enstrophy, exact rational bounds give

```text
E_ref/nu^2<U<5,
gamma*(E_ref/nu^2)^2/2<25/48<1,                         (2)
```

while its target has `z_*>32`, so

```text
log(1+z_*)>log(33)>3.                                   (3)
```

Equations (1)--(3) are incompatible. Therefore the B182 state/reference pair
cannot be realized as the first nonnegative-gap contact of a smooth forward
trajectory launched with enstrophy `E_ref`.

This does **not** exclude every forward preimage of the B182 state. It proves
the sharper dichotomy that any such preimage must already contain a strictly
earlier `F=0` contact, possibly at launch. B184 constructs no such trajectory
or earlier contact and proves no continuation, blowup, arbitrary-data
regularity, or Clay theorem.

## 1. Canonical gap as a fuel speed

Use the B181 side-`2pi` normalization

```text
H=(1/2) sum_k |u_k|^2,
E=(1/2) sum_k |k|^2|u_k|^2,
H'=-2nu E,
H(t)<=H(0)<=E0.
```

Set `R=E'`, `sigma=log(E/E0)`, and

```text
b=nu^3 R/[gamma E0 E^2(1+sigma)].                       (4)
```

The B181 gap identity

```text
F/C0=theta*(E/E0)-(1+sigma),
theta=nu^3R/(gamma E^3)
```

becomes

```text
F/C0=(1+sigma)(b-1).                                    (5)
```

Suppose `t_*` is a first nonnegative-gap contact with
`z=sigma(t_*)>0`. The set of times in `[0,t_*]` at which `E=E0` is nonempty
and closed. Let `t0` be its maximum. Then

```text
sigma(t0)=0,
sigma(t)>0 for t0<t<=t_*,
1+sigma(t)>0.
```

Because `F<=0` before the first contact, (5) gives `b<=1` on this entire
interval. No sign assumption on `R` is needed.

Define spent kinetic fuel and logarithmic height by

```text
kappa(t)=gamma E0[H(t0)-H(t)]/(2nu^4),
Y(t)=log(1+sigma(t)).                                    (6)
```

The energy identity gives the strictly positive clock

```text
kappa'=gamma E0 E/nu^3>0.                               (7)
```

Direct differentiation of `Y`, followed by cancellation with (7), gives

```text
Y'=R/[E(1+sigma)],
dY/dkappa=b.                                            (8)
```

Unlike the `q=(EE''-2R^2)/R^2` action coordinate, (8) divides by neither `R`
nor `EE''-2R^2`; it is regular through every production threshold. Negative-
production detours simply give negative speed.

Integrating (8) and using `b<=1` proves

```text
log(1+z)=Y(t_*)-Y(t0)
        =integral_0^kappa_* b dkappa
        <=kappa_*.
```

Finally, kinetic energy is nonnegative and nonincreasing, while Poincare gives
`H(0)<=E0`. Hence

```text
kappa_*
 <=gamma E0 H(t0)/(2nu^4)
 <=gamma E0 H(0)/(2nu^4)
 <=gamma(E0/nu^2)^2/2.
```

This proves (1). Equivalently, every first contact obeys the data-dependent
height bound

```text
z_first<=exp[gamma E0 H(t0)/(2nu^4)]-1.                 (9)
```

## 2. Exact B182 reference identity

For the B182 periodized Gaussian shape write its enstrophy, dissipation, and
stretching as `E(V),D(V),S(V)`. At the ray optimum,

```text
c_theta=4nu D/(3S),
E_*/nu^2=16D^2E/(9S^2),
Theta=pi^4S^4/(32E^3D^3).
```

The root equation and reference definition are

```text
(1+z_*)exp(-z_*)=Theta,
E_ref=E_*exp(-z_*).
```

Multiplication cancels two powers each of `S,D,E` and gives the exact identity

```text
E_ref/nu^2
 =pi^4 S(V)^2/[18 E(V)^2 D(V)(1+z_*)].                 (10)
```

This form is much sharper for the fuel budget than separately bounding `E_*`
and `exp(-z_*)`.

## 3. Rational bound below five

Let

```text
l=10^7,
e=87129/65536,
d=1316919/32768,
s=185/7776,
ell=99/100,
u=101/100.
```

B182 proves

```text
E(V)>=ell*e0,
D(V)>=ell*l^2*d0,
S(V)<=u*l^(3/2)*s0,
```

where

```text
e0=e*(pi/2)^(3/2),
d0=d*(pi/2)^(3/2),
s0=s*(pi/3)^(3/2).
```

B183 proves `z_*>32`. Substitution in (10) therefore yields

```text
E_ref/nu^2
 <[l/33]*(u^2/ell^3)*[pi^4 s0^2/(18e0^2d0)].           (11)
```

The exact Gaussian factors reduce to

```text
pi^4 s0^2/(18e0^2d0)
 =[8 sqrt(2) pi^(5/2)/243]*s^2/(e^2d).
```

Using `sqrt(2)<3/2` and `pi<4`, hence `pi^(5/2)<32`, bounds the bracket by

```text
(128/81)*s^2/(e^2d).
```

Thus the right side of (11) is the explicit rational

```text
U=(10^7/33)*(101/100)^2/(99/100)^3
   *(128/81)*(185/7776)^2
   /[(87129/65536)^2*(1316919/32768)]

 =6141946279742773657600000000000
  /1531093146204250943738539293717
 <5.                                                        (12)
```

Since `pi>3`,

```text
gamma=27/(8pi^4)<1/24.
```

Poincare and (12) therefore give the B182 initial-fuel cap

```text
gamma(E_ref/nu^2)^2/2<25/48<1.                         (13)
```

## 4. Contradiction and exact scope

The elementary bound `exp(1)<11/4` gives

```text
exp(3)<1331/64<33,
```

so `log(33)>3`. Since `z_*>32`, a first contact at the B182 state would require
more than three fuel units by (1), while (13) supplies less than one. This is
the claimed contradiction.

At launch, the standard cubic enstrophy estimate gives

```text
b(0)=nu^3E'(0)/(gamma E0^3)<=1,
```

and hence `F(0)<=0`. If a forward solution with initial enstrophy `E_ref`
nevertheless reaches the B182 target, the target cannot be its first `F=0`
time. Continuity forces a strictly earlier contact, possibly at `t=0` if the
cubic estimate is saturated there.

The exact verdict is

```text
EXACT_B182_ACCUMULATED_KINETIC_FIRST_CONTACT_EXCLUSION_ONLY
```

The 3D Navier--Stokes Clay problem remains unsolved.
