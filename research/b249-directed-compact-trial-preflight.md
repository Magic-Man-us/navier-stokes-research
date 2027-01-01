# B249 directed compact-trial preflight

## Status

This note began as the first error budget for promoting B248's compact
153-column binary64 trial to the intended infinite B234 analytic profile.
Sections through the fresh-trial attempt are historical and do not certify
that unpersisted predecessor's bytes.  The later selected exact archive does
certify its own bytes, ambient census, and nonzero-support containment.  It
does not certify the finite Grams, solve, or final eigenvalue.  The analytic
coefficient bounds below are directed; the basis norms inserted into them are
still nondirected binary64 measurements.

The B248 trial is hard-truncated to

```text
|n| <= 132
|m| <= 512
columns = 153
ambient rows = 271,616
```

Its noncyclic finite-DFT metric has sampled spectrum

```text
[0.9846037172350406, 1.0158225194354091]
```

and its sampled lower-matrix minimum is

```text
1.35639077534516990e-10
```

after also deleting all finite-DFT profile shifts with `|j|>768`.  The latter
changes none of the eight displayed lower eigenvalues relative to the compact
full-DFT calculation.

## Directed analytic-profile inputs

For each horizontal shift `p=1,2,3`, B242's exact-sample and directed-FFT
machinery supplies coefficient-error moments on `|j|<=768`.  Combined with
B239's exact geometric tail and B242's heat truncation, the basis-specific
normalized action estimate has the form

```text
||Delta T V||
<= 5.726686965542795e-17 Z
 + 4.904818657318194e-15 Y
 + 3.711335367598069e-25 Z
 + 1.927420167572425e-22 Y
 + 1.56e-46 Z
 + 3.99e-44 Y,
```

where

```text
Z = ||m D_Q^(-1/2) V||,
Y = ||n D_Q^(-1/2) V||.
```

The prefactor is `2 sqrt(2/3)`: the input diffusion weight is already inside
`Z,Y`, and the remaining output factor is
`||D_Q^(-1/2)||<=sqrt(2/3)`.  Replacing it by `2/3` would be incorrect for
these basis-weighted norms.

The nondirected replay measured

```text
||V||                         22,759,661.36488424
||D_Q^(-1/2) V||                576,746.0531141602
Z                            18,517,135.625045445
Y                            13,264,625.575686488
```

Substitution gives the prospective directed caps

```text
coefficient action error       6.612100139819853e-8
profile tail action error      2.563523015022696e-15
heat truncation action error   5.316525590503798e-37
total ||Delta T V||            6.612100396172156e-8
```

The compact source-cross comparison requires only profile shifts through
`|j|<=513`.  The corresponding B242 coefficient census gives

```text
||Delta f|| <= 3.127602358695934e-15,
||Delta C|| <= 7.118317056793267e-8
```

after multiplication by the measured `||V||`.

## Propagation to the variational lower matrix

Using

```text
mu = 0.9846037172350401
||C|| = 13.804150445936822
||T_bin V|| <= sqrt(1.0158225194354091)
```

and the exact difference between binary64 `beta` and `10^-8`, the prospective
analytic metric error is

```text
||Delta M|| <= 1.332841072040734e-7.
```

Resolvent perturbation then gives

```text
metric contribution to final L   2.619840500020698e-13
cross contribution to final L    1.995977293377423e-14
beta contribution                 4.080616545475921e-23
total analytic contribution       2.819438229766502e-13
```

This is about `0.208%` of the sampled positive margin.  Therefore the
analytic-profile bridge is no longer the apparent obstruction, provided the
four measured basis Grams receive outward enclosures at essentially the same
scales.

Reserve half of the observed margin for all finite arithmetic.  After the
analytic allowance, the remaining additive final-matrix budget is

```text
6.753759494427124e-11.
```

A conservative fail-closed allocation is

```text
finite metric enclosure       <= 1e-5
finite source-cross enclosure <= 5e-5
solve and 8x8 eigen enclosure <= 1e-11.
```

With `mu>=0.9846` and `||C||<=13.805`, this allocation would leave more than
`2.35e-11` unused inside the half-margin reserve and would target a certified
lower eigenvalue above approximately `9.1e-11`.

## Finite arithmetic gate

The next certificate must freeze one exact dyadic compact trial and direct:

```text
V*V,
(D_Q^(-1/2)V)*(D_Q^(-1/2)V),
(mD_Q^(-1/2)V)*(mD_Q^(-1/2)V),
(nD_Q^(-1/2)V)*(nD_Q^(-1/2)V),
(T_bin V)*(T_bin V),
V*f,
M X-C,
lambda_min(beta[D_P+C*X]).
```

The solve must be certified from its residual,

```text
||M^(-1)C-X_hat|| <= ||C-M X_hat|| / mu,
```

and the final Hermitian eigenvalue must use an outward norm enclosure and
Weyl's inequality.  NumPy's reported solve residual and eigensolve are not
directed evidence.

At this initial preflight stage the compact basis itself was not persisted.  A
digest of a generation script does not specify the 271,616 by 153 dyadic
matrix when threaded BLAS reductions are not reproducible.  The later exact
archive below closes that persistence gap without retroactively changing the
status of the historical B248 run.

## Source-only moment experiment

A separate scout removed the sixteen problem-specific primal/dual seed
columns and retained only the source transport orbit followed by two weak
normal-residual enrichments per iteration.  This tests a cleaner block-Krylov
or matrix-valued Gauss-quadrature interpretation.

The source-only lower matrix began with three negative eigenvalues.  At the
last completed displayed row, 166 columns after sixteen displayed iterations,
the three minima were

```text
-2.71325142e-9
-2.42834324e-9
-2.18935229e-9.
```

The run was stopped before the expensive unaliasing phase and before
evaluating the final two appended columns.  This is not a theorem or a
source-only no-go.  It shows that the pure moment route converges much more
slowly than the retained problem-specific seed and is not the shortest
current certification path.

## Fresh exact-dyadic trial attempt

The historical B248 trial cannot be recovered exactly.  Its NPZ contains
summary Grams and a `157 by 153` whitening transform, but not the 271,616 by
153 trial, its precursor, its ordered modes, or a frozen generating runtime.
The scratch script also changed after that NPZ was written.  Consequently
B249 must certify a freshly generated trial and must not claim byte identity
with the B248 reconnaissance.

A fresh run with

```text
--compact-512 --profile-768 --persist-trial
```

reproduced the five-step positive crossing and the compact finite-DFT lower
minimum `1.35639077534516990e-10`.  It then rounded the active normalized
trial to little-endian complex64, making every stored component an exact
dyadic number.  The rounding perturbation had sampled operator norm

```text
0.5777264175054335
```

against `||V||=22,759,661.36488424`, a relative scale of approximately
`2.54e-8`.  This is only a locator: large cancellation means that the rounded
trial's own action and final lower matrix must be recomputed before it can pass
the candidate gate.

The temporary frozen files are

```text
normalized trial    332,458,112 bytes  SHA-256 444e9e1a9d97f89e0dc712e109ae92cbb913f5cec43b7b1c614a8ef7a90093b4
modes                  4,345,984 bytes  SHA-256 9bef27ade3c3bead0bd26a6f0967c86b86808826c31da8c15b7b87fe64c58f31
sampled source        17,383,552 bytes  SHA-256 73247119408ee4c3a8f7c6146430db1b7c317216e3c244d8c1c4f8193a983057
unnormalized trial   332,458,112 bytes  SHA-256 cb8620415db376d16d2e4c7674f9bd6662805ae48d3e914c4365a0062fdffb44
verbatim log                            SHA-256 f8452e32b8d0ea22e3df04e5a17e381b0f6a0f8f9b61d0808bf0bbaa7629b3df
generation script                       SHA-256 b78ad44ae912e3a0c75d42250b5c79cc32396789c929b295b2c6775c9a3c6b0c
```

The unnormalized trial is obtained by rounding
`D_Q^(-1/2) V_complex64` once more to complex64.  Treating it as the
normative trial `U` permits the B247 metric

```text
beta^2 U*D_Q U + (A U)*D_Q^-1(A U)
```

to use rational diagonal weights and avoids normalization-square-root error
inside the finite Gram reduction.  These `/tmp` files were intermediate
generation products and are not part of the repository certificate.  Their
hashes record historical reconnaissance, not a repository-replayable
transition.  The next subsection records the selected repository artifact.

## Selected exact archive and replay

A second block quantization stores real and imaginary int16 numerators with
one power-of-two exponent for each 4,096-row by one-column block.  Its decoded
entries remain exact dyadics.  The unsealed predecessor experiment measured
operator norm `118.57743955909628` for the transition from the absent
complex64 unnormalized trial.  That scalar is not replayable from the
repository and is not certificate evidence.  The complete finite-head action
and lower matrix were instead recomputed from the decoded archive.

The canonical artifact is

```text
research/runs/b249-directed-compact-trial/b249-trial.npz
bytes    86,628,830
SHA-256  cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688
```

It includes the actual B245-generated mode order rather than asserting a false
lexicographic order.  The validator proves that the ambient rows are unique and
equal as a set to the complete high-space rectangle `|n|<=132, |m|<=512`.
Exactly 215,072 encoded rows are nonzero and 56,544 are zero, so the trial's
exact support is a contained subset of that census, not the whole rectangle.
The decoded C-order data hash is
`de840287dce8a47e94ec86366736ff25ebdb3e22f7c7ecdfa14c96a0bdffd700`.

The repository-owned replay rederived the binary64 source from the sealed
B233/B234/B235/B241/B245 source bytes and evaluated all high rows in the exact
output-support enclosure `|n|<=135, |m|<=1280`.  It found

```text
metric spectrum          [0.978904333744135, 1.0231588314618807]
metric Gershgorin floor   0.8224523960614185
metric condition          1.0452081947052785
source-cross norm         13.80460875143927
solve residual            3.2875263528439706e-17
lower minimum             1.3245012774002082e-10
survival gate             1.2e-10
verdict                    PASS.
```

The archived int16 exact-byte candidate therefore passes its own nondirected
survival gate.  No claim is made that the unpersisted complex64 predecessor or
its transition is repository-replayable.  The replay remains nondirected
binary64 evidence; in particular, its sampled metric floor does not yet prove
exact injectivity.

The new basis norms change the prospective analytic bounds only slightly:

```text
||Delta T V||                 6.612101837314660e-8
||Delta C||                   7.118337763113758e-8
||Delta M||                   1.3376456214038394e-7
total final analytic error    2.860933637114044e-13
remaining half-margin budget  6.593897050629901e-11.
```

The strict report payload is
`071608afcd7bf06769b0564da2d65c98f75dc32425860ab3b3425711db02d1b7`;
the report SHA-256 is
`c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043`.
Nine focused tests, including the full replay, pass in 28.42 seconds with
8,947,140 KiB peak RSS and zero process swap.

The repaired B249 artifact received an independent hostile GO.  The complete
B233--B249 chain then passed all 158 tests in 235.93 seconds (`3:56.28` wall),
with 19,547,720 KiB peak RSS and zero process swap.

## Scope boundary

Nothing in this note is a directed positive-matrix certificate.  It proves no
current-profile invertibility, adjoint-kernel result, source compatibility,
stationary root, trajectory control, Navier--Stokes regularity, or Clay
solution.  Its contribution is a quantitative falsifiable target: the
analytic-profile error appears two orders of magnitude below the finite
arithmetic budget, so the next attempt should attack the exact dyadic trial
and Gram reductions rather than enlarge the Fourier rectangle.
