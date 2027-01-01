# B142 restart accumulation and B95 no-entry findings

Date: 2026-08-29
Status: pre-implementation inventory

## Owned boundary

B142 owns two route-boundary statements: a no-go for every adaptive scalar
restart that propagates only its self-map norm cap, and an exact selected-mode
proof that neither the B140 nor B141 endpoint lies in the B95 global basin.
The proposed production path is
`src/ns_persistence/certification/restart_basin_boundary.py`; its focused test
is `tests/test_b142_restart_basin_boundary.py`.

## Adaptive scalar restart obstruction

For the fixed B141 ball `2M`, heat-Duhamel gain `0<L<1`, step `delta`, and
propagated cap at least `(1+L)M`, put `x=M^-2`. Exact algebra gives

```text
delta=(e/32)L^2 x,

delta/(x-x_next)
 <=(e/32) L(1+L)^2/(2+L).
```

The rational function is increasing on `(0,1)` because its derivative
numerator is `2+8L+8L^2+2L^3`. Its supremum is `4/3`, so

```text
sum delta_n <(e/24)M_0^-2<87/(768M_0^2).
```

This rules out the whole scalar self-map architecture as a global proof, even
with adaptive gains and durations on the fixed ball.

The hostile review exposed the remaining variable-ball loophole. For a ball
of radius `aM`, put `A=sqrt(2delta/e)` and `s=Aa^2M`. Ball invariance and
contraction require `a>=1+s` and `a>2s`, while the propagated cap is at least
`(1+s)M`. Splitting into `s<=1` and `s>=1` proves

```text
delta/(x-x_next)<e/16.
```

Hence even arbitrary adaptive ball factors have total guaranteed time less
than `87/(512M_0^2)`. Only sharper PDE endpoint information or a stronger
function-space estimate can escape the obstruction.

## Exact B95 no-entry witness

Use the occupied launch mode `k=(6591,2197,0)`. It has
`|k|^2=48268090` and exact launch magnitude greater than `423800`.
At the B140 endpoint, a one-mode heat lower bound minus the complete nonlinear
tree and correction uppers gives

```text
|u_k(T_B140)|
 >55739687232997627/165000000000
 >337000.
```

Across B141, the same mode loses less than its exact heat decrement plus
`130275/88` of nonlinear Duhamel response, giving

```text
|u_k(T_B141)|
 >13081415315929362377020803721
  /38893926345120000000000
 >335000.
```

Every B95 gate requires `R<23`, since its nonnegative left side contains
`R/23`. Hence entry at both current endpoints is impossible, not merely
uncertified.

## Next positive target

The first credible handoff remains B106 time `T_4=1/2500000`, where the exact
first-Picard center has small B95 coordinates. A new bridge must own existence
to `T_4` and horizontally resolve the full remainder. It must exploit the
occupied launch gap `48268090`, invariant generated-mode gap `2197`, and exact
horizontal ancestry; another scalar weighted norm cannot see the required
damping.
