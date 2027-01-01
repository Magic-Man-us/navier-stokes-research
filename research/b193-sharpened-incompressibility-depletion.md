# B193 research record: sharper incompressibility depletion

## Result

B193 upgrades B191's certified fixed-direction incompressibility depletion
factor from `49/50` to `97/100`. The proof is an exact rational contradiction
on B191's two defect branches, not a numerical optimization. The sealed
certificate verifies B191's six artifact roles and invokes B191's standalone
verifier, retaining its B190 transitive closure.

The resulting closed continuation threshold is

```text
EH <= 100000000*pi^4*nu^4/88529281.
```

The central estimate remains globally non-strict. Its strictness is confined
to `x>alpha`; the `x=alpha` endpoint is separately below the interior envelope
maximum. That distinction is necessary for the equality-endpoint continuation
argument.

## Exact gate

With `k=97/100`, `d=1-k^4`, and `e=1-k^2`, the gate is:

```text
g>=k => r<=d,
rs<=e^2 via e^2-r(d-r)/(1-r)=(r-e)^2/(1-r),
h<=2k sqrt(d)+sqrt(e)(k^2+sqrt(d))
   <=9462394/9765625 <94626669/97656250 < 97/100.
```

The reported square-root enclosures are themselves checked by rational squares.
The certificate also reconstructs all generalized optimizer thresholds and
rejects altered defect rationals, altered truth flags, artifact path/hash
changes, missing own artifacts, and a copied-root mutation of a B191-only
transitive dependency.

## Scope boundary

This is an exact, nonsharp depletion and small-data continuation packet for the
specified periodic unforced setting. It is not evidence for arbitrary data,
does not produce an extremizer or a singularity, and makes no Clay conclusion.
