# B185 research record: genuinely 3D kinetic-fuel contact search

## Question

After B184 excludes the B182 state as the first nonnegative-gap contact, can a
genuinely three-dimensional shape-changing trajectory launched in the
certified B182 reference range produce the required earlier `F=0` contact?

## Objective repair

The first implementation optimized the older positive-production `q/zeta`
action and stopped when `E'<=0`. That was the wrong problem: B184's coordinate
is regular through `E'=0` and explicitly permits negative-production detours.
The final B185 pilot computes the normalized barrier gap

```text
sigma=log(E/E0),
g=F/C0=nu^3 E'/(gamma E0 E^2)-(1+sigma),
```

at every sampled state, including states with `E<E0`. On each nonnegative
enstrophy excursion after the latest crossing of `E=E0`, it additionally
computes

```text
b=nu^3 E'/(gamma E0 E^2(1+sigma)),
kappa=gamma E0[H(t0)-H(t)]/(2nu^4),
Y=log(1+sigma),
J=Y-kappa.
```

It retains the full horizon through negative production, resets `kappa` at
each interpolated return through `E=E0`, and separately records the first
observed global and nonnegative-`sigma` upward `g=0` brackets. The legacy
`zeta` value is diagnostic only.

## Branch calibration

The original amplitude range had `E0/nu^2` between millions and hundreds of
millions, far outside the B182 reference branch. B185 normalizes every shape
to a stratified log schedule

```text
0.1<=rho=E0/nu^2<U,
U=6141946279742773657600000000000
  /1531093146204250943738539293717
  approximately 4.011477874464618.
```

Binary64 rounding of `U` is already the greatest binary64 value strictly
below the exact rational. The last scheduled value is one additional safety
ULP below it, so direct field recomputation also remains strictly below `U`.
Launch gap and post-launch gain are stored separately so a static `t=0` score
cannot masquerade as dynamical improvement.

## Pilot

The frozen run used `64` deterministic shapes, `N=20`, strict
`abs(k_i)<N/3` dealiasing, `nu=0.01`, `dt=5e-4`, `40` steps, and `16` worker
processes. The four closest launch gaps were replayed at `N=26` and at
`dt=2.5e-4` for the same horizon. A serial replay produced byte-identical
candidate, refinement, and truth payloads after excluding only the declared
worker-count configuration field.

In viscosity-scaled time the horizon is only `tau=nu*T=2e-4`, so this is a
launch and very-short-time screen. The stratified design also pairs each
random shape with one `rho`; it does not optimize `rho` independently for
every fixed shape.

Observed results:

```text
rho range:                              0.10000000000000003 .. 4.011477874464617
sampled global g>=0 contacts:           0 / 64
sampled nonnegative-sigma contacts:     0 / 64
returns to E=E0:                   0 / 64
positive-sigma excursions:         0 / 64
best launch and global maximum g/C0:    -14.265078659415183  (candidate 63)
best post-launch global gap gain:       -0.0003429095738116672
maximum J=Y-kappa:                 0
post-launch nonnegative-excursion: absent for all candidates
final sigma range:                 -0.0020688679809978652 .. -0.001285470826296335
maximum kinetic-energy increase:   0
maximum edge enstrophy fraction:   8.394709295740642e-21
```

For the four refinements, both global and nonnegative-`sigma` contact flags
agreed. Spatial final-`sigma`
differences were at most `3.34e-16`, timestep differences at most `1.78e-15`,
and refined edge enstrophy stayed below `8.40e-21`.

## Decision

This is a negative low-bandwidth screen, not a theorem. At B182-compatible
launch scale, every sampled eight-mode ladder immediately loses enstrophy,
never enters the B184 positive-sigma excursion, and moves its global gap
farther below zero after launch. The next search should not spend more
computation on this low-mode family. It should optimize the launch
stretching-to-dissipation shape ratio and `rho` analytically for every fixed
shape, extend the viscosity-scaled horizon, then either import the B182
concentration mechanism into a genuinely 3D, higher-bandwidth connected
network or prove that an identified bounded-bandwidth class with `rho<U` must
have `E'<0`.

B185 proves no trajectory enclosure, continuous event ordering, first-contact
absence, finite-family no-go, continuation, blowup, global regularity, or Clay
result.
