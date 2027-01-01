# Hostile audit: B90 adaptive sparse heat-weighted route

Date: 2026-08-29

Reviewed artifact:

```text
f8d58ae24df3c54402f7bddf56ab75e05d99c88e03424c2fffe2645fb8874945
  /tmp/b90_sparse_heat_weighted_route.md
```

## Verdict

**REVISE.**

The central mathematical idea is sound as a design direction: equation (5) is a valid directed
block upper bound in the displayed heat-weighted Wiener norm, it accounts for growth of the
time-dependent analytic weight, it does not invent a symmetry factor, and equations (6)--(7)
correctly insist that every discarded block remain a dynamical error variable. The report also
keeps the B87/B88/B89 truth boundaries: it claims neither a validated slab nor basin entry,
continuation, global regularity, or a Clay result.

The packet is not yet an executable experiment contract. Two advertised mode counts are
dictionary-coordinate counts containing exact zeros, the residual sign terminology is inconsistent,
two claimed exact minimum shells lack a locked reconstruction, and the adaptive pruning parameters
that determine pass/fail remain unspecified. These are correctable design defects; they do not show
that the branch-and-bound route is mathematically impossible.

No repository or reviewed artifact was edited.

## Findings

### [High] The 883- and 89,045-mode claims count stored zero coordinates as support

Location: `/tmp/b90_sparse_heat_weighted_route.md:144`, `:162-168`, `:355-357`, and `:402-406`

Failure scenario: the future validator allocates and certifies an “883 mathematical mode” center,
uses 89,045 as the nonlinear support, and treats those counts as evidence for the branch graph and
resource budget. The frozen scouts create a dictionary entry for every encountered pair sum but do
not remove vectors that cancel exactly.

Impact: the claims about exact mathematical support and graph size are false. The proposed source
support, branch-tree digest, and exact-output forgery tests would seal representation artifacts
rather than the intended nonzero Fourier field.

Evidence: an independent exact grouping of the frozen 44-mode launch pairs by

```text
(output mode, |left mode|^2+|right mode|^2)
```

gives:

```text
nonzero ordered pair rows                 1,404
raw D1 dictionary output keys               851
nonzero exact rate groups                    630
mathematical D1 support                       622
mathematical support of H+D1                  658
non-horizontal mathematical support           654
```

The last two counts agree with the permanent exact `c1` support ledger: adding the heat launch to
the first Duhamel response produces 658 nonzero mode functions, not 883.

Rerunning the locked floating scouts reproduces their published digests but exposes the same issue:

| time | `H+D1` keys | bitwise-nonzero values | nonlinear keys | bitwise-nonzero values |
| ---: | ---: | ---: | ---: | ---: |
| `10^-9` | 883 | 658 | 89,045 | 66,916 |
| `10^-6` | 883 | 450 | 89,045 | 31,071 |

The later bitwise counts are floating diagnostics, not exact supports; heat underflow is already
visible at `10^-6`. At `10^-9`, 22,129 of the reported nonlinear dictionary values are exactly zero
in the executed binary64 calculation. The weighted totals and survivor mass counts are unchanged by
appending zero entries, so the late-concentration diagnostic remains usable after relabeling.

Correction:

1. Call 883 and 89,045 represented pair-sum coordinates, not support or mathematical modes.
2. Build the interval center from the exact 658-mode rate-group representation and lock its group
   digest.
3. For the residual output, either derive an exact symbolic support of the divided-exponential
   functions or report only a candidate coordinate graph plus separately labeled floating nonzero
   counts.
4. Make zero/cancellation forgeries part of the preflight before freezing resource estimates.

### [High] The adaptive pruning experiment does not freeze the values that determine success

Location: `/tmp/b90_sparse_heat_weighted_route.md:221-268`, `:282-310`, and `:390-419`

Failure scenario: after observing a failed tree or contraction, an implementation changes
`rho_*`, `c_rho`, `eta`, the shell partition, block split order, time-amplitude bins, interval
precision, or residual-budget allocation while still calling the result the proposed B90
experiment.

Impact: `SparseOneSlabPass` is not reproducible or falsifiable. Different reasonable choices change
the analytic weight, Duhamel gain, number of promoted outputs, and strict self-map margin.

Evidence: equation (3) leaves all three norm parameters symbolic; equations (5)--(7) leave the
shells and constants schematic; “preassigned residual budget” has no allocation rule; the branch
rule has no deterministic tie break; and the experiment specifies no interval backend/precision,
time quadrature or Bernstein degree, maximum tree depth, or canonical time-bin assignment. Lines
407 and 416 say these quantities will be frozen but do not supply them or a deterministic selector.

Correction: add one immutable experiment ledger before execution containing:

- exact rational/algebraic values or outward intervals for `rho_*`, `c_rho`, and `eta`;
- the full signed horizontal/vertical shell boundaries and ownership of boundary modes;
- exact per-shell and global discard budgets whose sum is the line-417 target;
- branch priority, split coordinate, tie breaks, maximum depth, and canonical traversal;
- time-bin endpoints, exponential enclosure algorithm, working precision, quadrature rule, and
  Chebyshev/Bernstein degrees;
- every coefficient in (6)--(7), with the two-time analytic-weight heat factor;
- process `VmSwap=0` semantics, thread count, allocation lifetime, and serialization/digest rules.

Validation must reconstruct those fields and reject synchronized forgeries. A node/RSS/wall cap is
necessary but does not substitute for a frozen mathematical configuration.

### [Medium] Equation (9) is the error-equation forcing, not the residual defined by equation (10)

Location: `/tmp/b90_sparse_heat_weighted_route.md:338-366`

Failure scenario: signed interval leaves or a replay use equation (9) with the residual convention
of equation (10), producing the negative of the serialized residual coefficients.

Impact: absolute norm and contraction upper bounds remain numerically unchanged, but signed leaf
digests, cancellation aggregation, and residual identity checks disagree.

Evidence: with

```text
c=H+D1,
H_t-Delta H=0,
(D1)_t-Delta D1=B(H,H),
```

the conventional residual defined by equation (10) is

```text
r_conv=c_t-Delta c-B(c,c)=B(H,H)-B(c,c).
```

Equation (9) prints

```text
f_error=B(c,c)-B(H,H)=-r_conv.
```

`f_error` is a legitimate and useful quantity: it is exactly the inhomogeneous forcing in the
error equation for `e=u-c`. Thus this is not a flaw in the absolute Duhamel bound. It is a sign and
naming inconsistency that becomes concrete because the proposal requires signed leaf aggregation
and independent replay.

Correction: either flip equation (9) to match equation (10), or rename it the error-equation defect
and freeze the identity `f_error=-r_conv` in every signed ledger and forgery test.

### [Medium] The exact evidence does not reconstruct the reported `c3` and `c4` minimum shells

Location: `/tmp/b90_sparse_heat_weighted_route.md:95-124`

Failure scenario: the report cites the `c4` minimum `186,745` and its heat factor as exact evidence,
but a later reviewer attempts to reproduce it from the frozen scouts and permanent certificate.

Impact: two rows of the “exact local support growth” table, including the displayed `c4` damping
example, have no locked derivation in this packet.

Evidence: the permanent B57 theorem locks all five support counts and field digests, but does not
print the minimum nonzero horizontal squares for `c3` or `c4`. The frozen
`b90_low_generation_support_scout.py` calls `_low_order_coefficients()` and reconstructs only
`c0,c1,c2`; its own output ends at `c2`. B90 explicitly admits that boundary at lines 88--91. No
listed scout or digest reconstructs `228,488` or `186,745`.

Correction: either add a bounded exact mode-only replay under a locked source/output digest for
`c3,c4`, or label/remove those two minima and the `c4` heat decimal. The exact `c2` mode
`(7,8,0)`, its `248,261` square, and its high-high cancellation parents already establish the
route's essential warning without the unsupported rows.

## Equations and normalization checked

The following parts pass hostile algebraic review:

1. The split
   `U=P+S+R` and equation (2) correctly subtract the invariant `P-P` equation and the zero `S-S`
   term under the repository's rotational convention.
2. The weight
   `(1+|k_h|+|m|) exp(rho(t)|k_h|+eta|m|)` is submultiplicative at a fixed time.
3. For Euclidean vector coefficients, `|a cross b|<=|a||b|` and the physical Fourier Leray
   projector is coefficientwise contractive.
4. Equation (5) correctly bounds a directed block: `D_B` carries the physical curl derivative,
   the supremum contains the output heat factor and the change from `omega_s` to `omega_t1`, and
   `U_(B,A)` is handled separately rather than guessed from symmetry.
5. The complement comparison (6) retains center-tail, tail-center, and tail-tail interactions.
   It does not infer that a previously discarded mode remains zero.
6. The normalized-time warning is correct: `4394^2*10^-6=19.307236`, far beyond B57's sealed local
   Taylor horizon.
7. The exact `c2` mode has transformed coordinates `(7,8,0)` and square
   `2197*(7^2+8^2)=248,261`; the printed heat factors and launch square arithmetic recompute.

Equations (6)--(7) remain a design schema, not a numerical theorem, until the missing frozen
constants from the second finding are supplied.

## Evidence and resource claims checked

All six repository hashes listed in B90 match current permanent bytes. All six listed scratch
hashes also match. Rerunning the three new scouts reproduced their frozen output digests.

The following permanent claims agree with the repository:

- B57 support counts are `44, 658, 7,478, 58,142, 341,258`.
- The Phase-0 tight sparse path reached 8,520 modes and then required 72,590,400 ordered pairs.
- B85 expands 592 real coordinates to 21,960 and exposes 367,524 next omitted coordinates, a factor
  approximately 16.7.
- The B88 split begins its 3D remainder from zero and has 160 exact initial cross-forcing modes.
- B89 rejects direct all-step exact NTT under the eight-hour contract but leaves 2D structured
  convolution and residual-only hybrid use open; B90 does not contradict that boundary.

The proposed one-slab caps are genuinely bounded:

```text
300 s wall, 16 GiB process RSS, 2,000,000 tree nodes,
20,000,000 enumerated directed leaves, 100,000 retained outputs.
```

After correcting the center support to 658, its complete directed Cartesian domain contains only
`658^2=432,964` pairs, so the 20-million leaf cap is conservative. The floating scout telemetry
below 167 MiB and three seconds does not predict interval branch-tree cost, but the hard caps make a
future attempt safely fail closed. Specify `process VmSwap=0`; requiring global system swap usage
to be zero would be a different and currently unmet host condition.

## Overclaim boundary

B90 correctly rejects coefficient-thresholded all-pairs sparsity and presents branch-and-bound as
an unproved experiment. It does not claim that a one-slab pass reaches `10^-6`, and it requires the
corrected physical B87 recentered endpoint quantities before any terminal basin decision. The
verdict is therefore **REVISE**, not mathematical NO-GO: correct the support ledger, freeze the
experiment parameters, make the residual sign convention explicit, and either reconstruct or
remove the unsupported `c3/c4` minimum-shell rows.
