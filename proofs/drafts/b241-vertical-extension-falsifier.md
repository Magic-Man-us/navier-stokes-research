# B241 draft: coherent finite rectangles can still rebound

## Status

**EXACT OUTSIDE-GRID TAIL PLUS PILOT-INFORMED BINARY64 FALSIFIER.** The
canonical equal-step ladder holds Ny=17 and uses Nz=128,160,192,224. Its
numerical reliability gate passes. Its predeclared finite monotone-extension
hypothesis fails.

## 1. Finite hypothesis

Let R_N be the normalized FFT-resolved exterior residual of the B235
near-null candidate at rectangle N=(17,M). On the frozen four-row ladder,
require the same odd branch, gap and opposite-parity separation above 5,
phase-invariant nested coherence, solve/action defects below 1e-10 and1e-8,
and Nyquist-edge energy below 1e-20.

Conditional on reliability, the finite hypothesis requires

\[
 R_{(17,M_{j+1})}<R_{(17,M_j)}
 \quad(M_j=128,160,192),
\tag{1}
\]

together with endpoint ratios

\[
 H_{224}/H_{128}<1,\qquad
 V_{224}/V_{128}<0.8,\qquad
 R_{224}/R_{128}<0.98.
\tag{2}
\]

These thresholds were chosen after reconnaissance and frozen before the
canonical replay. The replay is deterministic confirmation of the finite
classification, not out-of-sample evidence.

## 2. Falsification

The total residuals are

| Nz | total residual | consecutive ratio |
|---:|---:|---:|
| 128 | 1.2210010015e-4 | -- |
| 160 | 1.2078146190e-4 | 0.9892003507 |
| 192 | 1.1932236240e-4 | 0.9879195079 |
| 224 | 1.2036224270e-4 | 1.0087148820 |

Thus (1) fails on the last step. The endpoint total ratio is 0.9857669449,
so the third inequality in (2) also fails. The horizontal and vertical
endpoint inequalities pass separately.

The branch remains reliable. At Nz=224 its selected odd singular value is
1.89025053e-8, its in-block gap is 14.5945, its opposite-parity minimum ratio
is 16.8540, its solve defect is 3.96e-13, and its finite-to-FFT action defect
is 8.27e-11. The last nested-full overlap is 0.999842879 and admitted-shell
energy is 4.40e-7. The failure is therefore classified as a coherent
finite-window rebound, not an invalid computation or obvious branch switch.

## 3. Support-aware exact tail

For a signed grid [-4096,4095] and input support |m|<=M, the first positive
and negative omitted profile shifts are

\[
 L_+(M)=4096-M,\qquad L_-(M)=4097-M.
\tag{3}
\]

With q=10/11, define

\[
 S_0(M)=\sum_{j=L_+(M)}^\infty q^j+
        \sum_{j=L_-(M)}^\infty q^j,
\tag{4}
\]

and define S_1 by inserting j in both sums. The B239 Young bound becomes

\[
 B(N_y,M)=2\sum_{p=1}^3 C_p
 \left(MS_0(M)+\frac{N_y}{p}S_1(M)\right).
\tag{5}
\]

At (N_y,M)=(17,224), exact rational arithmetic gives

\[
 B(17,224)<10^{-148}.
\tag{6}
\]

Its numerator/denominator digest is
`1c22b9a8db612d28d0f8cc6ffffcecdc2a00aad1604afbb10c7612df3b678148`.
Since (5) increases with M and N_y over the B241 supports, (6) covers every
row's infinite analytic action outside the grid.

## 4. Boundary

The retained-grid coefficients still come from binary64 samples and a cyclic
FFT. Equation (6) does not enclose their difference from the exact analytic
coefficients. The residuals above are consequently not full
analytic-operator residual certificates.

The falsified four-row hypothesis neither proves divergence nor excludes
another anisotropic schedule. It proves no cofinal limit, adjoint kernel,
source incompatibility, stationary root, trajectory control, global
regularity, or Clay solution.
