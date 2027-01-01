# B235 Python design: separated-cutoff near-null residual scout

## Objective

B235 converts B234's cutoff-sensitive singular values into the residual of the
actual finite near-null vector. It remains binary64 reconnaissance. The report
must distinguish:

1. the exact interior Schur identity;
2. the directly summed exterior residual inside a declared padded box;
3. the unresolved analytic tail beyond the FFT grid;
4. the exact reflection block carrying the candidate;
5. every missing interval, infinite-sequence, kernel, source, root, trajectory,
   regularity, and Clay conclusion.

## Canonical configuration

```text
heat_time=1/100,
delta=1/100,
beta=delta^4,
lambda=5/2,
vertical_grid=4096,
horizontal_padding=3,
fixed_Nz=64 with Ny=5,6,7,8,9,
fixed_Ny=9 with Nz=32,40,48,56,64.
```

The shared `(9,64)` cutoff is computed once. B235 omits B234's full-matrix and
high-block SVDs. It needs one dense high-block solve with eight right-hand
sides and one eight-dimensional Feshbach SVD per cutoff. This preserves the
candidate while removing two unnecessary cubic factorizations.

## Exact finite identity

Let `P` be B233's eight low modes, `R_N` the remaining modes in the declared
rectangle, and

```text
B_N=R_N L R_N,
Z_N=B_N^(-1) R_N L P,
F_N=P L P-P L R_N Z_N.
```

For a unit smallest right singular vector `x_N` of `F_N`, embed

```text
u_N=x_N-Z_N x_N.
```

Then, up to the recorded binary64 solve residual,

```text
P L u_N=F_N x_N,
R_N L u_N=0.
```

The candidate is normalized only after its high response is included. The
reported interior and FFT-resolved exterior terms use this full candidate
norm.

## Padded exterior residual

The adjoint transport coefficient from `(n,m)` to `(n+p,m+j)` is

```text
-i(m-n*j/p) qhat_(p,j),  p=+-1,+-2,+-3.
```

Diffusion is diagonal and produces no exterior output. Horizontal bandwidth
three implies that only `Ny+1`, `Ny+2`, and `Ny+3` can occur outside the
rectangle. B235 evaluates every exterior output with

```text
|output_y|<=Ny+3,
the complete signed 4096-point FFT frequency grid.
```

The disjoint reported pieces are:

- horizontal exterior: `|output_y|>Ny`;
- vertical collar: `|output_y|<=Ny` and `|output_z|>Nz`.

The convolution is vectorized in the vertical frequency. The exterior
operator residual is also evaluated for all eight response columns, because
B233's invertibility gate needs an operator norm rather than one candidate
direction.

## Reflection blocks

The exact involution is

```text
J_y e_(n,m)=e_(-n,m).
```

The low space has a five-dimensional even basis and a three-dimensional odd
basis. Every row reports:

- smallest singular values of the full, even, and odd Feshbach blocks;
- normalized Feshbach commutator and off-block defects;
- the selected parity and its second-to-smallest singular-value gap;
- reflection defects of the selected low and high candidate vectors.

No conclusion is inferred from the arbitrary phase of a singular vector.

## Boundary models

- `B235Configuration` freezes the profile, grid, padding, and both separated
  sweeps.
- `CutoffResult` records the exact cutoff identity diagnostics, reflection
  split, candidate normalization, full-grid FFT-resolved residual pieces,
  Nyquist-edge energy, the eight-column graph exterior norm, the FFT-resolved
  cross norm `||K||`, and B233's resulting binary64 defect proxy.
- `TruthBoundary` fixes binary64 use and every proof promotion.
- `B235SeparatedNearNullResidualReport` is strict, frozen, digest-bearing, and has
  verdict `RECONNAISSANCE_ONLY`.

Complex vectors are not emitted as untyped JSON. The phase-canonical low and
high coefficients use strict `FourierCoefficient` models.

## Behavior matrix

| Case | Expected result |
|---|---|
| canonical separated sweeps | one row per unique cutoff |
| shared `(9,64)` | identical row in both sweep views |
| transport sign mutation | dense padded-action comparison fails |
| candidate tail uses `+Z_Nx` | interior high residual test fails |
| Schur sign mutation | exact finite identity test fails |
| reflection permutation mutation | block dimension/commutator test fails |
| noncanonical FFT grid or padding | configuration validation fails |
| report digest altered | report validation fails |
| any tiny binary64 residual | verdict remains `RECONNAISSANCE_ONLY` |

## Stop/go rule

B235 may recommend directed invertibility work only if the separated sweeps
stabilize one reflection block and the nondirected eight-column graph exterior
norm is safely below the observed singular margin after the B233 scaling. It
may recommend a kernel-sequence proof only if the FFT-resolved normalized
residual decreases under a separated cutoff sequence and the Nyquist-edge
energy makes a later analytic-tail enclosure plausible.

Neither recommendation is a theorem. The first scout does not evaluate the
analytic-strip majorant from the proof draft. A proof requires outward
arithmetic and either B233's strict defect inequality or a rigorously vanishing
normalized residual sequence for the fixed operator.
