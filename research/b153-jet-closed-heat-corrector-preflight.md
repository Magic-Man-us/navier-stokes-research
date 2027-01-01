# B153 jet-closed heat-corrector preflight

Date: 2026-08-30
Status: exact boundary implemented; directed tube open
Scope: exact stress test of the B152 finite/tail split and theorem design for
a jet-closed, modewise heat-corrected reachable tube; no reachable residual
budget or endpoint theorem

## Question

B152 proposed the 66-mode split

```text
F66=supp(U0) union {+/-r_d: |d|<=5}
```

and the scalar tail inequality

```text
eta'+D_H<=2C(z)_+ eta+G_H(z)^2.
```

B153 asks whether this split and Young relaxation retain enough of the exact
launch geometry to support the B151 actual-history residual budget. The
frozen-launch scale test exposes a structural loss: pointwise Young relaxation
discards the zero initial tail-energy derivative and replaces the true
`O(t^2)` onset by an `O(t)` comparison onset. Multiplying the launch forcing
by the whole horizon gives a scale more than 3,500 times the launch-energy
cap, but this is not a lower bound for a time-resolved forcing integral and
does not reject every `F66` Young tube.

The next open design candidate identified here has 680 dynamic modes and one
6,810-row modewise heat corrector.

## Conventions and canonical support serialization

Retain

```text
k0=(-338,1690,0),
e=(0,0,1),
r_d=k0-d e,
lambda=2970344,
T4=1/2500000.
```

All fields use the complete B144 ordered convolution, exact Gaussian-rational
coefficients, Hermitian physical Fourier support, and coefficient-sum
Parseval normalization. A support-set digest in this note means SHA-256 of

```text
[[kx,ky,kz],...]
```

with modes in lexicographic order and no whitespace.

## Executable exact-replay `F66` launch forcing

The B153 executable reconstructs the row counts, norms, rates, and fraction
digests in this section from the source-locked launch and convolution
convention. B152 supplies the launch, `F66`, and material-field boundary;
B153 adds the projected norm and jet-closed support ledgers.

The exact launch nonlinearity has

```text
|Q(U0,U0)|=622.
```

Exactly 8 of those rows lie in `F66`, and exactly

```text
622-8=614
```

lie outside. No target-horizontal-fiber row occurs in `Q(U0,U0)`, so the 22
added chain modes do not absorb another launch nonlinear row. The canonical
`F66` support has count and digest

```text
66
247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4
```

All 614 omitted forcing rows satisfy

```text
15223013<=|k|^2<=2431226564.
```

Define

```text
G_H(U0)^2
=sum_(k notin F66)|Q_k(U0,U0)|^2/|k|^2.
```

Its reduced-fraction-text digest is

```text
6f9ab899a63ac8cc72636ea950e82acf9e6bb20514ef5391b09cea9f0c0f667e
```

and exact cross-multiplication gives

```text
6.679367744153563e21
<G_H(U0)^2
<6.679367744153565e21.
```

Thus

```text
G_H(U0)=8.1727398981...e10.
```

The exact omitted `L2` forcing square

```text
L_H(U0)^2
=sum_(k notin F66)|Q_k(U0,U0)|^2
```

has reduced-fraction-text digest

```text
0a406a74e9c1cd458bd711be3f5e305cb23172c6f44a4f3563ad45d3a396857e
```

and rigorous scale

```text
6.752288962780323e29
<L_H(U0)^2
<6.752288962780325e29.
```

For the local classical solution from the finite B56 datum,

```text
h(t)=t P_(F66 perp)Q(U0,U0)+O(t^2),

eta(t)=L_H(U0)^2 t^2+O(t^3).
```

In particular, the actual tail satisfies `eta(0)=eta'(0)=0`.

## Frozen-launch Young scale diagnostic

The B152 Young inequality permits the nonzero comparison slope
`G_H(U0)^2` at launch. If that single launch value is frozen over the whole
horizon, the resulting source scale is

```text
T4*G_H(U0)^2=2.6717470976614255...e15.
```

The strict launch upper energy is

```text
868277^2=753904948729.
```

Exact cross-multiplication proves

```text
T4*G_H(U0)^2>3500*868277^2,
```

and the actual ratio is

```text
3543.8779148... .
```

This is a `FrozenLaunchYoungScaleDiagnostic` with `truth_effect=none`. A value
at one instant has measure zero: it neither lower-bounds
`integral_0^T4 G_H(z(t))^2 dt` nor proves that the launch value is a uniform
upper envelope. The exact structural conclusion is only that pointwise Young
relaxation changes the correct `O(t^2)` energy onset into `O(t)`. A constructed
time-resolved envelope might still pass and remains open. The small action
seen in the non-directed 66-mode projected scout also cannot, by itself, own
the 614 omitted rows.

## Nested jet-closed supports

Let

```text
J0=U0,
J1=F_NS(U0),
J2=D F_NS(U0)J1,
J3=D F_NS(U0)J2+D^2 F_NS(U0)[J1,J1].
```

Define

```text
F1=supp(J0,J1),
F2=supp(J0,J1,J2),
F3=supp(J0,J1,J2,J3).
```

Exact replay gives nested supports through `J3`:

| core | count | canonical support digest | first unknown tail amplitude |
| --- | ---: | --- | --- |
| `F1` | 658 | `81457186c74cf927d150a41db8fa6ee09f415952eeac07ecd2abf499eef735cb` | `O(t^2)` |
| `F2` | 7,478 | `fcb5f77d7940cfe90c95f54867371daaab98cb348497d53b00a3c26023f3346c` | `O(t^3)` |
| `F3` | 58,142 | `87005d160c7d7cccae3bf5044a30a8614ec0b18281a48bfabf14fd19777a12cd` | `O(t^4)` |

The pure `F1` tail first sees 6,820 rows of `J2`; the pure `F2` tail first
sees 50,664 rows of `J3`. The sealed `J4` field has total support 341,258, but
this preflight did not rerun the exact `J4 intersect F3` overlap and therefore
does not claim an exact count for the first `F3` tail layer.

The B151 depth-four actual-history dual also requires

```text
C5={+/-r_d: |d|<=5}.
```

Define `Fm+=Fm union C5`. Exact replay gives

| core | overlap with `C5` | augmented count | canonical augmented digest |
| --- | ---: | ---: | --- |
| `F1+` | 0 | 680 | `34f1596bd70c1fb6ce734268acdbab6a2fb6bdaba0611875264c10bccff076ce` |
| `F2+` | 10 | 7,490 | `c8588d0dda668553a36e4d79559f228edd79bd42d49781281d5729f863e64264` |
| `F3+` | 18 | 58,146 | `0516c7dbde9b5d0c9d6ec6b322ecfabeb4d1e8cd79ddb78f9f1c9b7617955668` |

The first `F1+` tail layer contains 6,810 `J2` rows, while the first `F2+`
tail layer contains 50,656 `J3` rows.

## Delayed-onset identity

Let `Pm` project onto `Fm` or `Fm+`. Along the local classical solution, write

```text
J_j=partial_t^j u(0).
```

The equation gives, for every `j>=0`,

```text
partial_t^j Q(u,u)(0)=J_(j+1)+Lambda J_j.               (1)
```

Because `Lambda` preserves Fourier support and `Pm` contains `J0,...,Jm`,

```text
Pm_perp partial_t^j Q(u,u)(0)=0,       0<=j<m,          (2)
```

while

```text
Pm_perp partial_t^m Q(u,u)(0)=Pm_perp J_(m+1).          (3)
```

Consequently

```text
Pm_perp Q(u(t),u(t))
=t^m/m! Pm_perp J_(m+1)+O(t^(m+1)),                    (4)

Pm_perp u(t)
=t^(m+1)/(m+1)! Pm_perp J_(m+1)+O(t^(m+2)).            (5)
```

Thus the exact tail energy begins at order

```text
eta(t)=O(t^(2m+2)).                                    (6)
```

A pointwise Young square sees forcing `O(t^(2m))` and its direct comparison
integrates only to `O(t^(2m+1))`; it loses one launch time power at every jet
depth unless additional time-resolved structure repairs the estimate.

There is one seam needed by the later amplitude inequality. Because `Pm`
contains `J0,...,Jm`,

```text
Pm_perp J_j=0 and partial_t^j(Pm u)(0)=J_j,  0<=j<=m.
```

Therefore the derivatives of `Q(Pm u,Pm u)` and `Q(u,u)` agree through order
`m`, so (4) is also the launch expansion of the finite-center forcing used
below.

Equations (1)--(6) are exact launch identities. A theorem through `T4` still
needs a directed remainder enclosure; the bare Taylor symbols are not such an
enclosure.

## Why raw jet norms are not a replacement

The first delayed fields are very large:

```text
||P_(F1 perp)J2||_2^2=3.2609255936096235...e48,
||P_(F1 perp)J2||_(H^-1)^2=1.1997913415818953...e40,

||P_(F2 perp)J3||_2^2=1.3341982105536239...e67,
||P_(F2 perp)J3||_(H^-1)^2=1.74817362127939...e58.
```

The minimum rates in these two first omitted layers are respectively 248,261
and 228,488. Replacing the constant `F66` source by the raw absolute Taylor
scales `t J2` or `t^2 J3/2` is correspondingly enormous at `T4`. These numbers
are route-selection diagnostics, not certified time-resolved majorants or
impossibility results. Any useful attempt should keep the modewise heat
kernels and signed vector structure visible.

## Distributional square-root tail inequality

Let `P` be any finite Fourier projector containing `U0`, and write

```text
z=Pu,
h=(I-P)u,
eta=||h||_2^2,
r=sqrt(eta).
```

Define the finite/tail cross Rayleigh bound over the real Hermitian,
transverse tail space

```text
C_P(z)
=sup_({h in P_perp, ||h||_2=1})
 [h,Q(z,h)+Q(h,z)]_R
```

and the unsquared finite forcing amplitude

```text
F_P(z)=||P_perp Q(z,z)||_2.
```

Use the strong-energy-inequality representative of a Leray--Hopf solution.
Its total energy is monotone, while the finite-mode energy is absolutely
continuous, so `eta` has a BV representative. Subtracting the exact
finite-mode energy equality and using the tail/tail energy cancellation gives,
as measures,

```text
0.5 D eta+D_H dt<=C_P(z)eta dt+r F_P(z)dt.              (7)
```

The singular part of `D eta` is nonpositive: every singular energy defect or
jump is downward and helps an upper estimate. For
`r_epsilon=sqrt(eta+epsilon^2)`, apply the BV chain rule to the absolutely
continuous part; monotonicity of the square root keeps the singular part
nonpositive. Dividing there by `r_epsilon`, discarding the nonnegative
dissipation, and sending `epsilon` downward to zero gives

```text
D r<=[C_P(z)_+ r+F_P(z)]dt,        r(0)=0.              (8)
```

Therefore

```text
r(t)<=integral_0^t
 exp[integral_s^t C_P(z(tau))_+ d tau]
 F_P(z(s)) ds.                                           (9)
```

If a directed tube proves, with `K_m` locally bounded,

```text
F_P(z(t))<=K_m(t)t^m,
```

then (9) retains `r=O(t^(m+1))` and `eta=O(t^(2m+2))`.
Because `z` has finite Fourier support, `C_P(z)` and `F_P(z)` are locally
integrable. Thus (7)--(9) are legal BV/distributional inequalities for
Leray--Hopf solutions. Their usefulness still depends on a directed
finite-tube bound for `F_P(z)` and `C_P(z)`.

## Exact first modewise heat corrector

Use the B151-compatible 680-mode core

```text
P=P_(F1+)
```

and define the exact first omitted jet

```text
S1=P_perp J2.
```

It has 6,810 nonzero rows. The exact heat response to the leading source
`t S1` is the finite field `Y1` defined modewise by

```text
partial_t Y1+Lambda Y1=t S1,
Y1(0)=0,

Y1_k(t)
=S1_k integral_0^t exp[-|k|^2(t-s)]s ds
=S1_k[|k|^2 t-1+exp(-|k|^2 t)]/|k|^4.                 (10)
```

Equation (10) resums the heat rate of every row instead of replacing the
field by `t^2||S1||/2`. A rigorous B153 packet should write

```text
h=Y1+rho
```

and own the exact remainder equation

```text
(partial_t+Lambda)rho
=P_perp Q(z,z)-t S1
 +P_perp{Q(z,Y1+rho)+Q(Y1+rho,z)
          +Q(Y1+rho,Y1+rho)},

rho(0)=rho'(0)=rho''(0)=0.
```

This includes every finite/corrector, finite/remainder, corrector/corrector,
corrector/remainder, and remainder/remainder term exactly once. Because the
leading source is removed, the new forcing begins one order later at launch.
This statement does not bound that remainder on `[0,T4]`; it specifies what
must be bounded.

## Open design candidate

The current candidate architecture is

```text
680 dynamic modes in F1+
+6810 exact modewise heat-corrector rows in Y1.
```

It is worth testing before a dense 7,490-mode rational ellipsoid because it
owns the complete launch vector field while treating the first large off-core
layer by its exact linear heat response. This is `OpenDesign`, not a theorem
of minimality or feasibility. If the directed `rho` remainder misses its
allocation, promote to `F2+` and replace (10) by the corresponding
`t^2 S2/2` heat block with

```text
S2=P_(F2+ perp)J3.
```

`F3+` should be attempted only after a sparse or diagonal `F2+` packet fails;
58,146 dynamic modes are not compatible with a dense rational tube.

If explicit heat correctors are forbidden and only a core plus one scalar
tail is allowed, none of `F66`, `F1`, `F2`, or `F3` is presently credible.
`F2+` is the smallest pure core worth a bounded test, but jet closure alone
does not supply the B151 residual budget.

## Executable stop and pass gates

### Gate 1: time-resolved Young envelope

For any constructed directed scalar Young envelope `Gbar_H`, require its
declared allocation to satisfy

```text
integral_0^T4 Gbar_H(t)^2 dt<868277^2.                  (G1)
```

The frozen-launch product above is not this integral. Missing (G1) rejects the
constructed envelope, not `F66` or the Navier--Stokes trajectory.

### Gate 2: source and support locks

Reconstruct from sealed B56/B144 bytes:

```text
F1+ count/digest,
S1 count and exact-field digest,
all S1 mode rates,
all ordered finite and corrector incidences.
```

Any mismatch is a hard certificate failure.

### Gate 3: directed heat-corrector remainder

On rational time slabs, enclose `Y1` from (10) with directed exponential
bounds and prove an amplitude envelope `r_rho` for `rho`. Stop this
representation if the sign-discarded heat-corrector/remainder contribution
alone consumes its declared residual allocation. Such a stop is
inconclusive, not a theorem no-go.

### Gate 4: actual-history action

With a proved tube bound `X(t)>=|x(t)|`, require

```text
2lambda integral_0^T4 X(t)dt<=1/3.                     (G4)
```

Failure requires a deeper dual or a different omitted-dual estimate.

### Gate 5: tail residual allocation

If `L(t)` and `kappa(t)` are directed upper supports for the finite/tail and
tail/tail B151 residual blocks, require

```text
integral_0^T4
 [L(t)r_tail(t)+kappa(t)r_tail(t)^2]dt
<X*-B_finite-B_dual,                                   (G5)
```

where

```text
r_tail=||Y1||_2+r_rho,
X*=150406478727049/250000000.
```

All terms in (G5) must use directed rational slab ceilings.

### Gate 6: complete actual-history budget

The packet passes only under strict integer cross-multiplication

```text
B_finite+B_tail+B_dual
<150406478727049/250000000.                             (G6)
```

An outer bound missing (G6) is a representation failure or escalation
trigger. A mathematical no-go requires a certified reachable lower bound.

## Nonclaim

B153 executably reconstructs the `F66` launch-forcing census, proves the
nested launch-onset identities and the legality of the BV square-root
inequality, and verifies the symbolic heat-corrector identity.
It does not prove a time-resolved Young failure, a directed
`F1+` tube, a heat-corrector remainder bound, the B151 residual allowance, a
target endpoint, B106 or B95 entry, strong existence or uniqueness through
`T4`, continuation, global or arbitrary-data regularity, singularity, or a
Clay Millennium solution.
