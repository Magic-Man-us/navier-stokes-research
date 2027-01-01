# B236 research record: the coherent odd residual trend survives to Ny=13

## Question

Does B235's decreasing odd fixed-`Nz` residual survive `Ny=11,13`, and do the
successive finite candidates retain one coherent low-space direction?

## Result

Yes, as binary64 reconnaissance. At fixed `Nz=64` and vertical grid 4096:

| `Ny` | block | `sigma_min(F_N)` | horizontal | vertical | total |
|---:|:---:|---:|---:|---:|---:|
| 9 | odd | `1.2262e-9` | `2.0847e-4` | `4.3257e-5` | `2.1291e-4` |
| 11 | odd | `4.9514e-9` | `1.7419e-4` | `4.3862e-5` | `1.7962e-4` |
| 13 | odd | `8.5339e-9` | `1.4857e-4` | `4.7294e-5` | `1.5591e-4` |

The two new total-residual ratios are `0.84366` and `0.86799`. The absolute
low-vector overlaps are `0.9999196` for `(9,11)`, `0.9999974` for `(11,13)`,
and `0.9999080` for `(9,13)`. The trend is therefore not caused by unrelated
low singular directions at these three cutoffs.

## Interpretation

The full residual improves even as the finite Feshbach singular value gets
larger. The improvement comes from the first and third outgoing horizontal
shells moving outward and decreasing. The vertical collar stays near
`4e-5` and grows slightly by `Ny=13`. This is the next limiting direction.

The candidates remain exterior-residual dominated. B233's eight-column
invertibility defect proxy is still at least eleven decimal orders above the
finite singular margin. B236 therefore gives no direct invertibility route.

## Verification

The largest `(13,64)` matrix is assembled once; smaller rows are principal
compressions. The `(9,64)` result exactly reproduces the sealed B235 row.
Four independent tests replay the report, reconstruct the orthogonal residual
norm and phase-invariant overlaps, enforce the odd reflection choice and
truth boundary, and reject digest tampering.

Solve, reflection, action, Pythagorean, mean-mode, and Nyquist-edge diagnostics
remain negligible at the recorded binary64 scale. The report contains every
phase-canonical low and high coefficient, not only summary norms.

## Next falsifiable gate

Repeat exactly `(Ny,Nz)=(9,64),(11,64),(13,64)` on an 8192-point vertical grid.
If totals and low-vector overlaps are stable, separate `Nz` at `Ny=13` and
construct the analytic Gaussian vertical-tail enclosure. If they are not
stable, retire this candidate sequence.

The finite scout is not outward arithmetic and supplies no infinite residual
bound. It decides no adjoint kernel or source compatibility and proves no
stationary root, trajectory control, global regularity, or Clay solution.
