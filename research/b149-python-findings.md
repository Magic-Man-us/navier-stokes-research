# B149 implementation findings

Date: 2026-08-30
Status: implementation and focused verification complete

## Mathematical findings

- The apparent `n^-2` decay is sufficient for the explicit one-dimensional
  family, but only after the tensor multiplicity and truncation passage are
  owned explicitly.
- The symmetrized fixed-output identity reduces both bilinear layers to a
  constant `2`; the complete cubic orbit therefore has the uniform cap
  `4*1724^2=11888704`.
- The same inverse-square bound controls both `H1` and `Hs` because
  `|s_n|^2<=A_n` and `A_n>=n^2`.
- Finite Fourier coefficients of a Leray--Hopf solution are absolutely
  continuous under the B146 bound `|Q_j|<=|j|E`; no unproved strong-solution
  chain rule is needed.
- The raw four-mode quartic witness has only nine pair-sum outputs. Exact
  support logic leaves the `n=1` partner derivative as the sole quartic
  storage contribution.
- The scalar cost is more than four orders of magnitude above B146's full
  improvement budget, so sharpening a prefactor cannot rescue this ansatz.

## Review-driven corrections

The first scaffold promoted the infinite-family theorem while the preflight
still described the tensor and limit passage as conditional. Hostile review
correctly rejected that mismatch. The implementation was expanded to freeze
the tensor identity, orbit constants, weighted norms, endpoint and quartic
majorants, truncation scheme, coefficientwise chain rule, and dominated-limit
mechanisms.

The witness isolation was also strengthened from three spot checks to the
complete nine-mode pair-sum support and the exact `n=2`, `n=-1`, and `n=1`
replacement cases. Launch vanishing now checks both Hermitian horizontal
signs.

## Remaining boundary

The theorem is one-dimensional in its family index. The same `n^-2` estimate
does not survive generic three-dimensional shell multiplicity. B149 therefore
does not close the complete cubic remainder and does not advance any
existence, uniqueness, continuation, or regularity quantifier.
