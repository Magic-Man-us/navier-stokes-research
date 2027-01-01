# B235 Python findings

## Inherited evidence

B233 gives the exact eight-mode Feshbach theorem and residual inequality.
B234 supplies the explicit heat profile, Fourier matrix convention, strict
Pydantic boundaries, and tested finite assembly. Its direct margin failed
because co-varied rectangles were cutoff unstable. B235 must reuse those
identities without promoting their binary64 outputs.

## Design findings

1. The actual finite candidate has the sign

   ```text
   u_N=x_N-Z_N x_N,
   Z_N=(R_N L R_N)^(-1)R_N L P.
   ```

   B234's boundary energy was sign-invariant, but B235's residual is not.
2. A correct finite solve cancels the interior high residual. The remaining
   full residual is the orthogonal sum of the low Feshbach residual, numerical
   high solve residual, and exterior residual.
3. Horizontal bandwidth three makes the omitted horizontal shell finite. The
   infinite part is only the vertical Fourier tail, for which B234 already
   supplies analytic-strip majorants.
4. The candidate residual and B233 invertibility defect are different. The
   first uses one smallest singular vector; the second needs the operator norm
   of the exterior residual over all eight low response columns.
5. Compact resolvent turns a rigorously normalized sequence with full residual
   tending to zero into a nonzero kernel. A finite list of small residuals does
   not.
6. A kernel does not imply source incompatibility. The external source pairing
   remains a later independent gate.

## Performance findings

B234 spent most of its runtime on full and high-block SVDs that B235 does not
need. One dense solve with eight right-hand sides is sufficient to construct
the response. The Feshbach and reflection blocks are at most eight-dimensional.
Vertical exterior convolution can be vectorized and accumulated only on the
three extra horizontal shells and the declared vertical collar.

Running multiple dense BLAS processes concurrently oversubscribed the 32-core
host during B234. B235 should run cutoffs sequentially inside one process and
reuse the explicit profile and duplicate `(9,64)` result.

## Evidence boundary

The first B235 scout does not evaluate the analytic tail majorant. Its residual
uses the complete 4096-point FFT grid and FFT-derived profile coefficients;
the Nyquist-edge fraction is a sampling diagnostic, not an infinite-tail
enclosure. The report can select the next target, but it cannot certify
invertibility, a kernel, source incompatibility, a stationary root, trajectory
control, Navier--Stokes regularity, or a Clay solution.

## First run

The separated scout changes the interpretation materially. The selected
reflection block is odd for `Ny=5,7,9` and even for `Ny=6,8`. At fixed
`Nz=64`, the normalized full FFT-resolved residuals are

```text
Ny=5  3.2722769365e-4
Ny=6  2.5443854973e-4
Ny=7  2.6013200543e-4
Ny=8  2.5533836244e-4
Ny=9  2.1291133888e-4.
```

The exterior-to-interior ratios range from `4.80e3` to `2.07e5`, or about 3.7
to 5.3 decimal orders. The finite near-null value was therefore not a
full-operator residual at any tested cutoff.

At fixed `Ny=9`, increasing `Nz=32,40,48,56,64` gives

```text
2.3238278131e-4,
2.2417468573e-4,
2.1421560149e-4,
2.1332234105e-4,
2.1291133888e-4.
```

The vertical sweep is approaching a plateau. The remaining residual is mostly
horizontal, with the first and third outgoing shells dominant. Along the odd
fixed-`Nz` subsequence it still decreases from `3.27e-4` to `2.60e-4` to
`2.13e-4`, so B235 does not prove a nonzero residual floor. It justifies a
targeted `Ny=11,13` extension, not a kernel claim.

The FFT-resolved cross norm is `3.1861e-3`. Combined with the eight-column
graph exterior norms, B233's binary64 defect proxy ranges from `4.03e3` to
`4.39e4`. Its ratio to the finite singular value is at least `5.90e11` on
every row. The direct invertibility certificate is therefore not numerically
plausible on these cutoffs, while every proof flag remains false because these
are not outward infinite-tail enclosures.

Every row has solve defects below `5.4e-13`, reflection commutator defect
exactly zero in binary64, action consistency below `1.1e-9`, Pythagorean defect
below `6.1e-16`, and Nyquist-edge exterior fractions below `2.4e-26`.

## Post-change scan

The final Python scan parsed 375 files and 9,214 functions. It reports the same
844 pre-existing findings: 843 incomplete annotations and one broad exception.
After explicitly typing every Pydantic validator receiver, no B235 finding
remains.

The final Pydantic scan parsed 375 files, 1,940 models, 16,368 fields, and
2,545 boundary calls with zero parse errors. Its 198 findings remain the same
pre-existing categories: 176 `model_construct` calls, 21 required nullable
fields, and one `TypeAdapter` review. None is in B235.
