# B171 exact restricted-residual certificate

## Result and boundary

This packet gives a directed computer-assisted enclosure of the complete
fixed-slice Fourier residual of `D log Theta` at the exact algebraic rho32
center. At the finest precision it proves

```text
8.274182823705650e-13 <= ||D log Theta(v32)|K||X* <= 8.690659932494512e-13.
```

Here `X=dot H2`, `K` is the kernel of the four fixed coordinate evaluations
listed below, and every quadratic output of the strict rho16 source is
included. The upper endpoint is less than `10^-12`.

This proves one finite residual bound only. It does **not** prove coercivity of
the Hessian, existence of a nearby stationary root, local or global
maximality, a sharp constant, any Navier--Stokes trajectory property, global
regularity, or the Clay problem.

## Exact center and support

Parse every JSON number in the canonical rho32 parameter artifact as its exact
binary64 dyadic. For the canonical representative set `Sigma_32`, write its
four real coordinates as `q_(k,j)`. Use

```text
b1 = cross(e_a,k)/sqrt(|k|^2-k_a^2),
b2 = (e_a |k|^2-k k_a)/sqrt(|k|^2(|k|^2-k_a^2)),
```

where `a` is the first coordinate minimizing `|k_a|`, and put

```text
c_k = (q_(k,0)+i q_(k,1)) b1 + (q_(k,2)+i q_(k,3)) b2,
c_-k = conjugate(c_k).
```

Exact parsing verifies that all rho32 coordinates outside `|k|<16` vanish.
Thus the source has 8,535 representatives and 17,070 signed modes. Direct
integer pair enumeration gives

```text
candidate ordered pairs                 291,384,900
nonzero accepted ordered pairs          291,367,830
active direct-stretching triples         136,561,830
pair-closure representatives                 66,606
pair-closure signed modes                   133,212
complete real residual coordinates          266,424
fixed-slice real residual coordinates       266,420
rho32 coordinates outside the closure         7,692
maximum pair multiplicity at one rep          32,552.
```

Every declared closure mode is hit and every accepted pair maps to the
declared closure. No FFT supplies a proof input.

The raw scale-invariant quadratic ledgers are

```text
Q = sum_(k in Sigma_16),j q_(k,j)^2,
E = sum_(k in Sigma_16) |k|^2 sum_j q_(k,j)^2,
A = 2 sum_(k in Sigma_16) |k|^4 sum_j q_(k,j)^2.
```

They are accumulated as exact `Fraction` values in the certificate. Their
decimal oracles are `Q about 1.0000000000000002`,
`E about 1.1947897158271599`, and `A about 3.3329322594563298`.

## Direct first variation

Let `omega_k=i k cross c_k` and `z_k=|k|^2 c_k`. The raw cubic stretching is

```text
T = Re sum_(p+l=k; p,l,k in H) |k|^2 conjugate(c_k)
      . (c_p cross omega_l),
H = {k in Z^3\{0}: |k|<16}.
```

The projector convention is `N(v)=P(v cross curl(v))`. If `h` is
divergence-free, differentiating the cubic and moving `curl` by periodic
integration by parts gives the `L2` covector

```text
F_m = sum_(p+l=m) [
        |m|^2 (c_p cross omega_l)
      + omega_p cross z_l
      + i m cross (z_p cross c_l)
      ].
```

The second term follows from
`z.(h cross omega)=h.(omega cross z)`; the third follows from
`z.(v cross curl h)=h.curl(z cross v)`. The outer Leray projector may be
removed only after pairing with the exactly transverse `b1,b2` basis. It is
not discarded inside the vector identity.

For direct evaluation, use the vector triple-product reduction

```text
a = c_p.c_l,       b = c_p.l,       d = p.c_l,       m=p+l,

F_pair = i [
    a (|m|^2 l-|l|^2 p)
  + (|l|^2+|p|^2) c_p d
  - (|m|^2+|p|^2) c_l b
].
```

For one canonical mode, Hermitian differentiation gives

```text
T_(m,0) = 2 Re(b1.F_m),       T_(m,1) = 2 Im(b1.F_m),
T_(m,2) = 2 Re(b2.F_m),       T_(m,3) = 2 Im(b2.F_m).
```

The implementation enumerates both signed outputs and folds the negative row
into its canonical positive row. Its accumulator is therefore already
`F_m+conjugate(F_-m)=2F_m`; it does not apply another factor two on output.
The Euler audit caught this exact implementation hazard during development.

## Cancellation-safe `X*` norm

Algebraic normalization and the torus volume cancel from `log Theta`:

```text
log Theta = 4 log|T|-3 log E-3 log A+constant.
```

Hence the raw coordinate gradient is

```text
G_i = 4 T_i/T - 6 |m|^2 q_i/E - 12 |m|^4 q_i/A.
```

The factor `12`, not `6`, is forced by the leading factor two in `A`.
With normalized coordinates

```text
p_i=q_i/sqrt(Q),
x_i=sqrt(2)|m|^2 p_i,
```

form the cancellation-safe numerator

```text
U_i = 4 E A T_i-q_i T(6|m|^2 A+12|m|^4 E).
```

Then the exact restricted norm identity is

```text
delta_K^2 = Q/[2 T^2 E^2 A^2]
            sum_(i not in J) U_i^2/|m_i|^4.
```

The slice `J` is defined semantically by

```text
((0,0,1), component 0),
((0,1,0), component 2),
((1,0,0), component 1),
((1,0,0), component 0).
```

Their rho32 array indices are `[0,250,12817,12816]`. Reusing the rho12
indices `[0,90,1745,1744]` on the rho32 container removes different rows and
is forbidden.

## Directed arithmetic

For `P=96,112,128`, the Python preparer encloses every algebraic transverse
basis by 280 exact rational bisections, combines it with the dyadic `q`, and
rounds outward to scale `2^P`. Endpoints are additionally rounded outward to
at most 113 significant binary bits, so their decimal integers and the
subsequent power-of-two scaling are exactly representable in IEEE binary128.

The C++ driver uses 32 static OpenMP partitions. It evaluates all ordered
pairs directly in binary128, writes full derivative midpoint tables, and
performs no FFT. The proof does not treat those midpoints as exact. Let `M`
bound every coefficient midpoint component, `R` its radius, and `C=M+R`.
The mode bounds `|p|,|l|<16`, `|m|<32` and the displayed reduced identity give
the rational component majorants

```text
|F_pair| <= 182250 C^2,
input-radius(F_pair) <= 364500 M R+182250 R^2,
|T_pair| <= 648000 C^3,
input-radius(T_pair) <= 648000(C^3-M^3).
```

The reduced covector pair uses at most 108 binary128 operations and the direct
`T` pair at most 100. With unit roundoff `u=2^-113`, both are covered by the
larger 128-operation allowance `2^-104`; a transverse projection uses at
most 20 operations and is covered by `2^-108`. Sequential accumulation uses
the standard exact rational bound

```text
gamma_n = n u/(1-n u).
```

It uses the observed exact maximum pair multiplicity for each Fourier row and
the exact maximum per-thread direct-triple count. The Python verifier
reconstructs these error budgets as rational numbers, encloses every
`T_i`, assembles every `U_i` as a rational interval, and performs the final
266,420-term weighted sum in exact `Fraction` arithmetic.

This argument assumes the recorded GCC/libquadmath environment implements
ordinary round-to-nearest IEEE binary128 semantics and that the reviewed
finite driver matches its source. It does not assume an empirical FFT error
allowance. Release replays are byte-deterministic for derivative tables;
wall-clock fields are observations excluded from the mathematical digest.

## Precision ladder and audits

The three independent enclosures are

```text
P96   [8.246610439299246e-13, 8.725075643405317e-13]
P112  [8.274182452221384e-13, 8.690660388996138e-13]
P128  [8.274182823705650e-13, 8.690659932494512e-13].
```

All 266,424 P112 derivative intervals are contained in their P96 intervals,
and every P128 interval is contained in its P112 interval. The two residual
interval inclusions also hold.

At P128,

```text
T in [0.67465228590089898, 0.67465228590091020],
sum_i q_i T_i-3T in [-1.683e-14,1.683e-14],
translation-x defect in [-6.401e-20,6.401e-20],
translation-y defect in [-6.213e-20,6.213e-20],
translation-z defect in [-6.217e-20,6.217e-20].
```

Thus the amplitude Euler identity and all three translation Ward identities
are consistent with zero under the same directed enclosures. These audits
check sign, Hermitian multiplicity, and the direct-`T`/first-variation link;
they do not establish a Hessian theorem.

## Conclusion

The B170 missing gate is closed at the finite residual level:

```text
||D log Theta(v32)|K||X* < 10^-12.
```

The next proof obligation is still the directed fixed-slice Hessian,
low--collar coupling, tail coercivity, and radii argument. The present bound
cannot be promoted by itself into a stationary-point or Navier--Stokes
regularity claim.
