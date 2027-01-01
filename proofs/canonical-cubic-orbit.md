# The canonical cubic orbit at bandwidth one

## Scope

This note proves an exact stationary point of the logarithmic cubic-saturation functional when
the allowed variations have coordinate bandwidth one. The field belongs to a two-amplitude
cyclic family, but stationarity is checked against all 52 real bandwidth-one directions, not only
against the two displayed amplitudes. The same calculation gives a strictly positive exact
bandwidth-two residual, so this is not a full-space stationary field.

The association of 127 floating-point campaign endpoints with the orbit below is E1 numerical
evidence. It does not prove uniqueness among all bandwidth-one fields, a global bandwidth-one
maximum, or convergence of arbitrary starts. This note does not prove global regularity, does not
claim a new continuum extremizer, and does not solve the Clay Millennium problem.

Work on the cube of side length `2 pi`, with `V=(2 pi)^3`. Fourier coefficients use the
orthonormal convention of the repository. All fields are real, mean-zero, and divergence-free.

## The cyclic field

For positive `a,b`, define

```text
u_(a,b)(x,y,z) = V^(-1/2) (
    2a cos(y) + 4b sin(y) cos(z),
    2a cos(z) + 4b cos(x) sin(z),
    2a cos(x) + 4b sin(x) cos(y)
).
```

Equivalently, with `e1,e2,e3` the coordinate vectors, its positive representative Fourier
coefficients are

```text
c_(1,0,0) = a e3,     c_(0,1,0) = a e1,     c_(0,0,1) = a e2,

c_(0,1,-1) = -i b e1,    c_(0,1,1) = -i b e1,
c_(1,-1,0) = -i b e3,    c_(1,1,0) = -i b e3,
c_(1,0,-1) =  i b e2,    c_(1,0,1) = -i b e2.
```

The negative coefficients are the Hermitian conjugates. Thus the exact signed support has 18
modes: three axial pairs and six face-diagonal pairs. No body diagonal is present. The axial
modes already span the integer lattice, so the field is genuinely rank three.

Signed coordinate rotations and translations act on coefficients by

```text
c_k -> exp(i k dot tau) R c_(R^T k),
R in SO(3,Z), tau in T^3.
```

Kinetic energy, the three ray invariants below, `Theta`, and the complete quotient residual are
constant on this cubic orbit.

## Exact invariants

Set

```text
K = (1/2)||u||_L2^2,
E = (1/2)||curl u||_L2^2,
S = (curl u, curl N(u))_L2,
D = (u,Lambda u)_E,
Lambda = -Delta.
```

Exact sparse convolution gives

```text
K = 3a^2 + 6b^2,
E = 3a^2 + 12b^2,
S = 12a^2 b/sqrt(V),
D = 6a^2 + 48b^2.                                      (1)
```

For example, the only cubic terms surviving the zero-mode extraction in `S` contain two axial
coefficients and one face-diagonal coefficient. Summing their signed permutations gives the
coefficient `12` in (1). The test-local oracle independently constructs every signed Hermitian
coefficient, forms `curl u`, convolves `u cross curl u`, takes its curl, and extracts the exact
zero-mode pairing. Its arithmetic consists only of `Fraction` coefficients and formal powers of
`a,b`; it does not import the production spectral implementation.

## Unique positive optimum in the two-amplitude family

The published cubic coefficient is `gamma=27/(8 pi^4)`, so fixed-ray saturation is

```text
Theta = 27 S^4/(256 gamma E^3 D^3)
      = pi^4 S^4/(32 E^3 D^3).                            (2)
```

Normalize by `K=1` and put `r=a/b>0`. Differentiating (2), using (1), gives

```text
d/dr log Theta
  = 8/r - 6r/(r^2+4) - 6r/(r^2+8)
  = -4(r^4-6r^2-64)/(r(r^2+4)(r^2+8)).                   (3)
```

The only positive critical ratio therefore satisfies

```text
r^4-6r^2-64=0,
r^2=3+sqrt(73).                                           (4)
```

The derivative in (3) is positive below this root and negative above it. Moreover `Theta` tends
to zero at both positive-ratio boundaries. Hence (4) is the unique positive maximum inside this
two-amplitude family. Solving (4) together with `3a^2+6b^2=1` gives

```text
a^2=(29-sqrt(73))/72,
b^2=(sqrt(73)-5)/144.                                    (5)
```

At (5),

```text
E = (19+sqrt(73))/24,
D = (3+sqrt(73))/4,
log Theta = -16.00993328460008... .                       (6)
```

The decimal in (6) is only a display of the exact expression obtained by substituting (1) and
(5) into (2).

## Exact bandwidth-one stationarity

For any real Hermitian divergence-free variation `h`, clear the positive denominators in the
first variation of (2) and define

```text
L_u[h] = 4 DS_u[h] E D - 3 DE_u[h] S D - 3 DD_u[h] S E.  (7)
```

Then `D log Theta(u)[h]=0` exactly when `L_u[h]=0`. For every positive representative mode `k`
in the bandwidth-one cube, choose the integer transverse vectors

```text
v_k = e_j cross k,
w_k = k cross v_k,
```

where `e_j` is a coordinate axis with minimal `|k_j|`. The four Hermitian variations with
positive coefficient `v_k`, `i v_k`, `w_k`, and `i w_k` span the real divergence-free coefficient
space at `+-k`. Thirteen representatives therefore give all 52 real bandwidth-one directions.

The independent sparse oracle differentiates the complete cubic convolution in `S`, rather than
differentiating a reduced formula. It also differentiates the exact quadratic Fourier sums for
`E` and `D`. Each value of (7) is a polynomial in `a,b` with rational coefficients. Separating the
four parity classes of powers of `a,b` and substituting (5) reduces every coefficient to zero in
`Q(sqrt(73))`. Consequently

```text
D log Theta(u_(a,b))[h] = 0
```

for every bandwidth-one variation `h` at the amplitudes (5). This is full stationarity in the
52-dimensional bandwidth-one family, not just stationarity of the two-amplitude slice.

## Exact bandwidth-two obstruction

The enstrophy metric assigns squared weight `2|k|^2` to each real transverse coefficient at a
positive representative `k`. On modes outside bandwidth one, amplitude and translation gauge
vectors vanish, so raw and quotient residuals agree. Applying the four integer transverse
variations above and their exact Gram factors leaves 24 nonzero bandwidth-two representatives.

They form the following cubic classes:

```text
6 modes of type (0,1,2): squared residual (87+3sqrt(73))/80,
6 modes of type (0,1,2): squared residual (29+sqrt(73))/1200,
12 modes of type (1,1,2): squared residual (-7+13sqrt(73))/432.
```

The other 25 outer representatives vanish exactly. Summing the 24 nonzero contributions gives

```text
rho_B2^2 = (1457+133sqrt(73))/225 > 0,                    (8)
rho_B2   = 3.394997953281813... .
```

Thus the exact bandwidth-one critical orbit fails the next complete first-variation test by a
large explicit margin. It cannot be promoted to full Fourier-space stationarity.

## Numerical identification boundary

The external 128-start campaign placed all 126 random endpoints and the known rank-three endpoint
within roughly `10^-8` in coefficient norm of rotations and translations of (5); the known
heterochiral endpoint remained separate. Their repeated `log Theta` and residual values agree
with (6) and (8). This 127-endpoint orbit identification is E1 numerical evidence, not part of the
exact theorem.

In particular, the calculation does not establish that every optimizer converges to this orbit,
does not exclude other bandwidth-one critical points, and does not make a finite-bandwidth result
a continuum regularity theorem.
