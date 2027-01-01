# B186 research record: fixed-shape launch-gap optimizer

## Question

B185 paired each random Fourier shape with one reference-enstrophy ratio
`rho=E0/nu^2`. Before running longer trajectories, can the launch gap be
optimized over every admissible amplitude on each fixed ray without a grid
search?

## Exact calculus

Fix a nonzero oriented shape `w` and write

```text
e=E(w)>0,
s=S(w),
d=D(w)>0,
E(cw)=c^2 e,
E'(cw)=c^3 s-nu c^2 d.
```

Imposing `rho=E(cw)/nu^2` gives `c=nu sqrt(rho/e)`. At launch,
`sigma=log(E/E0)=0`, and therefore

```text
g(rho)=F(0)/C0
      =[s sqrt(rho)-d sqrt(e)]/[gamma e^(3/2) rho^2]-1,

g'(rho)=rho^(-3)/gamma
       *[2d/e-3s sqrt(rho)/(2e^(3/2))].
```

If `s<=0`, then `g` is strictly increasing but remains below `-1`. Its
supremum on the strict interval `0<rho<U` is the unattained boundary limit.

If `s>0`, the unique unconstrained optimizer is

```text
rho_theta=16 e d^2/(9s^2),
c_theta=4nu d/(3s).
```

When `rho_theta<U`, the maximum is attained and

```text
g(rho_theta)=27s^4/(256 gamma e^3 d^3)-1.
```

For `gamma=27/(8pi^4)`, this is `pi^4s^4/(32e^3d^3)-1`.

When `rho_theta>=U`, including equality, `g` is strictly increasing throughout
the admissible interval. There is no maximizing `rho`; only the boundary
supremum as `rho` approaches the excluded endpoint `U`.

The boundary value is generally irrational even for rational input data. B186
does not encode it as an exact rational. Its sign is nevertheless decided
exactly, without radicals. For `s>0`,

```text
sign g(U)=sign{s^2 U-e[d+gamma e U^2]^2}.
```

Thus a negative boundary sign proves `g(rho)<0` for all `0<rho<U`; a positive
sign gives an admissible contact by continuity. Zero at an interior optimizer
is an attained tangential contact. Zero only at the excluded boundary is not a
contact and still gives strict negativity throughout the open interval.

If both orientations of a geometric ray are available, replacing `w` by `-w`
changes `s` to `-s` and leaves `e,d` unchanged. The observational replay
explicitly chooses the orientation with stretching `abs(s)` and negates the
actual Fourier field in the direct diagnostic when needed.

## Exact executable branches

The source builds a self-validating Pydantic certificate from exact `Fraction`
inputs. Its model validator reconstructs the branch, `rho_theta`, endpoint
relation, attainment, exact interior gap, exact boundary sign, strict
negativity, and contact decision from the five primitive inputs.

The focused tests include:

- negative and zero stretching;
- an attained interior optimum;
- strict boundary optima with `rho_theta>U` and negative, zero, and positive
  boundary signs;
- `rho_theta=U`, which is correctly classified as unattained;
- an attained zero interior tangency;
- invariance under
  `(e,s,d)->(a^2e,a^3s,a^2d)`;
- rejection of a forged optimizer branch.

## B185 observational replay

The replay reconstructs all 64 deterministic B185 shapes independently of
their original `rho` assignment, selects the better orientation, and evaluates
the ray optimizer against the exact B184 upper bound

```text
U=6141946279742773657600000000000
  /1531093146204250943738539293717.
```

Branch decisions use exact `Fraction.from_float` values for the recorded
binary64 coefficients. This makes the branch decision exact for those recorded
numbers, not for the underlying mathematical Fourier coefficients. No rigorous
coefficient enclosure is claimed.

Direct launch diagnostics use a binary64 endpoint 16 ULPs below `float(U)`.
The directly recomputed `E0/nu^2` is checked to remain strictly below exact `U`
at both `nu=0.01` and `nu=1`. The normalized launch gap is viscosity invariant
up to the reported floating discrepancy.

Observed results:

```text
candidate rays:                         64
raw positive stretching:               33
strict-upper-boundary branches:         64
interior branches:                       0
best candidate:                         24
best boundary gap estimate:   -12.522875221810313
largest analytic/direct error:  2.1316282072803006e-14
largest cross-viscosity error:  1.4210854715202004e-14
```

Every recorded boundary sign is exactly negative for the binary64 coefficient
tuple. The best unconstrained optimizer is still far beyond `U`; candidate 24
has `rho_theta` approximately `7.31e6`.

## Decision

B186 removes B185's one-`rho`-per-shape confounder at launch. Symbolically, it
proves the exact optimizer theorem for any supplied exact ray coefficients.
Observationally, the recorded binary64 coefficient models for all 64
selected-orientation B185 rays have negative launch gap for every `0<rho<U`,
with a large numerical margin.

This is not a rigorous finite-family Fourier theorem because the computed
coefficients have no interval enclosure. It is also a launch-only result. It
does not evaluate dynamics, trajectory reachability, continuous event ordering,
first contact, continuation, blowup, global regularity, or the Clay problem.

The next falsifiable gate is no longer another amplitude sweep. It is either a
rigorous interval reconstruction of `e,s,d` for the finite B185 shapes or a
higher-bandwidth/concentrated family whose exact optimizer enters `rho<U`.
