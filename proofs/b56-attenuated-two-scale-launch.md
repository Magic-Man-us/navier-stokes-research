# Attenuated two-scale launch outside the B55 dilation ball

## Exact result and boundary

This packet begins the direct-composite route left open by B56. It freezes the integer scale,
phase, and amplitude before any Taylor or sign-window search:

```text
m=2,             phase=0,             fixed amplitude `a=1/9`,
L_c=2L=4394,     q_1=8788,             q_2=17576.          (1)
```

For the B55 center `u_*` and critical covering dilation `D_2u(x)=2u(2x)`, define

```text
U_a=u_*+aD_2u_*.                                           (2)
```

The natural amplitude `a=1` cannot be justified by the existing B55 ball and fails the low-cutoff
P2 chart. The exact simultaneous launch calculation rejects the simple amplitude `a=1/8` and
accepts `a=1/9`. At the promoted datum both launch charts have `T=F=G=H_gamma=0` and exact positive
first derivatives of `T,G,H_gamma`, with strict P2.

This is only a launch theorem. It proves no certified passage window, no later sign reversal, no
`Gamma=1` crossing, no two-scale recurrence theorem, no P1 estimate, no persistence or arbitrary-
data continuation, no singularity or blowup, no global regularity, and no solution of the Clay problem.

## Literal support and mixed dynamics

The two 22-mode launch supports are disjoint, so every nonzero `a` gives

```text
|supp U_a|=44.                                             (3)
```

They are not dynamically independent. Direct exact convolution gives

```text
|supp {N(u_*+D_2u_*)-N(u_*)-N(D_2u_*)}|=358.              (4)
```

All 358 mixed modes are retained. The promoted field and its actual first Navier--Stokes
coefficient have canonical digests

```text
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4  U_(1/9)
4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a  U_(1/9)'(0).
                                                                    (5)
```

Thus this datum is a direct 44-mode center, not a perturbative transfer between two independently
evolved B55 solutions.

## Why the natural B55-ball iteration fails

To view `u_*+D_2u_*` as a perturbation of the high center `D_2u_*`, the perturbation is precisely
the low packet `u_*`. Its exact adapted norm at `L_c=2L` is

```text
R_(2L)(u_*)^2
=25977001472244769125588951031180666560706086469593251690961
 /2951475199177720442224599316887617009943931592
>1.                                                         (6)
```

The dilated B55 initial radius is

```text
2r_* =2.4649540512454966...e-32 <2^-105.                  (7)
```

Translation phase cannot alter (6). The natural composite misses the certified high-center ball
by more than 32 decimal orders in norm. Independently, its low-cutoff launch margin is

```text
q_1^2X(U_1)-P(U_1) <-6.3282e28<0.                         (8)
```

Therefore neither the B55 stability ball nor its P2 chart can certify natural two-scale
composition.

## Exact attenuation threshold

Because the two Fourier supports are disjoint, the low-cutoff P2 margin is an exact affine
function of `a^2`:

```text
M_1(a)=q_1^2X(U_a)-P(U_a)=M_1(0)+a^2 M_(1,hi),
M_1(0)>0>M_(1,hi).                                        (9)
```

Its unique positive threshold in `a^2` is

```text
theta_P2=-M_1(0)/M_(1,hi)
=7950238719677511202612040348520772124596895878366596959447
 /509003010771469694626870827290486708229579499497419958994240
=0.015619237119300617... .                                 (10)
```

Exact rational comparison gives

```text
(1/9)^2 <theta_P2<(1/8)^2.                                (11)
```

Accordingly, `a=1/8` fails with low P2 margin below `-3.7047e23`. At `a=1/9`,

```text
M_1(1/9)>2.1044e26,
M_2(1/9)>9.8318e27.                                       (12)
```

No decimal is used to decide a sign; equations (10)--(12) are replayed as exact `Fraction`
comparisons.

## Both launch charts point into the positive phase

Let

```text
U_1=N(U)-AU,
E_q=(1/2)||P_qU||_2^2,
X=<U,AU>,             P=<U,A^2U>,
T=<AU,N(U)>,          F_q=<P_qU,N(U)>.                    (13)
```

For `U=U_(1/9)`, exact cancellation gives `T(0)=F_q(0)=0` at both cutoffs. Hence

```text
G_q'=2T'E_q-F_q'X,
H_(gamma,q)'=PG_q'-X^2T'.                                (14)
```

Direct differentiation of the literal Fourier field gives the orientation table

| chart | `T'` | `F_q'` | `G_q'` | `H_gamma,q'` | P2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `q_1` | `>1.8634e33` | `<-2.3584e29` | `>9.7955e48` | `>2.9351e76` | `>2.1044e26` |
| `q_2` | `>1.8634e33` | `<-1.2149e29` | `>5.0466e48` | `>1.5120e76` | `>9.8318e27` |

The displayed decimals make scale visible; the executable certificate stores and recomputes the
exact rational values. `Gamma` is undefined at launch because both its numerator and denominator
vanish at `t=0`. The strict first-jet signs imply only that, for each cutoff, `T`, `G`, and
`H_gamma` are positive on some sufficiently short punctured forward interval. On that interval
`H_gamma>0` is exactly the `Gamma>1` orientation. No launch-time value of `Gamma`, certified
interval length, or common interval length is claimed.

## Why this is a new center rather than a scaled B55 theorem

Amplitude `a=1/9` breaks the unit-viscosity dilation conjugacy from B56. Its later trajectory is
not the sum of a slow B55 orbit and an attenuated fast B55 orbit. Every mixed Taylor coefficient,
residual, tail, cutoff primitive, and stability constant must be derived for (2) directly.

The next proof gate is therefore an exact order-four Taylor recurrence at common dilation `L_c`,
with support and field digests, runtime and peak-memory measurements, a cutoff-independent residual
bound, and separate enclosures on the predeclared fast and slow windows. Failure of the first sign,
P2, bootstrap, or tail inequality must be promoted rather than repaired by choosing a new
amplitude after inspection.

The executable evidence is
[test_b56_attenuated_two_scale_launch.py](../tests/test_b56_attenuated_two_scale_launch.py).
