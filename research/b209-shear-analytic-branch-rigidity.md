# B209 research record: local analytic shear-branch rigidity

## Result

B209 closes the local real-analytic branch question at the two-shell shear

```text
v0 = (cos(z) + cos(2z)) e1.
```

The packet proves the streamwise-kernel theorem internally rather than
depending on mutable B208 artifacts. It then classifies every exact
`x`-independent nonlinear eigenstate with nonzero `beta` using the planar
energy and enstrophy identities. Since the base Rayleigh quotient is `5/2`
and the planar Stokes spectrum consists of sums of two integer squares, shell
`3` is absent and no such state exists in the maximal local spectral gap
`2<lambda<4`.

Banach-norm real-analytic coefficient induction kills every nonzero
streamwise Taylor coefficient. Norm convergence turns that formal statement
into actual `x`-independence, and the spectral window then forces `beta` to
vanish pointwise near the base.

## Material distinction

For `v=(U,q)` with `q!=0`, the pairings prove

```text
L q = lambda q.
```

They do not prove `L U = lambda U`. The global Rayleigh quotient supplies only
the scalar mean identity for `U`. The certificate includes an exact
multishell `U` with quotient `2` to prevent future packets from silently
promoting the planar conclusion to the full state. That witness is not
claimed to solve the nonlinear eigenstate equation.

When `q=0`, the nonlinearity vanishes and nonzero `beta` does force `U` onto a
single shell. This separate case is essential to the spectral-window
exclusion.

## Stronger smooth-jet result

The coefficient induction remains valid to every finite order for a
`C-infinity` branch, so the streamwise part is flat. After projecting the
exact equation to streamwise frequency zero, the only discarded nonlinear
term is quadratic in that flat remainder.

If `beta` had a first nonzero jet and the planar field had a first nonzero jet,
the two planar pairing identities would force that jet onto the nonexistent
shell `5/2`. If the planar field were itself flat, the streamwise equation
would force the first `beta` coefficient times the nonzero base defect to
vanish. Therefore every derivative of `beta` is zero.

This does not upgrade smoothness to analyticity. A genuinely flat smooth
branch remains logically possible.

## Next falsifiable gate

The next local gate is quantitative rather than formal: prove a lower bound
for the streamwise linearized operator strong enough to compare a flat
remainder with its quadratic forcing uniformly across all streamwise blocks.
Such a bound would have to control the high-frequency loss near the zeros of
the shear. Kernel triviality alone does not provide it.

Alternatively, construct a flat smooth branch by solving the singularly small
streamwise equation. Either outcome would decide whether B209's jet flatness
can be promoted to smooth pointwise rigidity.

## Boundary

The packet proves no flat-branch exclusion, no uniqueness of `beta=0`
deformations, no classification of nonlocal states, no uniform residual gap,
no continuation, no global regularity, no Clay result, and no
literature-novelty claim.
