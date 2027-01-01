# A fixed-center sixth-order Gamma passage

## Result and boundary

Use the B46 parameters `lambda=20`, `rho=61`, `L=2197`, and `q=4L`, and add the
Hermitian transverse shear with fixed amplitude `A=1` at `+-(0,0,1)`. The preceding
fixed-center theorem proves that this datum is more than `10^-7` of its own physical
`H^2` scale from every planar Fourier-support subspace and has 40 nonzero mixed
interactions. No infinitesimal B53 transfer radius enters this construction.

The theorem in this file proves that the unique strong solution from this datum exists
through scaled time

```text
S=19/20000000000=9.5e-10
```

and obeys the exact interval statements

```text
s=1/2000000000:
    4.3761e42 < H_gamma < 4.3808e42,

s=13/16000000000:
   -2.3088e40 < H_gamma < -1.8467e40,

1/2000000000 <= s <= 13/16000000000:
    X > 3.4677e19,
    T > 1.0467e8.
```

The committed rational certificate contains the unreduced exact endpoints, not these
decimal displays. It also proves a positive bridge for `P`, `G`, and
`P2=q^2X-P`. Thus `Gamma=P G/(X^2 T)` is continuous, is greater than one at the
left point, is strictly between zero and one at the right point, and crosses one at
least once in the open bridge. There is no uniqueness, monotonicity, or first-crossing
claim.

This is a short-time, fixed-center diagnostic theorem and its quantitative open-ball
corollary. It is no P1 estimate, no persistence theorem, no arbitrary-data continuation
theorem, no blowup theorem, and no global regularity theorem. It does not solve the
Clay problem.

## Complete mixed Taylor center

Normalize physical velocity and time by

```text
v=u/L,                 s=L^2 t,
H=-Delta/L^2,          B=I+H,
Q(a,b)=-(1/L)P(a dot grad b).
```

Then `v_s=-Hv+Q(v,v)`. Define the ordinary polynomial

```text
p6(s)=sum_(j=0)^6 c_j s^j,
c_j=u^(j)(0)/(L^(2j+1) j!).
```

The exact recurrence is

```text
(d+1)c_(d+1)=-Hc_d+sum_(i+j=d)Q(c_i,c_j),    0<=d<=5.
```

Every full three-dimensional convolution is retained. The exact support counts are

```text
22, 154, 970, 4912, 20246, 70040, 209004.
```

The generator records a canonical SHA-256 digest of every complete rational field.
The default test reconstructs the first four fields independently; the explicit full
replay rebuilds all seven with up to 32 forked workers and byte-compares the complete
scalar artifact. Worker count is excluded from the mathematical fingerprint, and exact
collision merges are regression-tested at one, two, and four workers.

## Rational moment oracle and residual

For a coefficient field define

```text
M_(j,r)=sum_k (1+|k|_1/L)^r |(c_j)_k|_box.
```

Each nonnegative summand is rounded upward separately to the rational grid `10^-40`.
This termwise upward rounding is an explicit conservative inflation, not floating-point
arithmetic. All subsequent operations are exact rational operations.

The residual

```text
r6=p6_s+Hp6-Q(p6,p6)
```

vanishes fieldwise through degree five. With `w(k)=1+|k|_1/L`, the box norm of the
Leray projector is less than three and

```text
||B Q(c_i,c_j)||_2 <= 3 M_(i,2) M_(j,3).
```

Consequently, for degrees `6<=d<=12`,

```text
K_d=
  1_(d=6) M_(6,4)
  +3 sum_(i+j=d) M_(i,2)M_(j,3)
```

is a rational upper bound for the residual coefficient. The promoted run gives

```text
C_mix[p6] < 100891,
(C_mix+1/4)S < 0.0001,
integral_0^S ||Br6|| ds < 1.346e-36.
```

Let `e=v-p6`, `Y=||Be||_2`, and `Z=||H^(1/2)Be||_2`. The fixed-center commutator theorem and
the quadratic self-error estimate give, while `Y<1/5825830`,

```text
(1/2)(Y^2)'+(7/8)Z^2
 <=(C_mix[p6]+1/4)Y^2+||Br6||Y.
```

Regularizing `Y` at zero before division and then using
`exp(aS)<=1/(1-aS)` proves

```text
sup_[0,S] Y < 1.346e-36,
sup_[0,S] ||u-Lp6||_(R_L) < 2.957e-33.
```

This is about 0.75 percent of the deliberately conservative physical radius `2^-101`.

For Galerkin cutoffs containing `supp(p6)`, the projected residual is `-P_N r6`, which can
only decrease its norm. Output projections drop from the
divergence-free energy pairing. The uniform `L^infinity_s H^2` and `L^2_s H^3` bounds,
Fatou lower semicontinuity, local `H^2` uniqueness, and the `H^2` continuation alternative
pass the estimate to the actual strong solution through `S`.

## Primitive and product enclosures

The exact low-degree primitive series are reconstructed through degree six. The omitted
quadratic degrees 7 through 12 obey

```text
|E_d| <=(L^2/2) sum_(i+j=d) M_(i,0)M_(j,0),
|X_d| <= L^4    sum_(i+j=d) M_(i,2)M_(j,0),
|P_d| <= L^6    sum_(i+j=d) M_(i,2)M_(j,2).
```

For the omitted cubic degrees 7 through 18,

```text
|T_d| <=3L^6 sum_(i+a+b=d)M_(i,2)M_(a,2)M_(b,3),
|F_d| <=3L^4 sum_(i+a+b=d)M_(i,2)M_(a,2)M_(b,3).
```

The stronger weights in the flux line are intentionally conservative. The degree-six
nonlinear contraction contains all ordered triples: the ordinary recurrence supplies
the test degrees at least one, and a separate sparse target pairing supplies exactly the
missing test-degree-zero term. Independent randomized exact comparisons against a direct
degree-six convolution found no mismatch.

The actual-state radius is transferred to all five primitives using

```text
r2=2UY+Y^2,
r3=3U^2Y+3UY^2+Y^3,

dE=r2/2,                 dX=L^2 r2,
dP=L^4 r2,               dT=L^3(582583)r3,
dF=L(582583)r3.
```

Exact interval products then reconstruct

```text
G=2TE-FX,
H_gamma=PG-X^2T,
P2=q^2X-P.
```

The verifier fails closed on every nonpositive Gronwall denominator, negative error
radius, reversed interval, endpoint sign failure, or loss of the positive bridge.

## Quantitative open ball

Write the actual center orbit as `v=p6+e0`, with `||Be0||<=epsilon` given by the tail
certificate, and let `d=w-v`, `R=||Bd||`, `Z=||H^(1/2)Bd||`. Set

```text
beta=C_N epsilon,
C_N=5*582583/2.
```

Separating the finite center from its tiny tail gives

```text
(1/2)(R^2)'+(1-beta)Z^2
 <=(C_mix+2beta)R^2+C_N R^2 sqrt(R^2+Z^2).
```

For a physical target `eta`, put `r=eta/L` and `theta=C_N r`. If
`theta<2(1-beta)`, the bootstrap `R<=r` yields

```text
R(s)<=R(0)/(1-aS),
a=C_mix+2beta+theta.
```

Throughout this corollary, a datum means a real mean-zero divergence-free `H^2` datum, and the
ball is relative to that phase space in the physical `R_L` norm. The sufficient initial ball is

```text
R_L(u_0-u_*) < eta(1-aS)
```

Every solution launched from an admissible datum in this ball stays within `eta` of the
fixed-center orbit through the whole window. The certificate
searches dyadic targets from largest to smallest, requires the preceding dyadic target
to fail, and records the largest one preserving both endpoint signs and the complete
positive bridge. The exact result is

```text
eta=2^-106,
aS<9.585e-5,
eta(1-aS)>1.2324e-32.
```

The preceding target `2^-105` fails the diagnostic ledger. The initial radius is also less
than one, while the exact squared physical distance of the center from the union of planar
support subspaces is

```text
46596189552200/23298085122481 > 2.
```

Hence every admissible initial datum in the certified open ball has positive distance from every
planar Fourier-support subspace.

The paired Galerkin proof uses the uniform base-tail certificate, the positive remaining
dissipation coefficient, and the same compactness and continuation argument as above.
It proves existence and trajectory closeness only through this short interval.

## Reproduction

Fast semantic replay:

```bash
uv run pytest -q tests/test_b46_fixed_center_p6_passage.py
```

Full 32-core exact replay and byte comparison:

```bash
uv run python tests/b46_fixed_center_p6_generator.py
```

Canonical artifact:

```text
proofs/b46-fixed-center-p6-certificate.json
```
