# B244 Python design

## Architecture

B244 separates an exact Pydantic theorem ledger from a binary64 numerical
falsifier. Dependency validators freeze B233's block reduction, the B234
profile and matrix assembly, B235's padded action, and the sealed B241 source,
report, and payload.

The numerical builder assembles the full `(17,224)` matrix once and extracts
the exact eight-mode order. B233 has `Q L P=-K`, so the B235 coordinate and
the theorem's primal response have opposite signs. The builder solves

~~~text
B_N Z_N       = Q_N L P = -K_N
Y_hat_N       = -Z_N
B_N^* W_hat_N = (P L Q_N)^* = K_N.
~~~

NumPy does not expose a reusable LU factorization, so this dependency-free
implementation performs two dense solves. The full matrix has dimension
15,714 and the high block dimension is 15,706.

After the solves, the dense matrices are released before the two padded FFT
actions. The primal graph is `P-Z_N=P+Y_hat_N`, and its negated high action is
the theorem residual. The dual graph is `P-W_hat_N`. Its exterior action
reuses B235 through `L^*=2 beta D-L`; diffusion has no inside-to-exterior
block, so only a sign changes there.

## Weighted norms

Every retained and exterior row is paired with its signed `(n,m)` frequency.
The rows are stacked before the eight-column SVD. Dividing each row by
`sqrt(n^2+m^2-5/2)` computes the sampled weighted synthesis norm. Horizontal
and vertical exterior masks are disjoint, but their operator norms are
diagnostics rather than a Pythagorean sum.

The sampled arrays are not directed restrictions of the exact analytic
residuals. Their products are sampled-model proxies only, with no upper or
lower inequality asserted against the theorem bounds. They can reject this
numerical preflight as far from its sampled margin, but cannot certify or
falsify the analytic gate.

## Resource boundary

The canonical builder takes 33.48 seconds wall time and 19,407,460 KiB peak
RSS on the current host. Eight focused tests take 35.66 seconds and peak at
19,422,496 KiB. Resource values are operational measurements, not theorem
premises.

## Test contract

- fresh artifact exactly equals the persisted report;
- exact beta, high gap, inverse constant, and theorem strings are frozen;
- an independent complex-matrix test reconstructs the primal-dual remainder;
- an independent accretive matrix satisfies the weighted theorem;
- square-only residuals are contrasted with complete exterior norms;
- sampled-model global and weighted proxy-to-margin ratios are frozen;
- theorem, numerical, digest, and truth co-tampering is rejected;
- truth flags stop before directed analytic residuals, a kernel decision, and
  every PDE/Clay claim.
