# B205 equality-interval prefix-feasibility scout

## Design contract

B204's exact equality-interval reduction gives, for every output mode `k` and exponential rate
`sigma`,

```text
sum_{p+q=k, |p|^2+|q|^2=sigma} B_k(v_p,v_q)
  = (2 nu/A0) v_k
    sum_{r: |k|^2+2r=sigma} (|k|^2-r) a_r.
```

Here `B_k(v_p,v_q)=P_k[v_p cross (i q cross v_q)]`,
`a_r=c_T sum_{|j|^2=r}|v_j|^2`, and
`A0=sum_r a_r`. The side is `2 pi`, so the Fourier wave vector is the integer mode.

For an integer cutoff `Sigma`, every equation with `sigma<=Sigma` is tail-independent except for
the scalar `A0`:

- nonzero convolution inputs satisfy `|p|^2,|q|^2<=Sigma-1`;
- a nonzero right side has `|k|^2<=Sigma-2` and `r<=Sigma/2`;
- outputs above the stored prefix have zero right side at these rates, even if that output is
  occupied by the unknown tail;
- the physical Parseval factor cancels after writing
  `A0=c_T(A_prefix_raw+A_tail_raw)`.

The scout therefore stores every Fourier coefficient with `1<=|k|^2<=Sigma-1`, includes every
ordered pair and every present or zero-right-side output rate, and represents the unresolved tail
by `A_tail_raw>0`. This is a necessary prefix of the full PDE coefficient ladder. It is not a
Galerkin evolution or a sufficient tail construction.

The shellwise equality-interval helicity condition is also prefix-local:

```text
h_r = c a_r
```

for one common real `c`. Hermitian symmetry and transversality are built into the coefficient
coordinates. Translation and common velocity-viscosity scaling fix the selected `(1,0,0)` first
polarization coordinate to exactly one real. Positive mass targets are imposed on the lowest shell
and the highest shell `r` that is actually visible in a low-output rate `1+2r<=Sigma`. Targeting the
highest merely stored shell would let the optimizer move all nonlowest mass beyond the tested
annulus and would not probe the infinite-support cancellation mechanism.

Viscosity remains a positive search parameter after the coefficient gauge is fixed. The bounded
optimizer box is

```text
|coefficient coordinate| <= 3
|log A_tail_raw| <= 8
|log nu| <= 4
|helicity parameter| <= 5
```

The mass-fraction targets are `a_1/A_prefix_raw=0.45` and
`a_2/A_prefix_raw=0.05`. They define a deliberately nondegenerate numerical slice; they are not
necessary conditions for an arbitrary infinite-support equality interval.

## Lowest-output annular gate

For `q=k0-p`, incompressibility and `p+q=k0` give

```text
B_k0(v_p,v_q)+B_k0(v_q,v_p)
  = -i P_k0[(k0 dot v_p)v_q+(k0 dot v_q)v_p].
```

Its norm is at most `2 sqrt(|k0|^2)|v_p||v_q|`. At every visible rate `1+2r`,
B205 records both the distance of the annular sum from the real span of `v_k0` and the error in
the required real scalar. This vector/phase gate is stronger than comparing shell masses alone.
It does not produce a scalar tail contradiction: the low-output pair count and product bounds
still allow rapidly decaying scalar sequences, while high-output rates lose the same decay gain.

## Falsifiable numerical gate

At each declared cutoff and restart, minimize the normalized coefficient, helicity, and tested-
annulus mass residuals. Recompute all ordered convolutions through an independent direct loop. The
bounded gate
passes only if every cutoff has a candidate below the declared tolerance and the two residual paths
agree. Passing is still only finite-prefix compatibility; failing is only a bounded numerical
failure for this gauge, mass targets, box, and restart budget.

## Evidence reconstruction and execution closure

Every stored restart is validated against the exact index schedule `0,...,restarts-1`, the
configured iteration limit, `accepted_steps<=iterations_completed`, and the four semantic
parameter boxes. Candidate observations, initial residuals, best-row selection, feasibility, and
the summary are reconstructed from the stored parameter vectors. Initial random vectors are
clipped before evaluation, so the declared box applies to the complete supported search path.

The pilot also carries the exact ten-file eager local-package import closure required before the
B205 target module can execute: the package and experiments initializers plus `diagnostics.py`,
`lattice.py`, `mode_networks.py`, `models.py`, `optimizers.py`, `spectral.py`, `triads.py`, and
`types.py`. The pilot separately stores the SHA-256 of the B205 target generator source. This
avoids a self-referential source constant: a build derives the digest from the executing module,
and verification compares the stored value against that module before it accepts the candidate
ledger. CLI `build` and `verify` hash the ten eager dependencies and the three sealed B204 evidence
artifacts against the execution root. A fresh copied-root subprocess containing only that closure,
the B205 target, the pilot, and the B204 evidence must verify; deletion or byte mutation of a
closure file or the target must fail.

## Frozen run

The deterministic run used seed `205001`, cutoffs `(5,6)`, four restarts per cutoff, 18
Levenberg--Marquardt iterations per restart, eight ordered thread workers, finite-difference step
`2e-6`, and feasibility tolerance `1e-7`. The grouped residual was independently recomputed by a
dense ordered-pair loop; the two paths agreed exactly in the stored floating-point values.

| cutoff | parameters | rate groups | real coefficient equations | best RMS | coefficient max | low-output scalar error | result |
|---:|---:|---:|---:|---:|---:|---:|---|
| 5 | 65 | 180 | 1080 | `4.1924544334709106e-7` | `6.321805248867444e-6` | `3.089358114674394e-6` | fail |
| 6 | 113 | 267 | 1602 | `5.121699805848787e-6` | `8.984777141628047e-5` | `3.2708109568031954e-5` | fail |

Both best candidates reached the lower viscosity boundary `nu=exp(-4)`. Their unresolved tail
fractions were approximately `0.9925034114` and `0.8949266589`. This boundary saturation is part
of the result: the declared box found no feasible candidate, but the computation gives no positive
lower bound as `nu/A0` tends to zero and therefore no infinite-support exclusion.

Two discarded design-stage runs are recorded to prevent repeating mistakes. A first
`Sigma=(3,4,5)` ladder targeted the highest stored shell; it moved essentially all nonlowest mass
to shell `Sigma-1`, beyond the low-output gate. A second `(5,6)` run left the lowest-mode magnitude
free; it drove the lowest-shell fraction nearly to zero. Neither run is promoted as evidence.

## Non-goals

This packet does not certify a realizable infinite tail, an equality interval, an NSE trajectory,
a residual gap, continuation, global regularity, blowup, or a solution of the Clay problem. It
makes no literature-novelty claim.
