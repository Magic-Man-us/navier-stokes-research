# B245 block-Schur continuation

## Decision

B245 changes the computational scaling class of the B244 high solve, then
uses that capacity to reject one fixed-Nz four-row horizontal schedule as a
certificate-producing route.

The B234 transport couples horizontal frequencies only through shifts
`+/-1,+/-2,+/-3`. Grouping the high space into centered triples makes the
retained operator exactly block tridiagonal. The largest block at fixed
`Nz=224` has dimension 1,347 no matter how far `Ny` grows. The canonical
continuation reaches a 116,282-dimensional high system at `Ny=129`.

## Exact advance

Every leading compression of the exact B233 high block retains

~~~text
Re <x,Bx> >= 3 beta / 2 ||x||^2.
~~~

The centered block Schur pivots inherit the same inequality. Consequently the
exact block-LDU recursion exists without a global pivot and every pivot obeys

~~~text
||S_j^-1|| <= 2/(3 beta).
~~~

The same factors solve both `B_N` and `B_N^*`, provided the adjoint triangular
order and every conjugate transpose are reversed correctly. The proof is in
`proofs/drafts/b245-block-schur-continuation.md`.

## Binary64 continuation

The permanent implementation extracts `high_low` and `low_high` independently,
evaluates solve residuals against the original blocks rather than reconstructed
factors, and measures the full padded exterior action.

| Ny | high dimension | blocks | corrected margin | weighted proxy | proxy / margin |
|---:|---:|---:|---:|---:|---:|
| 17 | 15,706 | 13 | 1.8902505300e-8 | 7.4127420530e-1 | 3.921565917e7 |
| 33 | 30,074 | 23 | 4.9759564650e-8 | 4.9690624389e-2 | 9.986145325e5 |
| 65 | 58,810 | 45 | 7.5241604129e-8 | 8.9657021769e-3 | 1.191588388e5 |
| 129 | 116,282 | 87 | 7.5656317760e-8 | 3.6410886531e-3 | 4.812669663e4 |

The Ny=17 centered implementation reproduces B244's corrected margin within
`2.5e-21` absolute difference. Retained primal and dual relative residuals
stay between `5.25e-15` and `1.21e-14` across the ladder.

## What changed and what did not

Horizontal enlargement removes most of the sampled boundary error. From
Ny=17 to Ny=129, the weighted proxy falls by a factor greater than 200 and
the proxy-to-margin ratio improves by more than 800. At the same time, the
finite corrected margin rises by a factor just over four and then plateaus
near `7.57e-8`.

This is not positive kernel evidence. A successful tested row needed the margin
to move toward zero or the residual gate to cross it. Instead the finite margin
moves away from zero while the final sampled-model proxy remains 48,126 times
larger.

The last primal and dual common-support response changes are `0.04836` and
`0.04856`, and the last corrected Schur change is `0.02041`. B245 therefore
does not claim a proved horizontal limit or reject behavior beyond Ny=129. It
records that this tested ladder remains noncertifying and that its former
Ny=17 near-null does not persist across these four rows.

## Next falsifiable axis

At Ny=129, the weighted exterior norms separate:

| residual | horizontal | vertical |
|---|---:|---:|
| primal | 7.4777463e-7 | 5.9498605e-6 |
| dual | 7.5325391e-7 | 6.0437386e-6 |

The vertical exterior now dominates by more than a factor of seven. More
horizontal brute force is the wrong next move. The next bounded experiment is
a vertical continuation at a horizontally resolved sentinel, with grid
doubling and the same full exterior gate. If the positive margin remains while
the vertical proxy falls, this finite schedule should be retired rather than
rescued by a favorable subsequence.

## Truth boundary

All reported profile arrays, solves, residual norms, Schur entries, and
singular values are binary64 and nondirected. The sampled-model proxy is not
an upper or lower bound for the analytic theorem remainder. B245 proves an
exact finite factorization method and records a bounded negative numerical
schedule.
It proves no infinite-cutoff limit, analytic sufficient gate, adjoint kernel,
source compatibility, stationary root, trajectory bound, regularity result,
or Clay solution.
