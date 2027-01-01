# B221 draft: weighted division closes the distinct-profile toroidal loophole

## Status and scope

**RIGOROUS FIXED-HORIZONTAL-BLOCK PRODUCT NO-GO.** B220 proves that a common
shrinking toroidal profile cannot reproduce the nonzero fixed vertical mode
of B218's order-`delta^3` returned residual at its natural `H^s` size. This
note removes the common-width, common-center, and common-shape assumptions.

The key is a two-derivative Hardy division estimate for the base shear. It
converts a small toroidal linearized residual into a negative-order bound,
which interpolates with state smallness to control `L2`. Consequently the
product of any two such profiles has every fixed vertical coefficient
`o(delta^3)`.

The theorem applies to fixed horizontal toroidal blocks whose individual
linearized equations are `O(delta^2)` before any same-block cancellation.
It does not exclude growing horizontal frequencies, poloidal profiles, or a
larger packet whose linear terms cancel against other interactions at the
same input blocks. It is not a stationary root or a regularity theorem.

Put

\[
 f(z)=\cos z+\cos2z
 =2(\cos z+1)(\cos z-\tfrac12)
\tag{1}
\]

on the one-dimensional torus. Its zeros are two simple roots and the double
root `z=pi`.

## 1. Weighted division lemma

### Lemma

For every `s>3/2`, there is `C_s` such that every smooth periodic scalar
`u` satisfies

\[
 \boxed{
 \|u\|_{H^{s-2}(\mathbb T)}
 \le C_s\|fu\|_{H^s(\mathbb T)}.
 }
\tag{2}
\]

### Proof

Take a smooth partition of unity adapted to the three zeros of `f` and the
region where `f` is bounded away from zero.

Away from the zeros, multiplication by `1/f` is a bounded order-zero
multiplier on every Sobolev space, so the local `H^(s-2)` norm of `u` is
bounded by the local `H^s` norm of `fu`.

At a simple zero `z0`, write

\[
 f(z)=(z-z_0)a(z),
 \qquad a(z_0)\ne0.
\]

For `g=fu`, smoothness gives `g(z0)=0`. One-dimensional fractional Hardy
division gives

\[
 \left\|\frac{g}{z-z_0}\right\|_{H^{s-1}}
 \le C_s\|g\|_{H^s}.
\tag{3}
\]

Multiplication by `1/a` and the embedding `H^(s-1)->H^(s-2)` close this
patch.

At the double zero `z=pi`, write

\[
 f(z)=(z-\pi)^2b(z),
 \qquad b(\pi)\ne0.
\]

Now `g=fu` obeys `g(pi)=g'(pi)=0`. The traces exist because `s>3/2`.
Applying fractional Hardy division twice gives

\[
 \left\|\frac{g}{(z-\pi)^2}\right\|_{H^{s-2}}
 \le C_s\|g\|_{H^s}.
\tag{4}
\]

Multiplication by `1/b`, commutators with the fixed cutoffs, and the
zero-free patch are bounded at the displayed orders. Summing the partition
proves (2).

The two-derivative loss is sharp under localized rescaling at the double
zero. No inverse for the full Rayleigh operator is asserted.

## 2. Interpolated `L2` control

Let

\[
 \theta_s=\frac{s+2}{4}
 \qquad\left(\frac32<s<2\right).
\tag{5}
\]

Real or complex Sobolev interpolation between `H^(s-2)` and `H^(s+2)` gives

\[
 \|u\|_2
 \le C_s
 \|u\|_{H^{s-2}}^{\theta_s}
 \|u\|_{H^{s+2}}^{1-\theta_s}.
\]

Using (2),

\[
 \boxed{
 \|u\|_2
 \le C_s
 \|fu\|_{H^s}^{\theta_s}
 \|u\|_{H^{s+2}}^{1-\theta_s},
 \qquad \frac32<s<2.
 }
\tag{6}
\]

For `s>=2`, (2) and `H^(s-2)->L2` instead give

\[
 \boxed{
 \|u\|_2\le C_s\|fu\|_{H^s}.
 }
\tag{7}
\]

These inequalities are global. The two profiles need not share a center,
width, or shape.

## 3. Product theorem

Let `u_delta,v_delta` be arbitrary smooth periodic scalar profiles satisfying

\[
 \|u_\delta\|_{H^{s+2}}
 +\|v_\delta\|_{H^{s+2}}
 \le C\delta,
\tag{8}
\]

\[
 \|fu_\delta\|_{H^s}
 +\|fv_\delta\|_{H^s}
 \le C\delta^2.
\tag{9}
\]

For every fixed vertical Fourier mode `n`, Cauchy--Schwarz gives

\[
 |\widehat{u_\delta v_\delta}(n)|
 \le C\|u_\delta\|_2\|v_\delta\|_2.
\tag{10}
\]

If `3/2<s<2`, (6) yields

\[
 \|u_\delta\|_2+\|v_\delta\|_2
 \le C_s\delta^{1+\theta_s}.
\]

Therefore

\[
 \boxed{
 |\widehat{u_\delta v_\delta}(n)|
 \le C_s\delta^{2+2\theta_s}
 =C_s\delta^{3+s/2}
 =o(\delta^3).
 }
\tag{11}
\]

If `s>=2`, (7) gives instead

\[
 \boxed{
 |\widehat{u_\delta v_\delta}(n)|
 \le C_s\delta^4
 =o(\delta^3).
 }
\tag{12}
\]

The bounds are uniform in the fixed output mode `n`.

## 4. Fixed toroidal blocks

For a toroidal block with fixed horizontal wavevector `(xi,eta)`, `xi!=0`,
and scalar vertical profile `u`, the exact linearization at `v0=f e1` is

\[
 Au=-i\xi f u
\tag{13}
\]

in its fixed horizontal polarization. Thus an individual `Y` residual of
order `delta^2` is precisely assumption (9), up to the fixed nonzero factor
`|xi|`.

Every quadratic interaction coefficient of two fixed horizontal toroidal
blocks is a fixed algebraic vector multiple of `u_delta v_delta`. Equations
(11)--(12) show that no such pair can cancel B218's nonzero order-`delta^3`
vertical-zero coefficient while both inputs remain `X`-small and retain
individual linearized residuals of order `delta^2`.

This includes different shrinking widths, different centers among all three
zeros of `f`, asymmetric amplitudes, noncompact profiles, and finite sums of
a fixed number of such pairs. It strictly contains the common-layer scaling
no-go in B220.

## 5. Why this does not close the larger support problem

The estimate does not apply if the new input-block residuals are themselves
canceled at leading order by other quadratic interactions. In that case
`||fu_delta||_Hs` need not be `O(delta^2)` even though the complete equation
at the block is small. A growing number of pairs or growing horizontal
frequencies can also invalidate the fixed finite algebraic constant used
after (13).

Therefore the next gate is not another choice of two passive vertical
profiles. It is an active same-block closure: extra modes must simultaneously

1. cancel the `(2,+-2)` half-target companions from B220;
2. cancel the order larger than `delta^2` linearized residuals of the new
   input blocks;
3. retain an order-`delta^3` fixed vertical coefficient at `(0,2)`;
4. close every newly generated output.

## 6. Truth boundary

- The weighted division lemma and product estimates are exact.
- The toroidal corollary is restricted to fixed horizontal blocks and
  individually `O(delta^2)` linearized residuals.
- Same-block nonlinear cancellation, growing horizontal frequency, poloidal
  blocks, and infinite support remain open.
- No stationary root, quartic theorem or counterexample, branch, trajectory,
  global regularity, Clay, or novelty claim is made.
