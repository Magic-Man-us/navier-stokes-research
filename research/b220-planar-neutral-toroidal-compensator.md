# B220 research record: planar-neutral streamwise cancellation is algebraically possible

## Question

B218's opposite-streamwise packet leaves a dominant streamwise `eta=2`
profile whose vertical-zero coefficient is proportional to `12/275`.  Its
scalar stress uses the independent planar coefficient `282/275`.  This
record asks whether phase, Leray projection, or real-conjugate symmetry
prevents cancelling the first coefficient while retaining the second.

## Exact compensator

Use

\[
k_0=(1,0),\qquad k_-=(-1,2),\qquad k_+=(1,2)
\]

with toroidal polarizations

\[
E_0=(0,1,0),\quad E_-=(-2,-1,0),\quad E_+=(-2,1,0).
\]

For real periodic profiles `alpha,gamma`, set

\[
c_{k_0}=\alpha E_0,
\qquad
c_{k_-}=-i\gamma E_-,
\qquad
c_{k_+}=-i\gamma E_+,
\]

and impose `c_(-k)=conjugate(c_k)`.  The field is real, solenoidal, and has
the complete positive-half raw output table

| output | coefficient |
|---|---|
| `(0,2)` | `8 alpha gamma e1` |
| `(2,2)` | `4 alpha gamma e1` |
| `(2,-2)` | `4 alpha gamma e1` |
| `(2,0)` | `-16 i gamma^2 e1` |
| `(0,4)` | `-8 i gamma^2 e2` |

There is no zero output.  Because `P_(0,2,n)e1=e1`, choosing

\[
8\alpha\gamma=-\mathcal F_\varepsilon
\]

cancels any prescribed real streamwise `eta=2` profile exactly.  Taking
`alpha` to be a nonzero constant gives an explicit smooth factorization.

The target has no planar component, so the original B218 planar response
and its `282/275` scalar coefficient are unchanged at this quadratic order.
Thus there is no phase, sign, Leray, or conjugacy invariant protecting the
`12/275` coefficient.

## Minimality and forced leakage

One horizontal toroidal pair

\[
p=(1,m),\qquad q=(-1,2-m)
\]

returns the exact vector

\[
-4iab(m-1,-1,0).
\]

Its transverse component cannot vanish with a nonzero streamwise component.
The construction above is minimal only within this pointwise-planar-neutral
horizontal-toroidal class: two returned contractions share one mode through
conjugacy, leaving three representatives.

If `8 alpha gamma=-F_epsilon`, the diagonal outputs are tied to the target:

\[
N_{raw}(c)_{(2,2)}
=N_{raw}(c)_{(2,-2)}
=-\frac12\mathcal F_\varepsilon e_1.
\]

The raw `gamma^2` terms additionally occupy `(+-2,0)` and `(0,+-4)`.  Leray
kills them when `gamma` is constant and otherwise retains their nonzero
vertical modes.  Crossed with the original B218 `eta=+-1` packet, the
compensator has the support

\[
\{(0,\pm1),(0,\pm3),(\pm2,\pm1),(\pm2,\pm3)\}.
\]

The extreme `eta=+-3` shells are nonzero whenever the seed and `gamma`
profiles overlap nontrivially.  The existing `xi=0`, `eta=+-2` fields shift
the compensator into

\[
\{(\pm1,0),(\pm1,\pm2),(\pm1,\pm4)\}.
\]

The cancellation therefore opens a larger support graph immediately.

## Common-layer quartic test

Put all three profiles in one normalized double-critical layer of width
`rho`:

\[
\alpha=A\chi_\rho,
\qquad
\gamma=B\chi_\rho,
\qquad
\chi_\rho=\rho^{s+3/2}\phi((z-\pi)/\rho).
\]

The returned vertical-zero coefficient is

\[
8ABm_\phi\rho^{2s+4}.
\]

On the B218 quartic ledger, cancelling the `delta^3` coefficient requires

\[
|AB|\asymp\delta^3\rho^{-(2s+4)}.
\]

Keeping both packet sizes `O(delta)` requires

\[
\rho^{2s+4}\gtrsim\delta.
\]

Their input-block linearized residual is

\[
\rho^4\max(|A|,|B|).
\]

Even allowing an independent `O(delta^2)` quadratic forcing in those
blocks, balance requires

\[
\rho^4\max(|A|,|B|)\lesssim\delta^2.
\]

The product lower bound then gives

\[
\rho^{2-s}\lesssim\delta^{1/2}.
\]

This is impossible for `s>=2`.  For `3/2<s<2`, it conflicts with the state
lower bound because

\[
\frac1{2(2-s)}>\frac1{2s+4}.
\]

At the original width `rho=delta^(1/2)`, the required product is simply
`delta^(1-s)`, which is not small.

## Assessment

The target coefficient is algebraically cancellable, but the smallest
planar-neutral construction does not close.  It forces diagonal leakage at
a fixed fraction of the target, generically opens further odd and `eta=4`
shells, and its common-layer quasimode version cannot fit both the quartic
state and input-block budgets.

This is a scoped finite-packet result.  Extra same-block corrections,
poloidal modes, multiscale factorizations, and infinite support remain open.
No stationary root, quartic theorem or counterexample, trajectory,
regularity, Clay, or novelty claim is made.
