# B202: instantaneous centered-residual gap

## Result

Let `u` be a nonzero, mean-zero, divergence-free smooth field on the side-`2*pi`
torus.  The pairing below is the physical torus integral, `L=-Delta`, and
`N=P(u cross curl(u))`.  Put

```text
H = ||u||_2^2/2,                 E = (u,Lu)/2,
D = ||Lu||_2^2,                 Q3 = (Lu,L^2u),
S = (Lu,N),                     T = (L^2u,N),
x = D/(2E),                     V = Q3/D-x,
C = 2(T-xS)/D,
n = N-(S/(2E))u,
A_c = (n,Ln)/(DE).
```

Whenever `E>0`, `A_c>0`, and `V>0`, define

```text
rho = C^2/(4 E A_c V).
```

Then `0 <= rho <= 1`.  If `A_c V=0`, the same geometry forces `C=0`; setting
`rho=0` gives a harmless extended convention.

This exact result is not a uniform gap below one.  The checked computation is
only a bounded search for states with `rho` near one.

## Replay dependency closure

The B196 ETDRK2 reconstruction used by the pilot imports `_phi_arrays` from
the B185 genuine-three-dimensional search source.  The typed pilot therefore
locks six direct replay inputs before reconstructing any pinned state: B192
source and pilot, B196 source and pilot, B185 source, and the shared spectral
implementation.  A missing or digest-mismatched input fails before B192/B196
module replay begins.

## Exact residual geometry

Set

```text
w = L^(3/2)u-x L^(1/2)u.
```

Direct expansion gives

```text
||w||_2^2             = D V,
||L^(1/2)n||_2^2      = D E A_c,
(w,L^(1/2)n)          = D C/2.
```

Cauchy--Schwarz therefore gives `C^2 <= 4 E A_c V`.  Orthogonal projection
onto `w` also gives the exact least-squares identity

```text
b_star = C/(2V),
min_b ||L^(1/2)n-bw||_2^2 / ||L^(1/2)n||_2^2 = 1-rho.
```

Thus `rho=1` is exactly `H1` collinearity, not merely a numerical score.

## Equality structure and stretching sign

For `C>0`, equality is equivalent to

```text
n = beta (L-x)u,   beta=C/(2V)>0.
```

Euler energy orthogonality `(u,N)=0` eliminates the component parallel to
`u` and yields

```text
N = beta (L-E/H)u.
```

Pairing with `Lu` gives

```text
S = beta (D-2E^2/H) >= 0,
```

because `(2E)^2 <= (2H)D`.  Equality in this Fourier Cauchy inequality forces
all nonzero modes onto one Stokes shell.  Then `Lu=(E/H)u` and the displayed
nonlinear eigenstate equation gives `N=0`, contradicting `C>0`, `A_c>0`, and
`V>0`.  Hence every positive nondegenerate equality state has `S>0` strictly.
In particular, an `S=0` class such as a planar two-dimensional flow cannot be
such an equality state.  This excludes exact equality in those classes; it
does not produce a quantitative gap uniform over all three-dimensional
states.

There is a second exact equality constraint.  Pointwise cross-product
orthogonality and the Leray projection give `(N,curl(u))=0`.  The eigenstate
equation therefore requires

```text
(Lu,curl(u)) = (E/H) (u,curl(u)).
```

If all nonzero Fourier energy has the same helical sign, write `r=|k|` and use
weights `|u_k|^2`.  The displayed identity becomes

```text
sum r^3 |u_k|^2 / sum r |u_k|^2
  = sum r^2 |u_k|^2 / sum |u_k|^2.
```

The left minus the right is `Cov(r,r^2)/Mean(r)`, which is strictly positive
unless all active modes lie on one shell.  The one-shell case again gives
`N=0`.  Hence a positive nondegenerate equality state cannot be strictly
homochiral; it must use both curl chiralities.  This is another exact
equality-class exclusion, not a quantitative all-state gap.

## Conditional episode toll

Along a smooth unforced NSE trajectory,

```text
(log x)' = C-2 nu V.
```

Assume, conditionally, that `rho <= kappa < 1` at every nondegenerate state of
an upward episode; the degenerate states have `C=0`.  If the episode raises
`x` by a factor `q>1`, put

```text
ell = log q,
Y = nu integral V dt,
J = nu^(-1) integral E A_c dt.
```

The pointwise bound and time Cauchy--Schwarz imply

```text
ell+2Y <= 2 sqrt(kappa Y J).
```

Consequently

```text
J >= (ell+2Y)^2/(4 kappa Y) >= 2 ell/kappa,
```

where the last rational optimization has its minimum at `Y=ell/2`.  This is
an exact implication of a uniform instantaneous gap, not a proof that such a
gap exists.

## Fixed rays and the B201 consequence

For a fixed shape `v` and `u=a v`, `a>0`, one has

```text
E=a^2 e,   C=a c,   V=V(v),   A_c=A_c(v),   rho(av)=rho(v).
```

Thus every positive amplitude is a `rho` maximizer on its ray; there is no
distinguished amplitude.  Replacing `u` by `-u` flips `C` and preserves
`E,V,A_c,rho`.

For an upward orientation `C>0`, choose

```text
a/nu = 4V/C.
```

At that ray point the B201 square is optimally tuned:

```text
(log x)'/nu = 2V,
square residual density/nu = (4V/C)^2 E A_c (1-rho),
square residual density / (log x)' = 2(1-rho)/rho.
```

Therefore an exact positive nondegenerate nonlinear eigenstate can be scaled
so its B201 residual is zero while `(log x)'>0`.  Smooth local evolution would
then make accumulated square residual divided by the positive log rise tend
to zero as the interval shrinks.  This is a conditional obstruction to any
positive episode residual-gap constant.  B202 does **not** certify such an
exact eigenstate; its search only measures how close declared finite Fourier
states come.

## Truth boundary

B202 proves the statewise Cauchy bound, equality structure, strict stretching
corollary, amplitude invariance, tuned-ray formulas, and the conditional toll.
It does not prove a uniform `kappa<1`, construct an exact nondegenerate
eigenstate, refute the B201 episode mechanism, certify any trajectory-history
bound, establish continuation or regularity, or solve the Clay problem.
