# B207 research record: shear eigenstate bifurcation obstruction

## Result

B207 examines the singular `beta=0` boundary of the instantaneous nonlinear
eigenstate equation

```text
N(v)=beta*(L-E/H)*v.
```

At a multishell coordinate shear `v0=f(z)e1`, the horizontal-zero projection
of the complete linearized nonlinearity vanishes for every mean-zero
divergence-free perturbation. The multishell spectral defect `g0` is nonzero,
so `g0` cannot lie in the linearized range. Every differentiable eigenstate
curve through the shear therefore has `beta'(0)=0`.

The derivative is not surjective or transverse in the usual implicit-function
sense. Its horizontal-zero range gains only `span(g0)` from the beta
parameter, while infinitely many horizontal-zero `e2` directions remain
missing. The result is an obstruction to a linear branch, not a branch
existence or full branch exclusion theorem.

## Stronger local geometry

Horizontal wavevector conservation gives the exact identity

```text
Pi0 N(v0+w) = Pi0 N((I-Pi0)w).
```

After pairing with `g0` and shrinking a precise `H^(s+2)` neighborhood for
`s>3/2`, every nearby exact eigenstate satisfies

```text
abs(beta) <= C(v0,s) * norm((I-Pi0)(v-v0), H^(s+2))^2.
```

This proves quadratic tangency without claiming a uniform constant. A
quadratic branch remains possible only if its first perturbation lies in the
nonhorizontal kernel of `DN(v0)` and its self-interaction satisfies the full
vertical coefficient gate.

## Exact second-order witness and its failure

For `f=cos(z)+cos(2z)`, exact rational convolution gives

```text
lambda0 = 5/2
g0 = (-3/2 cos(z) + 3/2 cos(2z)) e1.
```

The packet constructs a real Hermitian divergence-free perturbation from two
opposite-horizontal mode pairs. Its horizontal-zero quadratic forcing equals
`g0` exactly. This demonstrates that the horizontal projection itself does not
exclude `beta=O(epsilon^2)`.

The same exact computation gives

```text
(DN(v0)h)_(1,0,2) = (-3i/5, 0, 3i/10).
```

Thus the witness is not a branch tangent. It fails the first-order kernel
condition and is recorded only as a quadratic forcing witness.

## Next falsifiable gate

For every streamwise horizontal block `(xi,eta)` with `xi!=0`, first search for
a nonzero periodic solution of

```text
f*(W''-(xi^2+eta^2)*W)-f''*W=0.
```

For any resulting full divergence-free kernel element `h`, test whether one
real `b>0` makes `Pi0 N(h)=b g0`, including all absent vertical outputs and the
transverse `e2` component. Then test whether `b g0-N(h)` lies in the remaining
range of `DN(v0)`. Failure at any one of these stages is a rigorous local
no-go for that shear and kernel block. Success still leaves higher orders and
history persistence.

## Relation to B205

For an equality interval, `beta=2nu`, so a positive quadratic branch would
require `nu=O(epsilon^2)`. B205's lower-viscosity saturation is compatible with
approach to the singular beta-zero locus, but it is not evidence that such a
branch exists. B205 checks a stronger finite prefix of the interval history,
does not impose this local kernel calculation, and uses a fixed shell-two mass
slice that excludes the explicit coordinate-shear witness.

Amplitude scaling also prevents an ungauged positive beta gap:
`F(c v,c beta)=c^2 F(v,beta)`. B205 fixes an amplitude coordinate, so its
bounded-search result and this scaling statement have different scopes.

## Boundary

The packet establishes no nonzero branch, no exclusion of a quadratic or
flatter branch, no uniform residual gap, no equality interval, no trajectory
history, no infinite-support rigidity, no continuation, no global regularity,
no Clay result, and no literature-novelty claim.
