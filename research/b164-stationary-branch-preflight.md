# B164 stationary-branch validation preflight

## Decision

**STOP** a tracked certificate whose low block ends at bandwidth four and whose
coarse diagonal Neumann tail starts at bandwidth five.

The numerical finite block passed its bounded reconnaissance gates: the
complete residual fell by another factor `9.46896714371`, the N26/N32 results
agree to roundoff, and every sampled quotient-Hessian direction was negative.
The continuum tail gate did not pass. With the sampled multiplier
`M_v=0.498493`, the coarse B5 contraction factor is
`q_c(5)=2.06858829195>1`. No stationary shape, inverse, tail enclosure,
trajectory theorem, regularity result, or Clay-problem solution is proved.

## Coordinate and norm conventions

Let `p_(k,j)` be the four real transverse coordinates for each representative
Fourier mode and let `g_(k,j)` be the coordinate differential of
`log Theta`. With `kappa=2 pi/L`, the real Hermitian coordinate weights are

```text
w_E(k)=sqrt(2) kappa |k|,
w_X(k)=sqrt(2) kappa^2 |k|^2.
```

The two raw dual residuals are distinct:

```text
||g||_(E*)^2 = sum_(k,j) |g_(k,j)/w_E(k)|^2,
||g||_(X*)^2 = sum_(k,j) |g_(k,j)/w_X(k)|^2.
```

`E` is the velocity `H1` enstrophy norm. `X` is the velocity `H2` norm
defined by `||h||_X^2=(h,Lambda h)_E`, so `X*` is the `H^-2` coordinate
dual. The historical B1--B3 trend used `E*`; it must not be relabeled
`H^-2`.

For each metric, the quotient residual orthogonally removes the amplitude
direction and three translation tangents after mapping them into the same
weighted coordinate space. The frozen JSON retains both the raw and quotient
norms. Outer coordinates have zero gauge entries for a finite-support base,
so their raw and quotient values agree.

## Nested branch through bandwidth four

The deterministic ascent used kinetic-energy normalization, the analytic
gradient, the `E`-dual translation-horizontal direction, Armijo backtracking,
and the strict componentwise third-rule mask. Bandwidth four has `364`
representative modes and `1,456` real coordinates. On N26, one gradient took
`11.7927` seconds. Thirty-one substantive iterations preceded a floating
line-search plateau:

```text
log Theta    -15.633866159978483 -> -15.63377881003268
Theta          1.622924049349268e-7 -> 1.6230658178686665e-7
restricted E*  0.07815228492475901 -> 1.217575537412479e-6
new B4 energy  0 -> 1.3106187240891683e-7
```

At kinetic energy one, the frozen B4 shape has

```text
E=1.194789277745559,
S=0.04283604627554611,
D=3.332925830910634.
```

The complete `E*` trend is

| Active cap | Complete residual |
|---:|---:|
| B1 | `3.394997953281811` |
| B2 | `0.6389711377771883` |
| B3 | `0.07836373692239479` |
| B4 | `0.008275848435533521` |

This is a nested finite-dimensional trend, not convergence proof.

## Complete B8 first variation

The complete cube through B8 contains `2,456` representative modes and
`9,824` real directions. A B4 base paired with a B8 direction reaches
component bandwidth twelve. N26 represents modes `-13` through `12`, so the
directional implementation is alias-safe for this finite derivative; N32 is
the independent spatial refinement.

At N26 the norm split is

| Metric | Complete | Native B4 | Outer B5--B8 |
|---|---:|---:|---:|
| `E*` | `0.008275848435533521` | `1.217575537412479e-6` | `0.008275848345966258` |
| `X*=H^-2` | `0.001464688696908179` | `6.969112863608489e-7` | `0.001464688531110024` |

N32 gives `0.008275848435533356` and `0.001464688696908147`, respectively.
The outer shell rows are

| Shell | `E*` | `X*` |
|---:|---:|---:|
| B5 | `0.008250323408142994` | `0.001461430398738602` |
| B6 | `0.0006480825634831148` | `0.00009747961951204959` |
| B7 | `0.00004257081505111283` | `0.00000559649866759484` |
| B8 | `0.0000024946132523097104` | `2.9290001462453585e-7` |

The `E*` shell ratios are `0.07855`, `0.06569`, and `0.05860`; the `X*`
ratios are `0.06670`, `0.05741`, and `0.05234`. The maximum in both metrics
is mode `(2,2,5)`, component `1`; its signed values are
`-0.0010568584319892121` in `E*` and `-0.00018397543851769634` in `X*`.
Ward defects are below `3e-15`.

## Sampled H2 quotient Hessian

The finite block has dimension `1,456`. Removing amplitude and three
translation gauges leaves a sampled quotient dimension of `1,452`. Centered
finite differences of the analytic `X*` quotient gradient fed a five-step
symmetric Lanczos pilot from one deterministic random start.

For steps `1e-4` and `5e-5`, the Ritz intervals were

```text
[-7.80609075524, -1.15164284196],
[-7.80609075132, -1.15164284794].
```

The sampled absolute condition ratio is about `6.77822`. Eight additional
random H2-unit quotient directions had Rayleigh values between `-2.0295` and
`-1.9415`, stable under step halving. No sampled positive or near-null
direction appeared.

This is not an invertibility result. It is one short Krylov run and eight
random rays, with floating finite differences and no interval spectral
enclosure. Unsampled near-null or positive directions remain possible.

## Dynamic check

At the exact ray optimizer `eta=log(4/3)`, N26 and `dt=1.25e-5` gave

```text
b(0)=max_sampled b=1.623065817868662e-7
```

over `0<=t<=0.001`. The sampled dynamic lift was zero and no `b=1` event
occurred. This short Galerkin row is observational only.

## Tail obstruction and revised route

The coarse diagonal tail factor is

```text
q_c(K)=4 D M_v/(3 S K^2).
```

Using the frozen `D,S` and the rounded observational N64 sample
`M_v=0.498493` reconstructs

```text
q_c(5)=2.068588291945582,
q_c(8)=0.808042301541243,
q_c(9)=0.6384531765264143.
```

These are floating values reconstructed from the displayed rounded sample,
not rigorous constants. Even so, the B5 value rules out the proposed
immediate coarse Neumann tail. The B8 and B9 values are below one only before
rigorous inflation and therefore do not certify a tail. The next defensible
route is either:

1. compute an exact or interval signed B5--B8 collar that captures the
   off-diagonal cancellation discarded by the coarse absolute-value bound; or
2. enlarge the rigorously inverted low block to at least B8/B9, recompute
   interval block conditioning and the inflated multiplier, and demand a
   strict contraction margin.

Finite-block reconnaissance is a **GO** for designing that revised gate. The
current B4-block/B5-tail certificate is a hard **STOP**.

## Evidence and resources

The self-contained frozen evidence is indexed by
[its README](runs/b164-stationary-branch/README.md). Primary digests are

```text
B3 parameters       a11059c74a5c8e9fd5bb2258dba6167a8462ecae35146c436d5a845af79dc796
B4 parameters       57e08396ed052402ad2fd2141e90dfe249217136eaa51bd74080ac533a0f0f7b
B4 preflight JSON   080519ba449f5d357e02dceb11f5837692afdd98f6adc055223beb5188022f1c
B8 dual JSON        a25fb03e56ad5489871dcc9ff57c4b8f494ebb966e4a2d533e98360ffa79f9b3
Hessian JSON        d08f01db303137fab009b885c162b226223be05b99ee02a19262993c9453f299
```

The three exact driver digests are `d60aa3c...`, `c00436b3...`, and
`288e8bbf...`; their full values are in the evidence README. Total sequential
wall time was `1,098.99` seconds (`18m19s`). Peak measured RSS was
`82,420 KiB`, with no swap. These costs authenticate only the local replay
environment, not mathematical correctness.
