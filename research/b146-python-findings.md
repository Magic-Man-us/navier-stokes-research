# B146 finite allowance and energy-annulus findings

Date: 2026-08-30
Status: implemented exact replay; independent review pending

## Owned question

B145 leaves the exact aggregate response

```text
h2=w-y0-y1-y2=L^3w+(I+L+L^2)N(w).
```

B146 asks first whether all linear chains are finite, then whether any
rigorous aggregate bound is materially smaller than the global positive
majorants. It does not assume that a large upper bound makes the signed
response large.

## Exact center Wiener bound

The B56 launch has 44 modes and generates 630 exact first-Duhamel rate
groups. With a `10^12` rational square-root grid, direct replay gives

```text
C_*=
 sum_launch |U_k|_up
 +sum_groups |G_(k,r)|_up/max(|k|^2,r)
 <10156910.
```

The fraction-text SHA-256 is
`c531e7845258673b6ad2f6a1454f18c2075afefee728657b9828c01dbe711706`.
Every one of the 630 maximum rates is greater than `2500000`.

For the linearization `L`, the factor two in
`Q(a,z)+Q(z,a)` and the heat `W^-1 -> W` half-kernel give

```text
||L^n|| <= q_*^n/Gamma(n/2+1),
q_* = C_* sqrt(2 pi T4/e).
```

Using `pi<22/7`, `e>19/7`, and `Cbar=10156910` gives exactly

```text
q_*^2 < 11347910282291/118750 < 9776^2.
```

For every `n>=1`, the strict comparison with `qbar` is valid. At `n=0` both
sides equal one; B146 rejects the false strict comparison there. The Volterra
series therefore converges in operator norm without requiring `q_*<1`.

## Stronger direct bound for y0

The initial preflight bounded the normalized response rows. A stronger route avoids
their artificial cancellation loss. For every exact B116 source row
`gamma t^d exp(-rt)`, heat is a contraction in `W`, so

```text
sup_t ||K[gamma t^d exp(-rt)]||_W
 <= |gamma| integral_0^infinity s^d exp(-rs) ds
 = |gamma| d!/r^(d+1).
```

All 246,460 defect rows have positive forcing rate; those rates range from
`15223014` through `3686196908`, while `max(|k|^2,r)` ranges through
`7179321452`. Their degrees have counts `130824,108392,7244` at `0,1,2`.
Exact summation
with the same square-root grid gives a fraction with 16,283 numerator digits,
16,274 denominator digits, SHA-256
`955af804fb37163e43d041f2a699e63c28330ea83e5ebf00d2e6a292fbbd52a9`,
and strict ceiling

```text
D0<5578565277.
```

A second independent positive-kernel estimate is sharper. With output rate
`mu=|k|^2`, B143 gives `J_t(mu,r)<=1/max(mu,r)`, while `s^d<=T4^d`.
Termwise exact summation of

```text
|gamma|_up T4^d/max(|k|^2,r)
```

has fraction-text digest
`cf118efd8c1750075a3b2c589a39160f0bc0a5dc9b304a4e2aeb851532830650`
and strict ceiling

```text
D0<4813321773.
```

B146 freezes both independent replays and uses the smaller ceiling.

Thus

```text
||sum_(n>=3)L^n y0||_CW
 <2(4813321773) exp(9776^2).
```

This is finite and much stronger than the first preflight value, but still
does not close the B145 cancellation margin.

## Exact L2 replay

The launch coefficient square sum has digest
`32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96`
and lies strictly between `868276^2` and `868277^2`.

Grouping the D1 rate bounds by their 622 output modes and then taking the
exact square sum gives digest
`07e4e24da6e6dd0b6bd9552b4f7f7e850745192cd44ea1a33f0284130791a067`
and lies strictly between `3206434^2` and `3206435^2`. Hence

```text
sup_t ||a(t)||_2 <868277+3206435=4074712.
```

The crude correction triangle bound is `4942989`, but it is unnecessary at
the selected coefficient.

## Aggregate energy annulus at the critical mode

Exact center reconstruction has no row at either sign of
`k0=(-338,1690,0)`. B146 also reconstructs the horizontal word labels rather
than inferring them from the already sealed vertical-grade support: launch
heat has word radius one, D1 has radius two, and the B116 defect has radius at
most four. Therefore

```text
a_k0(t)=0,
w_k0(t)=u_k0(t).
```

For every energy-inequality solution with the B56 datum,
`||u(t)||_2<868277`. Reality gives the Hermitian pair `+/-k0`, whose two
coefficients contribute `2|u_k0|^2`. The exact rational square-root replay
therefore improves the single-coefficient cap to

```text
|w_k0(T4)|=|u_k0(T4)|
 <76745551053475001/125000000000
 =613964.408427800008.
```

The cap's fraction-text digest is
`ecc2534650740e74055c33b2fa9a54e689745b1a84e8bfd09d31bf2c4e3441df`.

The coefficient ODE and weighted energy dissipation improve this static cap.
Put `S=||U0||_2^2`, `lambda=|k0|^2`, and `r(t)=|u_k0(t)|`. The fixed-mode weak
equation and mean zero give the sharper convolution estimate
`|Q(u,u)_k0|<=sqrt(lambda)(E-r^2)`, because the two vanishing convolution
indices remove the positive `k0` coefficient from both Cauchy--Schwarz
sequences. Hence `r'<=sqrt(lambda)(S-r^2)`. Multiplying the Leray energy inequality by
`exp(2t)`, using the lattice spectral gap one, and retaining the Hermitian
target pair gives

```text
exp(2T4) E(T4)+4(lambda-1) integral_0^T4 exp(2t)r(t)^2 dt <=S.
```

With the exact rational ceiling
`K_+=4308671489/2500000>sqrt(lambda)`, backward scalar comparison from
`r(T4)=R` gives the positive history series

```text
integral r^2
 >=sum_(n>=1) R^(2n+1)/[(2n+1)K_+ S^n].
```

The static cap verifies noncircularly that the backward window lies inside
`[0,T4]`; the dynamic cap is not used to justify its own comparison interval.
Truncating the positive series after `n=20`, using
`exp(2T4)>1+2T4`, and checking exact monotonicity gives

```text
F20(R)=2(1+2T4)R^2
       +4(lambda-1)sum_(n=1)^20 R^(2n+1)/[(2n+1)K_+S^n]
       <S.
```

The exact positive sign of `F20(C)-S` at
`C=76692557/125` proves

```text
|w_k0(T4)|=|u_k0(T4)|<613540.456.
```

The cap digest is
`76a6cc5c758826e61917f2fc9b8ec9022dc18fb5581c6d4b3c044ba324a11223`;
the exact rational sign digest is
`c11c6ec7860f37384f145f0858265dcc36303c83219b443808f394ffb8ad323c`.
Combining the dynamic cap with the sealed B145 prefix interval gives the
strict aggregate enclosure

```text
531973.86371040524395068684682528631767339233044199579546057011033376901638283775085761667
 < |h2_k0(T4)|
 <1759054.77571040524395068684682528631767339233044199579546057011033376901638283775085794327.
```

The canonical annulus-endpoint digest is
`2e6fb1289e1c66183409cf7c1b9f1b0770bae008eece0b37a25dd0e4b62a5909`.

This bypasses separate upper bounds for `L^3w` and `(I+L+L^2)N(w)` and is
many orders sharper than the global Volterra majorant. It also proves that
substantial later cancellation must occur in every energy solution. It does
not determine its direction precisely enough to prove the B106 endpoint.

### Signed transverse portal

The exact B145 prefix is transverse at `k0`, so its complex components obey
`p_y=p_x/5`. Its imaginary `x` component lies in

```text
[-1121393.30020012704065309696634812655826647425824929164941708672473044362841490628614041809,
 -1121393.30020012704065309696634812655826647425824929164941708672473044362841490628614009121].
```

The actual coefficient is transverse too. Combining
`|w_x|^2+|w_y|^2=(26/25)|w_x|^2` with the dynamic vector cap gives the minimal
strict `10^-9`-grid rational cap

```text
|w_x(T4)|<150406478727049/250000000
          =601625.914908196.
```

Its fraction-text digest is
`af15b33982c7e9f89dc81f2a526544a2f22ff745177301840ba3702e7be9bf2b`.
Consequently every Leray--Hopf solution satisfies the signed halfspaces

```text
Im h2_x(T4)
 >519767.38529193104065309696634812655826647425824929164941708672473044362841490628614009121,

Im h2_y(T4)
 >103953.477058386208130619393269625311653294851649858329883417344946088725682981257228018242.
```

This is stronger than a magnitude statement: the aggregate omitted response
must point into a specific halfspace. It still cannot prove B106. With only
transversality and endpoint energy, the Euclidean annulus is support-optimal:
the extremizers are parallel and antiparallel to the transverse prefix.
Improvement therefore requires a time-resolved signed support functional, not
another projection of the same energy ball.

### Why the existing block ladders do not improve the portal

In the orthogonal Gamma basis `((-46,9,0),(9,46,0))`, the target has exact
coordinate `(14,34)`. Its shortest horizontal B56 word distance is two, with
the unique unordered witness

```text
(6591,2197,0)+(-6929,-507,0)=(-338,1690,0).
```

The canonical witness digest is
`c2ae9f969de73da87ad6f4e4910444344e13fddc78549c4469d2c7c2927b7f51`.
Thus no horizontal word-delay estimate protects this coefficient. The
B118--B120 recurrences control vertical tails beginning at `|k3|>448292`,
whereas `k0_3=0`; moreover those packets concern a signed linear zero-initial
response, not the full nonlinear Leray solution. They cannot shrink this
portal radius.

## Resource and nonlinear boundaries

The exact positive rectangular portal ceiling requires minimum cutoffs
`R_h=6129027` and `M=20313820`. Materializing the full implied rectangle
needs at least `30523503984177468333` scalar sites or
`244188031873419746664` binary64 bytes. This rules out only full rectangular
materialization, not sparse, signed, adjoint, or matrix-free action.

The raw coefficient energy bound

```text
|KQ(w,w)_k0(T4)|<24433140254121/1723
```

is still too large and does not include the full linearized nonlinear
response. The exact aggregate annulus is therefore the stronger B146 result.

## Truth boundary

B146 can certify operator-norm convergence of the full linear Volterra
series, finiteness of a coarse complete linear tail, and a finite aggregate
energy annulus at one coefficient for every Leray--Hopf solution. A
coefficientwise weak-to-Duhamel lemma is required to identify that algebraic
annulus with the B145 omitted-response formula: the fixed coefficient obeys
the scalar weak ODE because `|Q(u,u)_k|<=|k|||u||_2^2`, and the finite-support
center makes the two substitutions legitimate. B146 cannot certify the B106
endpoint box, a strong/mild trajectory or uniqueness through `T4`, B95 entry,
continuation, global smoothness, arbitrary-data regularity, or a Clay
solution. Global Leray--Hopf weak existence is standard; it is not a strong
trajectory certificate.
