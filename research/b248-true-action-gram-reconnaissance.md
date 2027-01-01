# B248 true-action Gram reconnaissance

## Result

B248 proves the exact bookkeeping needed to replace a cyclic vertical action
by the intended action on the integer Fourier lattice. For a finite trial map
`V` supported on the signed 8192 grid, write

```text
Yc = T_cyclic V
D  = P_S T_infinity V - Yc
W  = (I-P_S) T_infinity V.
```

Here `T=D_Q^(-1/2) A_q D_Q^(-1/2)` uses the B246 `+i` Fourier-entry
convention. B233's adjoint transport is `-T` and therefore uses `-i`; the
global sign change leaves all action Grams below unchanged.

Then

```text
(T_infinity V)*(T_infinity V)
  = Yc*Yc + Yc*D + D*Yc + D*D + W*W.
```

The exterior Gram `W*W` is positive semidefinite. The complete retained
correction `Yc*D + D*Yc + D*D` is indefinite in general, so the old cyclic
metric and the analytic metric have no automatic Loewner order.

An exact rational length-two convolution sentinel reconstructs

```text
G_linear - G_cyclic = [[0,-1],[-1,0]].
```

Its quadratic values are `+2` on `(1,-1)` and `-2` on `(1,1)`. This prevents
the retained cyclic correction from being silently assigned a favorable
sign.

## Expanded-output certificate direction

For

```text
S_R = [-4096-R, 4095+R]
Y_R = P_(S_R) T_infinity V
W_R = (I-P_(S_R)) T_infinity V,
```

orthogonality gives

```text
G_infinity = Y_R*Y_R + W_R*W_R.
```

If directed analytic estimates prove `||W_R|| <= epsilon_R`, set

```text
M_infinity = beta^2 V*V + (T_infinity V)*(T_infinity V)
M_minus = beta^2 V*V + Y_R*Y_R
M_plus  = M_minus + epsilon_R^2 I.
```

Then

```text
M_minus <= M_infinity <= M_plus
```

and the usable B247 lower certificate is

```text
L_(V,infinity) = beta [D_P + C_V* M_infinity^-1 C_V],

beta [D_P + C_V* M_plus^-1 C_V]
    <= L_(V,infinity)
    <= Herm(F).
```

The `M_plus` direction is essential. `M_minus` produces an upper comparison
for the finite-trial matrix `L_(V,infinity)` only; it does not upper-bound the
full `Herm(F)`.

## Why a profile-tail number was insufficient

If a trial has mass at `m=4095`, the resolved profile shift `r=1` exits to the
true mode `4096`; cyclic convolution folds that output to `-4096`. This is
controlled by a low Fourier coefficient, not by the high-frequency profile
tail. B239's outside-grid theorem assumed input support far from this boundary,
and B242's retained bridge assumes `|m|<=224`. Neither theorem directly
controls `T V` for a trial extending to the Nyquist edge.

The full first-action Gram already includes exterior reentry through the
adjoint in `W*W`. Adding a separate reentry term after computing the full Gram
would double-count it.

## Headline compact-trial checkpoint

The stronger nondirected replay first hard-truncated the rank-153 trial basis
to

```text
|m| <= 512
active rows = 271,616.
```

It then used the stored finite DFT coefficients but placed every convolution
output at its true integer `Z` frequency rather than wrapping it cyclically.
The sampled values were

```text
full cyclic lower minimum                 1.35639077508740517e-10
compact Z-convolution lower minimum       1.35639077534495768e-10
lower-minimum delta                       2.57552506488159234e-20

compact metric minimum                    0.984603717235040143
compact metric maximum                    1.01582251943540913
metric-change spectral norm               1.81084087191450872e-10
source-cross change spectral norm         3.06808685982528185e-19
```

The run used 369.63 seconds wall time, 2,168.15 user CPU seconds, 44.79 system
CPU seconds, 56,037,836 KiB peak RSS, and zero process swap.

The scratch identities supplied with the run were

```text
script  895ce5eb1b40903d2317faa92f0efa1bc89f182ecd48c8d79d19ad01cc89604c
NPZ     bdfb96d4623b087f3ed55d796e16b82d7d4a38e2afc2fc766bdaa074fa5f2cf0
```

These hashes are recorded facts, not sealed dependencies: neither scratch
file is persisted in this checkpoint.

## Preceding full-grid diagnostic

The earlier rank-153 calculation retained the full sampled vertical support.
Replacing cyclic output placement by noncyclic `Z` placement, while still
using the finite DFT coefficients, gave

```text
cyclic metric endpoints                   0.9846037172335281
                                           1.0158225194338335
Z-convolution metric endpoints            0.9846037172350404
                                           1.0158225194354091
cyclic lower minimum                      1.35639077508740517e-10
Z-convolution lower minimum               1.35639077534777216e-10
lower-minimum delta                       2.6036698852237091e-20
metric-change spectral norm               1.8108398562988323e-10
```

The basis shell-Gram spectral norms were

```text
|m| > 3968   3.910694558140222e-18
|m| > 4080   4.317140735556503e-19
|m| > 4090   1.8393561198092262e-19
```

That run used 382.87 seconds wall time, 2,304.01 user CPU seconds, 53.93
system CPU seconds, 56,038,628 KiB peak RSS, and zero process swap. Only the
abbreviated scratch identities `224f...7724` and `995d...ec1` were available.

The small observed Nyquist shell mass explains the small sampled change, but
does not replace an analytic proof.

## Certificate design

The persisted report uses strict, frozen Pydantic v2 output models with
unknown fields forbidden and instance revalidation enabled. The boundary is
the report JSON: dependency bytes, exact theorem strings, rational sentinel,
both numerical records, and all negative scope flags are validated together.
The payload digest rejects coherent numerical cotampering.

The direct dependencies are the current sealed B239, B242, and B247 source and
report artifacts plus the B247 and B248 proof drafts. No existing public schema
is changed; B248 adds a versioned `b248-true-action-gram-boundary-v1` report.

The tests reconstruct the rational Grams, both signs, dependency hashes,
sampled deltas, runtime facts, strict schema, payload identity, and truth
boundary. The module performs no network, database, or external process work.
Its only side effect is the explicit CLI write to the requested report path.

## Truth boundary

B248 proves:

- the cyclic-to-`Z` action and Gram decomposition;
- indefiniteness of the retained correction in general;
- positive semidefiniteness of the exterior-output Gram;
- the expanded-window `M_plus` lower-certificate direction;
- an exact rational sign sentinel.

B248 records without promoting to proof:

- a positive binary64 finite-DFT compact-trial result;
- the preceding full-grid unaliasing diagnostic.

B248 does not prove:

- that the finite DFT coefficient profile equals the intended infinite
  analytic B234 profile;
- a directed action Gram or directed final eight-by-eight matrix;
- persistence or independent replay of either scratch calculation;
- positivity of the exact current-profile lower matrix;
- triviality of the current adjoint kernel;
- external source compatibility, a nonlinear stationary root, trajectory
  control, Navier--Stokes regularity, or a Clay result.

## Next falsifiable gate

Freeze the compact `|m|<=512` trial bytes, enclose its true analytic Fourier
coefficients and source cross with outward-directed arithmetic, compute the
finite expanded-output Gram, and bound the remaining `Z` output tail by
`epsilon_R`. A directed positive LDL certificate for

```text
beta [D_P + C_V* M_plus^-1 C_V]
```

would close the B247 current-profile invertibility gate.
