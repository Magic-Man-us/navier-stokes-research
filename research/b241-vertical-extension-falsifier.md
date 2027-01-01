# B241 vertical-extension falsifier

## Decision

Stop treating alternating rectangular cutoffs as positive convergence
evidence. On the coherent odd branch, finite-window minima move as the cutoff
changes. The equal-step Ny=17, Nz=(128,160,192,224) schedule passes every
reliability gate but fails strict total decay at its last step:

~~~text
1.2210010015e-4
1.2078146190e-4
1.1932236240e-4
1.2036224270e-4.
~~~

The 192-to-224 total ratio is 1.0087148820. The failure is not explained by a
reflection-branch switch: every row selects odd parity, the selected gap stays
above 9.84, the opposite-parity ratio stays above the frozen lower bound, and
the last low/high/full overlaps are 0.9999253, 0.9992843, and 0.9998429.

## Why this is stronger than selecting a favorable subsequence

The sparse rows 128,160,192 decrease, but omitting 224 would hide the next
rebound. The earlier step-16 pilot separately rebounded from 144 to160.
Therefore the appearance of monotonicity depends on the sampling schedule.
Without a proved envelope or compactness theorem, selecting running minima is
not evidence for a cofinal limit.

The endpoint does improve some components relative to B240:

~~~text
horizontal ratio  0.9909280118
vertical ratio    0.7626780020
total ratio       0.9857669449
~~~

The mechanism is component exchange. Vertical leakage falls 23.7%, but
horizontal leakage returns and leaves total only 1.42% below baseline. B238
and B240 already showed the opposite exchanges on different rectangle legs.
B241 now demonstrates that alternating them does not automatically create a
monotone path.

## Exact tail at the enlarged rectangle

B239's formula was generalized to recompute its signed omitted-shift geometry
from the actual vertical support. At Nz=224 the starts are 3872 and3873, not
the B239-specific 3968 and3969. For Ny=17 the exact rational bound is
approximately 6.9429196017e-149, is strictly below 1e-148, and has digest

~~~text
1c22b9a8db612d28d0f8cc6ffffcecdc2a00aad1604afbb10c7612df3b678148.
~~~

This exact theorem covers every B241 row outside the signed grid. It does not
compare retained analytic coefficients with the 96-term sampled binary64 DFT
coefficients.

## Pivot

The next theorem target is the retained-grid operator comparison. A useful
certificate must enclose, on the sealed finite candidate support, the
difference among:

1. the infinite analytic B234 profile;
2. the exact profile induced by the 96-term heat series;
3. the sampled binary64 FFT coefficients used by B234--B241.

Combined with the exact outside-grid tail, that would turn the finite
candidate's computed residual into a full analytic-operator residual
enclosure. It would still not prove an adjoint kernel; a residual lower than a
positive singular margin or a separate compactness argument would remain
necessary.

B241 is a negative finite checkpoint, not a Navier--Stokes regularity result.
