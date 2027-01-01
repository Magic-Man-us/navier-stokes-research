# B234 Python findings

## Scope and inheritance

B234 is an observational scout, not a proof certificate. The pre-change
inventory inherited from B233 parsed 371 Python files with zero parse errors
and zero B233 findings. The B234 implementation surface is one new experiment
module, one focused test, three deterministic JSON reports, and its research
record. No existing certification module is modified.

## Mathematical implementation findings

1. The point-layer response has exact sine coefficients

   ```text
   a_n=2n/[(n^2+4)(2n^2+3)].
   ```

   Periodic heat smoothing at `t>0` multiplies them by `exp(-t n^2)`, giving a
   globally analytic odd profile.
2. This heat-kernel density is not the compactly supported rescaled bump in
   B218/B227. B227's finite-width theorem cannot be cited as proof for it. The
   scout must directly report its winding, phase roots, and `r4` values and
   keep every theorem flag false.
3. At `t=1/100`, the exact mean formula is

   ```text
   mean(fprime*q_t)=(1/25)exp(-t)-(1/22)exp(-4t).
   ```

   Floating reconnaissance expects it to remain negative, so division by its
   absolute value produces winding `-1`.
4. The adjoint matrix must use B233's sign

   ```text
   -i(m-n*j/p) qhat_(p,j)
   ```

   plus diagonal `beta(n^2+m^2-5/2)`. The mean-zero `(0,0)` mode is excluded.
5. The finite matrix Schur complement is

   ```text
   F_N=L_PP-L_PQ L_QQ^(-1)L_QP.
   ```

   This is reconnaissance. The omitted exterior residual is not zero merely
   because the finite linear solve has a small interior residual.
6. The eight low modes must be retained in a stable order across cutoffs. The
   reported smallest singular value, condition number, and boundary response
   energy are binary64 diagnostics, not interval bounds.
7. The aggregate response boundary energy is not a near-kernel statistic. The
   final schema records it separately from the response to the smallest right
   singular vector of `F_N`. Neither statistic is the exterior equation
   residual required by B233.

## Architecture findings

- NumPy 2.4.3 is already pinned and is the correct local backend for dense
  binary64 reconnaissance.
- Pydantic 2.12.5 is already pinned. External configuration and every persisted
  diagnostic belong in strict frozen models.
- Internal Fourier vectors and matrices use semantic NumPy aliases. Mode keys
  use one local semantic tuple alias; they are not persisted as raw payloads.
- The CLI writes deterministic JSON and logs paths. It does not print or use a
  network dependency.

## Evidence boundary
justified attempting directed coefficient and exterior-residual bounds in
B235. It would not have certified invertibility. The actual ladder is stable
under vertical-grid doubling but violently cutoff dependent. Because both
rectangle dimensions change together, it does not isolate horizontal parity
or either cutoff direction. This stops the direct interval invertibility route
and redirects B235 to fixed-direction sweeps and the exterior residual of the
approximate smallest singular vector.

After the audit repair, the near-null response boundary fraction on the late
odd rectangles `(5,32)`, `(7,48)`, `(9,64)` is approximately `0.1059`,
`0.02704`, and `0.009264`. This is a candidate-localized observation rather
than the former eight-column aggregate, but the co-varied rectangles still do
not prove a parity pattern or a kernel.

## Post-change scan

The final Python scan parsed 373 files and 9,171 functions. It reported 844
repository-wide findings: 843 pre-existing incomplete annotations and one
pre-existing broad exception. None is in the B234 module or test.

The final Pydantic scan parsed the same 373 files, 1,923 models, 16,253 fields,
and 2,535 construction calls with zero parse errors. Its 198 findings are the
same pre-existing categories: 176 `model_construct` calls, 21 nullable fields,
and one `TypeAdapter` finding. None is in B234. During the delta review, B234's
optional matrix-comparison floats were replaced by the explicit
`MatrixChangeDiagnostics` model; no nullable ambiguity remains in the B234
schema.
