# B190 centered product envelope and strict small-data continuation

## Result and scope

Let `u` be a smooth, real, mean-zero, divergence-free solution of the
unforced three-dimensional Navier--Stokes equations on the periodic cube of
side `2*pi`, with viscosity `nu>0`. Define

```text
H=(1/2)||u||_2^2,
E=(1/2)||curl u||_2^2=(1/2)||grad u||_2^2,
D=||Delta u||_2^2,
S=integral (u dot grad)u dot Delta u,
gamma=27/(8*pi^4),
theta=nu^3 E'/(gamma E^3).
```

If `E(0)=0` or `H(0)=0`, mean-zero Poincare implies `u(0)=0`; uniqueness
gives the identically zero solution, which is already global. All divisions
below concern the remaining case `E(0)>0` and `H(0)>0`.

For every nonzero smooth state, B190 proves an exact optimized upper
envelope for `theta` depending only on

```text
p=E H/nu^4.
```

It follows that

```text
E(0)H(0)<pi^4 nu^4
```

is a strict global smooth-continuation region. The equality endpoint is not
claimed. At high product the optimized envelope returns to one, so this
method gives no all-data continuation theorem.

## 1. The centered constant-bearing estimate

Put `N=P(u cross curl u)=-P((u dot grad)u)`, where `P` is the Leray
projector. Energy cancellation gives `(u,N)=0`. With

```text
alpha=E/H,
A=(-Delta-alpha)u,
x=D/(2E),
```

we therefore have

```text
S=(A,N),
||A||_2^2=D-2E^2/H=D(1-alpha/x).                (1)
```

The second identity is exact. Fourier Cauchy--Schwarz gives `alpha<=x`,
and mean-zero Poincare gives `alpha>=1`.

The constant-bearing input is Lu and Doering, *Limits on enstrophy growth
for solutions of the three-dimensional Navier--Stokes equations*, Indiana
University Mathematics Journal 57 (2008), Appendix A. Their (A.7) gives

```text
||u||_infinity <=(sqrt(2)/pi)||grad u||_2^(1/2)||Delta u||_2^(1/2),
                                                               (2)
```

and their (A.14) obtains the cubic constant by the same `L_infinity` route.
The inequality is scale invariant under exact transfer from their unit
torus to the side-`2*pi` torus.

The primary-source bytes are not vendored in this packet, so this published
constant is an explicit external analytic input rather than a locally
byte-replayed theorem.

There is no hidden component factor in (2). At a fixed point `x0`, choose
the constant unit vector `e` parallel to `u(x0)` and apply the scalar
inequality to the mean-zero scalar `e dot u`. Then take the supremum over
`x0`.

Since the Leray projector is an `L2` contraction,

```text
||N||_2 <= ||(u dot grad)u||_2
        <= ||u||_infinity ||grad u||_2.
```

Combining this with (1)--(2) gives

```text
|S| <=(2^(5/4)/pi)E^(3/4)D^(3/4)sqrt(1-alpha/x).        (3)
```

Thus, for the usual normalized stretching ratio

```text
Lambda=|S|/[(2^(5/4)/pi)E^(3/4)D^(3/4)],
```

we have the exact deficit

```text
Lambda^2<=1-alpha/x.                                    (4)
```

This derivation uses the actual constant-bearing `L_infinity` proof. It
does not assume that an unrelated Gagliardo--Nirenberg constant factors
through `N`.

## 2. Exact optimization at fixed product

Define

```text
rho=E/nu^2,
X=81 rho^2/(16 pi^4),
delta=alpha/X=16 pi^4/(81p),
q=x/X.
```

The constraint `x>=alpha` is exactly `q>=delta`. Substitution of (3) into
`E'=S-nu D`, followed by division by `gamma E^3/nu^3`, yields

```text
theta <= Phi_delta(q)
       :=4 q^(1/4)sqrt(q-delta)-3q,       q>=delta.      (5)
```

This is an exact optimization of the analytic estimate, not an
attainability statement for NSE fields.

The derivative tends to `+infinity` at `q=delta` and to `-3` as
`q` tends to infinity. At a stationary point put

```text
y=1-delta/q in (0,1).
```

The stationary equation becomes

```text
delta=((y+2)^4(1-y))/(81y^2).                            (6)
```

Its logarithmic derivative is

```text
-(3y^2-4y+4)/[y(y+2)(1-y)]<0,                           (7)
```

because the quadratic numerator has negative discriminant and positive
leading coefficient. The right side of (6) decreases from infinity to
zero. Hence there is exactly one stationary point, and it is the global
maximum.

At that point,

```text
q_*=(y+2)^4/(81y^2),
M(p):=sup Phi_delta=(y+2)^3(3y-2)/(27y^2),               (8)
p=16pi^4 y^2/[(y+2)^4(1-y)].                            (9)
```

Equations (6), (8), and (9) are the exact statewise product envelope.

## 3. Positive-contact and no-growth threshold

Equation (8) changes sign at `y=2/3`. Direct substitution into (6) and
(9) gives

```text
delta=1024/2187,
p=27pi^4/64,
M=0.
```

Consequently

```text
p<=27pi^4/64  implies  E'<=0.                            (10)
```

Since `alpha>=1`, `p=rho^2/alpha<=rho^2`. Therefore every state with

```text
rho<=3sqrt(3)pi^2/8
```

has `theta<=0`. A canonical contact at nonnegative logarithmic height has
`theta=(1+sigma)exp(-sigma)>0`, so no such contact can occur below this
explicit statewise threshold.

## 4. Kinetic coupling and strict continuation region

Use kinetic energy as a clock:

```text
tau=-(1/2)log(H/H(0)),
tau'=nu alpha>0.
```

Differentiating `p=EH/nu^4` and using `H'=-2nu E` gives the exact identity

```text
dp/dtau=p(gamma p theta-2).                              (11)
```

Combining (11) with `theta<=M(p)` gives

```text
dp/dtau<=p B(p),
B(p)=gamma p M(p)-2.                                    (12)
```

Using (8)--(9), all transcendental constants cancel:

```text
gamma p M(p)=2(3y-2)/[(y+2)(1-y)],
sign B(p)=sign(y^2+4y-4).                               (13)
```

The unique root in `(0,1)` is

```text
y0=2(sqrt(2)-1).
```

Here `y0^2=4(1-y0)` and `(y0+2)^4=64`, so (9) gives

```text
p(y0)=pi^4,
M(pi^4)=16/27,
gamma pi^4 M(pi^4)=2.                                  (14)
```

Thus `p<=pi^4` is forward invariant: at every possible first approach to
its upper boundary, (12) gives `dp/dtau<=0`. The product is strictly driven
downward by (12) while `p<pi^4` and `p>27pi^4/64`.

Assume `p(0)<pi^4`. On the compact product interval from `p(0)` down to
`27pi^4/64`, the continuous function `B` is bounded strictly below zero.
Comparison in `tau` therefore assigns a finite clock value by which entry
into (10) must occur, provided that clock value is reached. There are three
possibilities. If the solution already exists for all physical time, the
continuation conclusion is done. If it reaches the finite clock value, it
enters (10). If instead a finite maximal smooth interval ends earlier, then
`tau` is bounded, `H=H(0)exp(-2tau)` remains bounded away from zero, and

```text
E=nu^4 p/H
```

remains bounded because forward invariance gives `p<=p(0)`, contradicting
the standard strong-solution continuation criterion. After entry into
(10), `E` is nonincreasing, hence `p=EH/nu^4` is nonincreasing and the
no-growth region is itself forward invariant. Therefore the solution
continues globally.

This argument is strict. It does not cover `p(0)=pi^4`.

## 5. Sealed B187 corollary

B190 verifies the sealed B187 summary and certificate. B187 proves that
every assumed smooth B182 preimage must encounter a portal with
`0<=sigma<1/3` and `theta>19/20`. Its exact bounds give

```text
rho_portal < (1003/250)(67/48)=67201/12000.
```

Using B187's exact `pi>157/50`,

```text
(67201/12000)^2
 < (27/64)(157/50)^4
 < 27pi^4/64.
```

The exact first gap is

```text
17370463909/1800000000>0.
```

Since `p<=rho^2`, (10) gives `theta<=0` at the required portal, a
contradiction. Thus the assumed smooth B182 preimage is excluded. B190
does not construct any trajectory or exclude unrelated contact pairs.

## 6. High-product boundary of the method

As `p` tends to infinity, (6) forces

```text
delta->0,
y->1,
q_*->1,
M(p)->1.
```

For fixed `alpha` and `rho->infinity`, `X->infinity`, so the optimizing
`x_*=Xq_*` tends to infinity and the centered loss
`sqrt(1-alpha/x_*)` tends to one. Moreover `B(p)>0` for `p>pi^4` and
`B(p)` is asymptotic to `gamma p-2`.

Therefore the optimized centered envelope and the direct scalar `p`
comparison have no uniform all-data deficit. The comparison law admits the same
large-product superlinear upper envelope as the original cubic estimate.
This is a no-go for this proof mechanism, not a construction of
saturating NSE fields or a blowup solution.

## Truth boundary

B190 proves:

- the exact optimized centered product envelope (5)--(9);
- exclusion of positive canonical contacts below the explicit statewise
  threshold;
- global continuation for the strict small-data class
  `E(0)H(0)<pi^4 nu^4`; and
- exclusion of the assumed smooth B182 preimage as a sealed B187
  corollary.

It does not cover the equality endpoint, unrestricted data, all canonical
contacts, or attainability of the high-product envelope. It proves no NSE
blowup and does not solve the three-dimensional Navier--Stokes Clay
problem.
