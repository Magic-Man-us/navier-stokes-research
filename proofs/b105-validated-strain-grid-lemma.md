# B105 validated strain-grid lemma

Date: 2026-08-29

## Verdict

**ACCEPT for the bounded B105 lemma.**  On the frozen exact B56 planar base,
the direct certificate proves

```text
max_(j in (Z/4096 Z)^2) lambda_max(S(2 pi j/4096)) < 5897600840,
```

where `S=Sym(grad P0)`.  Combining this with the independently reconstructed
Hessian sum proves the continuum bound

```text
sup_y lambda_max(S(y))
  < 40734836836859210822981511/6710886400000000
  = 6069963699.111224... .
```

Consequently the isolated frozen high-horizontal-frequency estimate has the
strict `K=77910` margin

```text
77910^2+2-sup_y lambda_max(S(y))
  > 29547286401977018489/6710886400000000
  = 4402.888775... .
```

The proof is a direct `20`-Hermitian-pair scan of all `4096^2` points.  It does
not use an FFT, NumPy's `eigvalsh`, or an undocumented transcendental-library
error bound.

This accepts only the missing sampling lemma and its stated continuum/tail
consequence.  It does not close the B99 transition band or Schur coupling, a
time-dependent slab, a B95 entry argument, nonlinear continuation, global
regularity, or any Clay claim.

## Frozen artifacts and permanent replay

Inputs supplied for this task:

```text
11b4830d99099c7bd02bee4c3d433b334d6a4b54754c176ae041870246688cc1  /tmp/b105_rigorous_strain_grid_route.md
c380e847b43956157711e2190c32c935b41f25df3cac3b70d01da2663038fa35  /tmp/b105_strain_sup_diagnostic.py
```

Accepted pre-promotion artifacts:

```text
e20fed900798ed11ec773d372830731b17ada06b17c9eb9f347bb1a283d6dfb2  /tmp/b105_validated_strain_grid_lemma.md
bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62  /tmp/b105_validated_strain_grid.cpp
b5c0767c3e8a476e11ea3d09130187b41bbef91fa32fc27bfd10ffe3fad171b6  /tmp/b105_validated_strain_grid
fbf3a809f7a8633329a615698a831cc717060b42dbb0aaa83a085f568bdae6be  /tmp/b105_validated_strain_grid_ubsan
07ec9006e2f410c48f2d747e1b6fd67cb79169762910d7439997df793a431bfa  /tmp/b105_validated_strain_grid_certificate.py
2c97a77aaf4c40439ca0cf9f2a7026572c3ab80057883bb6294c7e1880a70556  /tmp/b105_final_hostile_review.md
5bda1452afd9035b92b31fefcfc98cf26ec131e4eec3ab3ea3cc7acc573b1ee8  /tmp/b105_hostile_probe.py
```

The permanent C++ source is byte-for-byte equal to the accepted scratch C++
source.  The permanent Python certificate does not trust either scratch
binary.  It compiles `research/b105-validated-strain-grid.cpp` into a fresh
pytest temporary directory as both the locked release build and a generic
UBSan build, then runs both complete scans.  It also compiles a
`-mlong-double-64` portability mutation and requires rejection before the
scan.

The Python certificate also locks the permanent sources:

```text
6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097  proofs/b56-attenuated-two-scale-launch.md
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d  tests/test_b56_attenuated_two_scale_launch.py
a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346  tests/test_finite_support_clean_edge_obstruction.py
e7259df9b8e9865194d57656690e785e8ae3453aa5c07c166eb4a53df3cffdd9  tests/b46_fixed_center_p6_generator.py
```

Those sources reconstruct the `44`-mode launch with field digest
`090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4`.
Exactly `40` modes are planar, giving `20` Hermitian pairs.  The certificate
derives all strain multipliers from those exact Gaussian-rational coefficients,
checks exact divergence freedom, and obtains `50` nonzero multiplier rows with
canonical SHA-256
`bdbe6477cfe8c4e5f0a4585f3ce9c4f9fdc6821dcd94b485efd56e4074978b00`.
The independently regenerated grouped fixed-point table has FNV-1a digest
`9069298617245564568`, equal to the C++ table.

## Exact roots of unity and fixed-point evaluation

Let `Q=2^62` and `C=2^24`.  Exact tangent addition gives

```text
tan(4 atan(1/5)-atan(1/239))=1.
```

The exact rational inequalities used by the certificate place the left-hand
angle in the principal branch.  Thus the standard Machin identity applies.
Alternating rational arctangent sums with `40` and `14` terms, followed by
seven-term rational sine and cosine Taylor enclosures, prove that the primitive
`4096`th root has the fixed-point intervals

```text
Q cos(2 pi/4096) in
  [4611680592556051597,4611680592556051598],
Q sin(2 pi/4096) in
  [7074234977634093,7074234977634094].
```

All interval products are exact signed-integer products followed by directed
floor/ceiling division by `Q`.  Recurrence through all `4096` roots has maximum
integer radius `564096`, table digest `8765787518845433688`, and terminal
intervals

```text
cos: [4611686018426823970,4611686018427952140],
sin: [-564172,564019],
```

which enclose `(Q,0)`.  The C++ scanner uses each interval midpoint; it never
calls `sin`, `cos`, an FFT, or an eigensolver.

For each pair, the exact strain multiplier is rounded to the nearest multiple
of `C^-1`, with ties excluded and checked.  Combining exact coefficient
rounding error with the full root-interval radius gives, for every one of the
five stored entries at every grid point,

```text
|S_exact-S_mid|_entry <= rho,

rho =
3004568575707574306755038260296801697
------------------------------------------------
3608073519418384579824932256189423550464
< 1/1000.
```

The five entries are `S11,S12,S13,S22,S23`.  The omitted entry is exactly
`S33=0`: every planar mode has `p3=0`, so the `(3,3)` coefficient of
`Sym(i p tensor u)` vanishes even when the planar base has a vertical velocity
component.

Every grid strain numerator is accumulated exactly in signed `__int128` at
scale `CQ=2^86`.  The largest sum of absolute rounded coefficients in any
stored component is `114201714865156354`; multiplying by the maximum admitted
trigonometric magnitude produces a `119`-bit integer, safely below the signed
`128`-bit limit.  The UBSan run independently exercised every point without an
integer-overflow or other undefined-behavior diagnostic.

## Directed Sylvester certificate

Set

```text
B_j = (5897600839 I-S_mid,j)/2^34.
```

The positive power-of-two normalization does not change definiteness.  At all
`4096^2` points the executable evaluates the first, second, and third leading
principal minors of `B_j` in this fixed order:

```text
d1 = b11,
d2 = b11*b22-b12*b12,
d3 = b11*b22*b33 + 2*b12*b13*b23
     - b11*b23*b23 - b22*b13*b13 - b33*b12*b12.
```

The platform gate requires radix two, `64` significand bits for `long double`,
IEC-559 behavior, and round-to-nearest.  The build disables fast-math,
contraction, and reassociation-affecting optimizations.  Put `u=2^-64`.

The conversion of the exact signed `__int128` numerator splits its magnitude
into two `uint64_t` limbs.  Each limb is exactly representable with a 64-bit
significand; the shift and final power-of-two scaling are exact.  The sole limb
addition therefore gives each normalized input an absolute error at most `u`
because its magnitude is below one.  Negation is exact.

Here is an explicit audit of the floating envelopes.  Write `x` for the exact
normalized entries and `h=x+e` for their converted values, with `|e|<=u` and
`|h|<1`; hence `|x|<1+u<2`.

- For `d1`, conversion is the only error, so it is `<u<2u`.
- For `d2`, telescoping each exact product from `x` to `h` costs at most `3u`,
  hence at most `6u` for the two monomials.  The two rounded products and the
  rounded subtraction cost less than `6u` more.  Thus the total is `<12u`,
  strictly inside the executable's `64u` envelope.
- The determinant has five cubic monomials with total absolute coefficient
  weight six.  Telescoping a cubic from `x` to `h` costs at most `7u`, so input
  conversion changes the determinant by at most `42u`.  Following the source's
  exact parenthesization, the five rounded monomials cost less than `17u`, and
  the four sequential additions/subtractions cost less than `22u`.  Allowing
  an additional factor two for every discarded `u^2` term still gives
  `<128u`, strictly inside the executable's `2048u` envelope.

These bounds use only `u<1/16`, the observed-and-gated `|h|<1`, and the stated
operation sequence; they do not invoke a heuristic eigensolver error model.
The full scan returned

```text
minimum d1 = 0.0857778716828222332385   > 2u
minimum d2 = 1.6354456714251391935e-06 > 64u
minimum d3 = 5.69181635247980721032e-11> 2048u
maximum |h entry| = 0.600793227996163541353 < 1
minimum-d3 index = (1124,537).
```

Therefore all three exact leading minors of every `B_j` are positive.
Sylvester's criterion proves

```text
5897600839 I-S_mid,j > 0.                         (1)
```

For the exact midpoint error `E_j=S_exact,j-S_mid,j`, symmetry and the row-sum
bound give

```text
||E_j||op <= ||E_j||infinity <= 3 rho < 3/1000 < 1.  (2)
```

The factor three is essential: a row of the symmetric `3 x 3` error matrix has
at most three entries.  From (1)--(2), for every nonzero vector `v`,

```text
v^T(5897600840 I-S_exact,j)v
 = v^T(5897600839 I-S_mid,j)v + v^T(I-E_j)v
 > 0 + (1-||E_j||op)||v||^2
 > 0.
```

This is the precise bridge from positivity at threshold `cap-1` for the
fixed-point midpoint to the requested strict exact cap.

## Continuum interpolation and cutoff

For a planar Fourier mode `p`, exact divergence freedom makes `p_h` orthogonal
to its complex velocity coefficient.  Consequently

```text
||S_p||op = |p_h| |P0_hat(p)|/2.
```

The certificate sums both members of every Hermitian pair and uses an upward
rational square root with denominator `10^12`.  It independently reconstructs

```text
H2 = sum_p (|a_p|+|b_p|)^2 ||S_p||op
   <= 1156707567074634822981511/2000000000.
```

Let `y*` maximize `lambda_max(S(y))`, choose a unit top eigenvector `v*` at
`y*`, and put `f(y)=v*^T S(y)v*`.  Then `f` has a global maximum at `y*`, so
`grad f(y*)=0`.  A nearest `4096`-grid point differs by at most `pi/4096` in
each transformed coordinate.  The segment form of Taylor's theorem and the
definition of `H2` give

```text
f(y*)-f(y_j) <= (1/2) H2 (pi/4096)^2
              < 5 H2/4096^2,
```

where the last inequality is the exact elementary bound `pi^2<10`.  Hence the
interpolation increment is exactly bounded by

```text
5 H2/4096^2
 = 1156707567074634822981511/6710886400000000.
```

Adding the certified grid cap gives

```text
5897600840 + 5 H2/4096^2
 = 40734836836859210822981511/6710886400000000.
```

Finally, exact rational subtraction gives

```text
77910^2+2-continuum_cap
 = 29547286401977018489/6710886400000000 > 0,
77909^2+2-continuum_cap < 0.
```

Thus `77910` is the smallest integer cutoff certified by this particular
continuum cap.  This is a coercive complement estimate for the frozen signed
linearized planar strain contribution only; it is not by itself a Schur
closure across the unresolved finite band.

## Builds, runs, and falsifiable gates

The accepted release build, on
`g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0`, used:

```text
g++ -std=c++20 -O3 -march=native -fopenmp \
  -fno-fast-math -ffp-contract=off -frounding-math \
  -Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion \
  -Wshadow -Wformat=2 -Werror \
  research/b105-validated-strain-grid.cpp \
  -o <pytest-temporary-directory>/b105-release
```

UBSan build used the same warnings and floating flags with
`-O1 -g -fsanitize=undefined -fno-sanitize-recover=undefined`.  Both full
`4096^2` scans passed.  The final release run used `0.19 s` wall,
`4.81 s` user, `4424 KiB` maximum RSS, `0` swaps, and exit status zero.  The
full UBSan run used `0.40 s` wall, `9.95 s` user, `4884 KiB` maximum RSS,
`0` swaps, and exit status zero.  The executable enforces a `24 GiB` address
space ceiling, `1800 s` alarm, `32` OpenMP workers, and zero process swap
before and after the scan.

The permanent certificate is run from the repository-managed interpreter:

```text
OMP_NUM_THREADS=32 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  .venv/bin/python -m pytest -q tests/test_b105_validated_strain_grid.py
```

The accepted scratch wrapper ended with `terminal=CertificatePass`,
`status=accepted`, and zero swaps.  The permanent pytest replay reconstructs
that exact arithmetic directly and runs newly compiled executables; the
scratch wrapper and its prebuilt binaries are provenance, not dependencies.

The following mutations were rejected:

- cap reduced to `5897600834` at the near-maximal witness;
- one embedded coefficient changed, detected by the coefficient digest;
- one fixed-point grid strain forced across the threshold;
- one root-table value changed, detected by the root-table digest.

The first mutation is a sensitivity witness, not a claim that `5897600835`
fails.  The digest mutations prove provenance gates, not analytic robustness to
arbitrary coefficient or root perturbations.  Analytic robustness is supplied
separately by the exact `rho` enclosure above.

For comparison only, the untrusted floating diagnostic found
`5897600834.851147` at `(1124,537)` on the `4096^2` grid.  It is consistent
with the validated certificate but is not used in any proof step.

## Truth boundary

What is proved, on the locked x86-64 environment and frozen sources:

- exact provenance from the B56 field to the `20` Hermitian-pair table;
- rational root-of-unity enclosures and full-table recurrence bounds;
- the strict exact `4096`-grid cap `5897600840`;
- the exact interpolation constant and continuum cap stated above;
- the positive `K=77910` frozen-tail margin.

What is not proved:

- portability of the binary certificate to a different `long double` format,
  compiler, source, or altered operation sequence without rebuilding and
  rerunning the gates;
- an improved `K<=77909` cutoff;
- the B99 finite transition-band or low/high Schur estimate;
- evolution of the planar base, nonlinear remainder control, B95 entry,
  continuation, global regularity, or a Clay theorem.

The theorem packet is deliberately environment-gated.  Its source and exact
arithmetic remain inspectable on other platforms, but its floating Sylvester
conclusion requires rebuilding and passing every release, UBSan, rounding,
format, resource, and portability gate on that platform.
