# B187 research record: the near-saturation portal

## Question

B184 proved that the B182 target cannot be the first nonnegative-gap contact,
but left open a preimage containing an earlier contact. How constrained must
that earlier contact be?

## Reformulation

Let `t0` be the last time the assumed trajectory has `E=E_ref`. From `t0` to
the first subsequent zero `tau` of `F`, one has `sigma>=0` and `F<=0` by
definition. The B184 kinetic-fuel calculation therefore applies as a local
final-arc lemma; it needs neither a global first-contact hypothesis nor
monotone enstrophy.

At `t0`, either `F=0`, which forces `(sigma,theta)=(0,1)`, or `F<0` and the
first later zero exists by continuity. Exact inherited bounds on
`E_ref/nu^2`, together with a certified Machin lower bound for pi, reduce the
entire available final-arc fuel to less than `9/32`.

## Exact gate

The elementary factorial inequality

```text
n!>=2*3^(n-2), n>=2,
```

gives a rational exponential upper bound on `0<=x<3`. It closes both sides of
the portal:

```text
exp(9/32)<=2459/1856<4/3,
exp(1/3)<=67/48,
```

so the first zero after `t0` must occur strictly before the B182 target and
satisfy

```text
0<sigma<1/3,
theta>64/67>19/20.
```

Including the possible zero at `t0`, every smooth B182 preimage must therefore
pass through a canonical contact with

```text
0<=sigma<1/3,
theta>19/20.
```

This turns B184's broad "earlier contact" branch into a narrow near-saturation
portal. The next falsifiable gate is to construct such a portal trajectory or
exclude it by a local dynamical obstruction.

## Evidence and boundary

The builder invokes B184's own summary verifier, reparses its certificate, and
inherits the exact reference bound only after the full B184 dependency closure
passes. The B187 summary separately hashes all six B187 artifacts and its
verifier replays B184 again.

This is a conditional necessary condition only. It proves neither preimage
existence nor nonexistence, constructs no dynamics, and proves no continuation,
regularity, blowup, or Clay theorem.
