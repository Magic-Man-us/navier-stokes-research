# B249 draft: exact-dyadic compact trial

## Status

B249 freezes a fresh finite trial for the B247 normal-energy variational
principle.  It proves that the archived trial entries are exact dyadic data,
binds their ambient mode census, and proves containment of the exact nonzero
support.  The archived int16 trial passes its own nondirected survival gate.
It does not yet prove that the trial is injective, direct any Gram, or certify
a positive exact lower matrix.

The historical B248 153-column trial cannot be reconstructed exactly.  Its
summary NPZ omitted the trial, its 157-column precursor, the ordered mode
list, and a frozen generating runtime.  B249 therefore makes no unchanged-byte
claim about that object.  It generates and certifies a new candidate.

## 1. Exact trial encoding

Let `c=153`, `B=4096`, and let the archive contain

```text
q       int16[271616,153,2]
e       int16[67,153]
modes   int64[271616,2]
```

with `q[...,0]` the real numerator and `q[...,1]` the imaginary numerator.
For row `a`, column `c`, and block `b=floor(a/B)`, define

\[
 U_{a,c}
 =2^{e_{b,c}}\bigl(q_{a,c,0}+i q_{a,c,1}\bigr).
 \tag{1}
\]

Every component of `U` is therefore an exact dyadic rational.  The archive
stores the actual mode order used by the B245-generated trial.  Its 271,616
ambient rows are unique and equal as a set to

\[
 \{(n,m):-132\le n\le132,\ -512\le m\le512,
             \ n^2+m^2-5/2>0\}.
 \tag{2}
\]

Equation (2) is the ambient row census, not the nonzero support.  Exactly
215,072 encoded rows are nonzero and 56,544 are zero.  Thus the exact
mathematical support is the stored 215,072-mode subset of (2); in particular,
it is contained in `|n|<=132`, `|m|<=512`.  No claim that every row of (2)
belongs to the nonzero support is made.

The archive is 86,628,830 bytes with SHA-256

```text
cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688.
```

The raw integer-array hashes are

```text
q       a692eba6cf34b988acb99a41614e099b581e4075b941d45a10de53ff42cffa80
e       1d0480e80d5809fef006a6d508afe49a5b67901cdc953dd970b593e46c2294bd
modes   eb90b8c4da1d476e1decd43a6978a48beb9a53462e425a9e5689d051a32942d7.
```

Decoding (1) into little-endian complex64 is exact: the integer numerator has
at most 16 bits and multiplication by a binary power changes only its
exponent.  The canonical decoded C-order data hash is

```text
de840287dce8a47e94ec86366736ff25ebdb3e22f7c7ecdfa14c96a0bdffd700.
```

## 2. Unnormalized B247 form

The archive stores the unnormalized trial `U`.  With

\[
 D_Q(n,m)=n^2+m^2-5/2,
 \qquad V=D_Q^{1/2}U,
\]

B247's exact trial metric and source cross become

\[
 M_U=\beta^2U^*D_QU+(A_qU)^*D_Q^{-1}(A_qU),
 \qquad C_U=U^*K.
 \tag{3}
\]

Thus every diagonal weight in the finite Gram calculation is rational.  The
square root is only a change of coordinates used to identify (3) with B247;
it is absent from the intended directed reductions.

## 3. Finite-head replay

For the sealed binary DFT coefficients restricted to `|j|<=768`, the action's
exact mathematical support is contained in

```text
|n| <= 135,
|m| <= 1280.
```

The nondirected replay evaluates, for each horizontal shift
`ell in {+/-1,+/-2,+/-3}`,

\[
 (D_Q^{-1/2}A_qU)_{n+\ell,s}
 =\frac{i}{\sqrt{D_Q(n+\ell,s)}}
   \sum_m\left[m-\frac n\ell(s-m)\right]
   Q_{|\ell|}(s-m)U_{n,m}.
 \tag{4}
\]

The recorded replay rebuilds the source from the sealed B233, B234, B235,
B241, and B245 source bytes rather than persisting the earlier rounded source.
It also binds the B245 report and payload from which that implementation's
dependencies are validated.  Binary64 FFT, BLAS, solve, and eigensolve give

```text
metric minimum             0.978904333744135
metric maximum             1.0231588314618807
metric Gershgorin floor    0.8224523960614185
metric condition           1.0452081947052785
source-cross norm          13.80460875143927
solve residual             3.2875263528439706e-17
lower minimum              1.3245012774002082e-10.
```

The remaining seven lower eigenvalues are

```text
2.4256870272069423e-9
1.3514790784948913e-8
2.565241973265495e-8
2.8606699853237592e-8
6.698080286747197e-7
1.1085038025583134e-6
1.8973582691143422e-6.
```

The candidate passes the deliberately nondirected `1.2e-10` survival gate.
The unsealed predecessor experiment measured operator norm
`118.57743955909628` between the int16 archive and a fresh complex64
unnormalized trial.  That predecessor was not persisted, so the transition
norm is historical reconnaissance and cannot be replayed from this repository.
The archive's candidate positivity was recomputed from its decoded bytes; it
was not inferred from the transition norm or from the absent predecessor.

## 4. Updated analytic preflight

The decoded trial's nondirected basis norms are

```text
||D_Q^(1/2) U||             22,759,727.5699772
||U||                          576,746.6729428952
||m U||                     18,517,215.62365975
||n U||                     13,264,627.579869537.
```

Substitution into the B239/B242 moment formulas gives the prospective bounds

```text
||Delta T V||                 6.612101837314660e-8
||Delta C||                   7.118337763113758e-8
||Delta M||                   1.3376456214038394e-7
metric contribution           2.660166586348450e-13
cross contribution            2.0076705076559422e-14
total analytic contribution   2.860933637114044e-13.
```

These figures insert nondirected basis norms and are not a certificate.  They
consume about `0.216%` of the sampled lower margin.  After reserving half that
margin, the prospective finite-arithmetic allowance is

```text
6.593897050629901e-11.
```

## Scope boundary

B249 proves only the archive's exact dyadic representation, ambient mode
census, nonzero-support containment, and identity.  It records, but does not
promote to proof, the positive binary64 finite-head replay and the analytic
error preflight.  It does not
prove exact injectivity, a directed metric floor, a directed source cross, a
directed action Gram, a positive exact current-profile matrix, adjoint-kernel
absence, source compatibility, a stationary root, trajectory control,
Navier--Stokes regularity, or a Clay result.

The next gate is to stream outward error bounds for the five basis Grams and
the finite-head action Gram directly from the archived integers, then combine
them with the analytic coefficient bridge and a directed final 8 by 8 LDL.
