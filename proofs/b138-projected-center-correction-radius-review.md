# B138 independent correction-radius review

Date: 2026-08-29
Disposition: GO at the stated short-slab weighted-Wiener boundary

## Review basis

Three independent read-only passes reviewed the B138 proof and executable:

1. an exact-grade replay parsed the B134 launch literals without importing
   B138 and reconstructed the grade coefficients, source pairs, and digests;
2. a functional-analysis pass derived the weakly singular nonautonomous
   Volterra inverse and audited continuity, causality, uniqueness, and
   regularity; and
3. a hostile pass checked every inequality direction, gamma factor, source
   sign, nonlinear radius, endpoint statement, and certificate boundary.

No reviewer edited repository files.

## Repaired findings

Two substantive issues were repaired before GO.

First, an early design bounded a shifted Mittag--Leffler numerator and then
divided by an upper bound for its argument. That division has the wrong
inequality direction. The accepted proof cancels the argument exactly and
uses

```text
||S||<exp(q^2)/Cbar.
```

This gives the stronger rational cap `0.051007424335...`.

Second, the first written linear-uniqueness sentence applied an inhomogeneous
estimate to a homogeneous solution without displaying the bridge. The final
proof sets `f=Bh`, writes `h=V^(n-1)Kf`, and lets the gamma-decaying Volterra
bound tend to zero.

The final theorem also scopes uniqueness to `C([0,tau];W)` and explains the
smaller-exponential-weight bootstrap used for classical smoothness.

## Exact replay

The independent Laurent-grade reconstruction matched:

```text
grade coefficients
a1a80fb20d63dd8ec6347ebf08c5a7f8e45a934ba2e1f42872ffce3af8023806

grade bounds
4c56fb22e7b6a74cd6981f7a3abed4cd6a7dc991a78b8ebd9121c938a2d00c0e

ordered exterior pairs
2381a33feb9cef7c60a879b23c6a6d217b108f099b42b1cea34d3a8f80ae0d0b

exterior source
019c911845f9557ff41a71cb239b20711a87048bde8e5159be5c2341adbc3b20
```

It charged the complete `n>=21` remainder to each of the five retained grades
and kept all six ordered exterior pairs. The resulting exact upper is
`7.4002044129314095...<8`.

## Functional disposition

The reviewers independently confirmed:

- `K:Y->Z` is continuous across the integrable `r^(-1/2)` heat singularity;
- the `n+1` ordered half-kernel convolutions give exactly
  `(2Cbar)^(-1)q^(n+1)/Gamma((n+3)/2)`;
- the operator series converges and satisfies the full causal mild identity;
- the rational exponential comparison gives
  `Rbar=285311670611/5593532203008<37/500`;
- radius `2/3` satisfies the self-map and contraction inequalities;
- short Volterra subintervals extend uniqueness beyond the fixed-point ball;
- adding the center and correction equations has the required plus source
  sign and yields the full Navier--Stokes mild equation; and
- exponential horizontal and vertical weights justify spatial analyticity,
  parabolic bootstrapping, and an unquantified positive endpoint extension.

## Reviewed bytes

```text
5025a351e6995636e0e5c30183e9220b5ae8dde96777be28a722d27b658ce738  proof
0c9dac6365ab2974c9e65464cbc640f3cb0663ebcc2bb05e524e2f4c4aa3f9a3  implementation
8633a14e2faeff615e9e13945b8aa7fb42524d77e07919478f532e791f67c3bf  test
5ce31651ce0220b1c0375589b166ebc4b57b83eb7505509c4d9e0731237eec78  types dependency
```

The serialized mathematical payload digest is

```text
6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f.
```

B137+B138 passed eight focused tests. Ruff, Ruff formatting, strict mypy, and
the diff check passed on the owned paths.

GO certifies the exact B56 correction and full `C([0,tau];W)` mild solution on
`0<=t<=10^-12`. This slab is slightly shorter than the already certified
B92--B93 horizon. No global continuation, arbitrary-data regularity, blowup
exclusion, or Clay Millennium solution is proved.
