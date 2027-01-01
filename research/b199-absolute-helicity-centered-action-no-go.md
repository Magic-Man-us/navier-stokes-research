# B199 research record: helicity screen and projective-action currency

## Question

Can a scale-critical helicity quantity pay for repeated centered spectral drift, or is
there another projective-shape currency that survives the known local obstructions?

## Routes screened

- Signed helicity and signed radial helicity moments vanish on the reflection-symmetric
  B194/B195 field even though B195 certifies large positive centered transfer. They are
  blind to that local event.
- A one-shell shear has zero nonlinearity and zero centered drift at arbitrary shell
  number while its signed helicity also vanishes.
- A monochromatic Beltrami field has maximal helical-sector imbalance but zero
  nonlinearity, centered variance, and centered transfer. Helical imbalance is not a
  sufficient drift currency.
- The remaining natural positive, critical quadratic helicity quantity is
  \(A_{\rm abs}=(u,L^{1/2}u)\). B199 gives an exact finite Fourier obstruction to both
  endpoint and total-variation charges by this functional.

## Exact obstruction retained

The field uses the 3--4--5 triad \((3,0,0),(0,4,0),(-3,-4,0)\) and its conjugates.
The amplitude is tuned to make \(A_{\rm abs}'(0)=0\) while
\((\log x)'(0)>0\). The support is 2D3C, so this is a local calculation on a globally
smooth trajectory, not a formal non-solution.

An implementation error was caught before freezing the packet. Computing \(S\) and
\(T\) only needs nonlinear coefficients on the original six modes. Computing
\((n,Ln)\) does not. The exact source now retains the full 19-mode nonlinear pair-sum
set, including all 12 nonzero projected outputs. The corrected normalized action is

\[
\mathcal A_c=33748603978/2179113880625.
\]

The earlier support-truncated value is recorded only as a rejected regression value in
the tests.

## Surviving currency

The spectral probability current gives

\[
C^2\le (V/x)I_N,
\qquad
I_N/x\le4E\mathcal A_c.
\]

On any completed upward \(x\)-doubling, these inequalities and the exact log-scale
identity imply

\[
\nu^{-1}\int E\mathcal A_c\,dt\ge2\log2.
\]

This is a scale-invariant lower toll, not an upper budget. It proves that repeated
doublings cannot be free; it does not show that the total available action is finite.

## What is not established

The packet does not prove that the B195 profile reaches an x-doubling on an NSE
trajectory. It does not refute every helicity-dependent two-time functional. It does
not supply an upper bound on cumulative centered action. Nothing here proves all-data
continuation or global regularity, solves the Clay problem, or establishes novelty.

## Next falsifiable gate

Prove or disprove a uniform upper bound on

\[
\nu^{-1}\sum_j\int_{I_j}E\mathcal A_c\,dt
\]

for a canonically selected disjoint family of upward doubling intervals \(I_j\). A
finite bound would combine with the exact \(2\log2\) toll to limit their number. A
counterexample would close this projective-action route cleanly.
