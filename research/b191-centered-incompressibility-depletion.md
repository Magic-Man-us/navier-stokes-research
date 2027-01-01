# B191 research record: centered incompressibility depletion

## Result

B191 adds a geometric fact absent from B190's scalar optimization. Near
fixed-direction Agmon saturation forces a field to be close, in both derivative
norms, to a constant polarization. Incompressibility then forces that dominant
polarization to have little derivative along itself, suppressing its self
advection. The resulting exact defect gives the safe uniform constant
`kappa=49/50`.

The proof uses the same explicit scalar periodic Agmon premise as B190. Its
primary-source bytes are not packaged or hashed. The vector use is local and
fixed-direction: choose a constant direction only after selecting a maximum
point. Both split fields are mean-zero; `w` need not be divergence-free for
Agmon, while `partial_e f=-div w` supplies the incompressibility input.

## Certified consequences

The corrected envelope is

```text
theta<=4kappa q^(1/4)sqrt(q-delta)-3q, kappa=49/50.
```

It proves `E'<=0` for
`EH/nu^4<=10546875*pi^4/23059204` and a closed continuation region
`EH/nu^4<=6250000*pi^4/5764801`. The centered estimate itself is non-strict:
at `x=alpha`, its two sides are both zero. Unlike B190, the equality endpoint
is still included because `q=delta` gives `theta=-3delta`, strictly below the
interior optimized envelope; for `q>delta` the depletion is strict. Thus the
product derivative is strictly inward at the boundary, and local smooth
existence enters the strict region.

The certified `49/50` is not asserted to be sharp. A floating exploration of
the two-variable defect is not a sharpness proof and is deliberately absent
from this packet.

## Boundary and next gate

The high-product envelope tends to `(49/50)^4`, while the scalar comparison
coefficient remains eventually positive. Therefore B191 is not an all-data
continuation result and provides no regularity, blowup, or Clay conclusion.

The next falsifiable analytic gate is a fully rigorous interval or resultant
certificate for the best constant in the explicit two-variable defect, or a
counterexample to any proposed sharpening. No numerical maximizer is promoted
to a theorem here.
