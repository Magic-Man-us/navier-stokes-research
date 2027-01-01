# B258 three-level carrier-edge obstruction plan

## Purpose

B257 constructs the fixed-`lambda=5/2` source with the minimum six signed
Fourier modes, but its fixed low support cannot be a nearby nonzero-`beta`
root. B209 already excludes local analytic branches and B210 already proves
that the maximal shell of any nearby finite-support nonzero-`beta` root
sequence must escape.

B258 tests the simplest genuinely different proposal: retain the
support-minimal three-positive-mode geometry but translate its vertical
carrier to infinity. The question is whether this makes the flux-normalized
absolute `DN(f e1)` residual tend to zero while preserving the exact
low-frequency Reynolds flux.

The answer is no. The two extreme linearized output modes are unique and have
a uniform `sqrt(beta)` lower bound. Vertical carrier shifting makes the
absolute flux-normalized bound worse, not better. This is not an
operator-ratio or coercivity statement.

## Three-level factorizer

Let all three coefficients below be nonzero, let all three representatives
lie in the same `(xi,eta)=(1,0)` block, require both the frequency-one and
frequency-two flux coefficients to be nonzero, and permit no other nonzero
vertical flux frequency. Let

\[
 \psi=\sum_{j=0}^2\phi_j e^{i(x+(M+j)z)}+\text{conjugate},
 \qquad
 w=(\partial_z\psi,0,-\partial_x\psi),
\]

where `M` is an integer. If a support-minimal three-positive-mode factorizer
has no flux frequencies other than one and two, its vertical levels must be
three consecutive integers. Gaps `(1,2)` or `(2,1)` also create frequency
three; its endpoint coefficient cannot vanish because the endpoint sum is an
odd integer.

The vertical-frequency-two flux coefficient is

\[
 \widehat{\Pi_{x,y}(w_1w_3)}(2)
 =-2(M+1)\phi_2\overline{\phi_0}.
\]

Matching B257's target `3 i beta/8` is impossible for `M=-1`. Otherwise it
forces

\[
 \phi_2\overline{\phi_0}
 =-\frac{3i\beta}{16(M+1)},
 \qquad
 |\phi_0||\phi_2|
 =\frac{3|\beta|}{16|M+1|}.
\]

The middle coefficient and the frequency-one matching equation do not affect
the edge obstruction.

## Unique extreme linearized modes

Use the translated base

\[
 f=-\cos z+\cos2z,
 \qquad
 f_{\pm1}=-\frac12,
 \qquad
 f_{\pm2}=\frac12.
\]

For one streamfunction mode `(1,0,m)` and one base frequency `r`,

\[
 \widehat{DN(f e_1)w}(1,0,m+r)
 =P_{(1,0,m+r)}
 \left[f_r\phi_m(m-r,0,-1)\right].
\]

The lowest output `(1,0,M-2)` comes only from `m=M,r=-2`; the highest output
`(1,0,M+4)` comes only from `m=M+2,r=2`. Their individual Fourier-coefficient
Euclidean norms are exactly

\[
 E_-
 =\frac{|M^2-3|}{2\sqrt{1+(M-2)^2}}|\phi_0|,
\]

\[
 E_+
 =\frac{|M^2+4M+1|}{2\sqrt{1+(M+4)^2}}|\phi_2|.
\]

No phase or middle coefficient can cancel either unique edge.

## Sharp carrier-uniform bound

Optimizing over the endpoint magnitudes subject to the exact flux product
gives

\[
 \max(E_-,E_+)\ge C_M\sqrt{|\beta|},
\]

where

\[
 C_M^2=
 \frac{3|(M^2-3)(M^2+4M+1)|}
 {64|M+1|\sqrt{((M-2)^2+1)((M+4)^2+1)}}.
\]

Set `n=M+1` and `x=n^2`. Exact squaring reduces the carrier minimum to

\[
 \frac{(x^2-8x+4)^2}{x(x^2-16x+100)}\ge\frac9{85}.
\]

The difference after clearing denominators factors as

\[
 (x-1)(85x^3-1284x^2+4980x-1360).
\]

Equality holds at `x=1`, namely `M=0,-2`. At the only remaining small square,
`x=4`, the cubic is `3456>0`. At `x=9` the cubic is `1421>0`, its derivative
is `2523>0`, and its second derivative is positive for every `x>=9`.
Therefore

\[
 \boxed{
 \max(E_-,E_+)
 \ge\frac{3}{8\,85^{1/4}}\sqrt{|\beta|}
 }
\]

for every integer carrier `M!=-1`. The constant is sharp for the endpoint
product constraint.

## Canonical scale

At `beta=10^-8`, `sqrt(beta)=1/10000`. Since

\[
 85^{1/4}<\frac{31}{10},
\]

the edge satisfies the exact rational floor

\[
 \max(E_-,E_+)>\frac{3}{248000}.
\]

The desired B255 source coefficient is `3 beta/4=3/400000000`, so the edge is
more than

\[
 \frac{50000}{31}>1600
\]

times that coefficient.

## Boundary and next gate

B258 rules out only vertical carrier translation of the support-minimal,
three-positive-mode, `y`-independent poloidal factorizer in the `xi=1` block.
It does not exclude growing multi-mode tails, horizontal-carrier escape,
critical-layer localization, the `|xi|=2` shell-resonant cases, or cancellation
by additional fields.

It also does not prove a lower bound for the operator ratio
`||DN(f e1)w||_(H^s)/||w||_(H^(s+2))`.

For a general streamwise carrier `xi=a`, one extreme projection can vanish at
the integer shell resonances `|a|=2,M=0` or `|a|=2,M=-2`. B259 should audit
those exceptional blocks and then test whether a growing multi-mode tail can
cancel every interior row without destroying the two target flux
coefficients.

## Frozen gates

- exact three-level support-shape lemma;
- exact frequency-two flux product and `M=-1` exclusion;
- exact two extreme Leray-projected coefficients;
- exact endpoint-amplitude optimization;
- exact integer-carrier minimum `9/85`;
- exact canonical rational floor and `>1600` ratio;
- B209/B210 results treated as prior boundaries, not new claims;
- all multi-mode, stationary-root, trajectory, regularity, Clay, and novelty
  fields false.
