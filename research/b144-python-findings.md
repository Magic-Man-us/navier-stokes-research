# B144 exact signed first-feedback findings

Date: 2026-08-30
Status: pre-implementation inventory

## Owned boundary

B144 owns the first exact nonautonomous Volterra feedback into the B121
critical mode for the B96 center `a=H+D1`. It also states the causal
omitted-chain theorem needed to turn a finite signed prefix into a rigorous
linear response enclosure. It does not own that omitted-chain constant, a
nonlinear correction allowance, the complete B106 endpoint box, or a
trajectory through `T4`.

## Exact correction equation and sign

The first-Picard center satisfies

```text
a_t-Delta a=Q(H,H),
g=Q(a,a)-Q(H,H).
```

For `w=u-a`, exact substitution gives

```text
w_t-Delta w-DN(a)w=g+Q(w,w),
DN(a)w=Q(a,w)+Q(w,a).
```

With the heat-Duhamel operator `K`, the free and first linear terms are

```text
y0=K g,
y1=K DN(a)y0.
```

Both signs are positive. A sign error here could manufacture a false
cancellation, so the permanent certificate records the differential equation
as a literal and tests the first feedback against a direct-kernel evaluation.

## Minimal reverse ancestry for the critical coefficient

The dangerous B121 endpoint mode is

```text
k0=(-338,1690,0),       |k0|^2=2970344.
```

For one multiplication by the 658-mode center, only source modes
`q=k0-p` with `p` in `supp a` can contribute. Exact reverse reach finds 491
occupied source modes. Their complete B116 restriction has 4,788 rows, and
its exact heat-Duhamel image has 6,227 rows. No forward mode truncation is
used: the set is derived from the target and the complete center before any
coefficient is inspected.

After exact projection and aggregation, 21,484 nonzero ordered interactions
collapse to 369 exponential-polynomial forcing rows at `k0`. Their forcing
rates range from `2970346` to `3098068800`; thus the sharp mismatch-two branch
identified in B143 is genuinely present. Exact Duhamel transformation gives
487 first-feedback rows.

## Directed endpoint result

At

```text
T4=1/2500000,
```

90-digit directed Decimal arithmetic encloses

```text
|y0_k0(T4)|
 in [1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014059,
     1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014081],

|y1_k0(T4)|
 in [2765.11606896399867277583541058771012013329497357344883441151269025598053490682595327762353,
     2765.11606896399867277583541058771012013329497357344883441151269025598053490682595327762465],

|(y0+y1)_k0(T4)|
 in [2841.75810647345933572239309645995984704256435279149395542259095539432586566333167001148710,
     2841.75810647345933572239309645995984704256435279149395542259095539432586566333167001148994].
```

This corrects the original magnitude replay, which used ambient-context
`abs(Decimal)` and therefore reduced 90-digit endpoints to 28 digits before
squaring. `Decimal.copy_abs()` now preserves every endpoint digit. The exact
symbolic ledgers and signed component intervals are unchanged.

The first signed feedback rotates the complex transverse coefficient and
increases its magnitude. It does not supply the cancellation required by the
B106 `R<213/50` endpoint. Because a Hermitian pair contributes twice one
mode's magnitude, any omitted linear and nonlinear terms would have to change
the prefix coefficient by more than

```text
2841.758106473459... - 213/100
>2839.628106473459...
```

to fit even the pair's entire `R` budget. This is a necessary cancellation
amount, not a lower bound for the actual nonlinear remainder.

## Causal omitted-chain theorem

Let a fixed Hermitian Fourier projection split a mild path space into core
and tail. After inverting the two diagonal causal blocks, write the exact
Schur memory equation as

```text
x_C=d+M x_C,       M=AB.
```

If the cross-propagator kernels obey

```text
|A(t,s)|<=a kappa_1/2(t-s),
|B(t,s)|<=b kappa_1/2(t-s),
```

then `kappa_1/2*kappa_1/2=1` and time ordering yields

```text
||M^n d||<=D (abT)^n/n!.
```

Thus the omitted prefix after depth `N` is bounded by the exponential tail,
without requiring `abT<1`. The constants must own diagonal resolvents,
finite-boundary portals, the analytic center tail, horizontal-mean and
vertical sectors, and all nonautonomous propagation. No such constants are
numerically certified in B144.

## Scanner and implementation baseline

Before implementation, the general scanner parsed 193 of 193 Python files
with zero parse errors and reported 415 existing review sites: 414 incomplete
annotation prompts and one broad-exception prompt. The Pydantic scanner parsed
the same 193 files with zero errors and reported 159 existing review sites:
155 `model_construct` sites and four required-nullable fields. These are
baseline review prompts, not findings owned by B144.

## Truth boundary

The first exact signed feedback is a computational theorem about one
coefficient of a two-term linear Volterra prefix. Higher linear chains can
cancel it. The state-dependent `Q(w,w)` term can also cancel it. B144 proves
neither a linear endpoint failure nor a nonlinear endpoint failure, and it
does not prove existence through `T4`, B95 entry, global regularity, or a
Clay solution.
