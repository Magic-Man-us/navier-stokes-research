# B131: direct a posteriori audit of the exact B96 first-Picard center

Date: 2026-08-29

## 1. Result

The exact finite B96 center

```text
v(t)=H(t)+D^(1)(t)
```

does **not** pass either of the two B128 a posteriori routes tested here.

| route, with the constants frozen in B128 | classification | exact reason |
| --- | --- | --- |
| Dashti--Robinson Theorem 6.1 (`DR1`) | **RIGOROUS FAIL** at `T3`, `T35`, `T4`, and `T6` | one exact residual component gives `E1(T3)>1`, while the theorem threshold is `<1/50` at every listed time |
| Morosi--Pizzocchero Proposition 4.4 at `n=3` (`MP3`) | **RIGOROUS FAIL** at every listed time | its least scalar equality control blows up before `4.453e-9<T3` |

This is a no-go for using the **first-Picard center with these frozen sufficient
criteria**. It is not a failure of B127, because B127 is not used. It is not a
singularity statement and it is not evidence that the exact Navier--Stokes solution
fails to exist through any listed time. A more accurate center can have a radically
smaller residual and is not covered by this no-go.

## 2. Frozen inputs and source normalization

Permanent inputs used:

| input | SHA-256 |
| --- | --- |
| `proofs/b96-first-picard-entry-frontier.md` | `c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `proofs/b116-first-picard-defect-support.md` | `eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266` |
| `tests/test_b116_first_picard_defect_support.py` | `983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d` |
| `research/b128-aposteriori-strong-solution-audit.md` | `caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a` |

Primary sources already normalized and audited by B128:

1. Dashti--Robinson, arXiv:math/0701341v1, local PDF
   `/tmp/dashti-robinson-0701341.pdf`, SHA-256
   `e26208c756d7cfa1021b9cff8dd9cb698f98609c20d1ee01aa4d8dbb17750264`.
   Theorem 6.1 and (6.2) are on PDF p. 10.
2. Morosi--Pizzocchero, arXiv:1405.3421v4, local PDF
   `/tmp/morosi-pizzocchero-1405.3421.pdf`, SHA-256
   `8dc5ab466febfce92d18005843a9cbdfdb68dd3d7ef6cdea101c8190e200abc3`.
   Definition 4.1 and Proposition 4.4, (4.19)--(4.25), are on PDF pp. 7,
   9--10.

All norms below are the normalized-Haar homogeneous Fourier norms

```text
||f||_Hm^2=sum_(k != 0) |k|^(2m)|f_k|^2.
```

The source papers use ordinary `L2` measure and their Fourier coefficients are
larger by `(2pi)^(3/2)`. Therefore a quadratic source constant `C` becomes
`C_N=(2pi)^(3/2)C` for the normalized coefficients. B128's frozen values are

```text
k_N  =72*2^(3/4)*(2pi)^(3/2),
G3_N =(219/500)*(2pi)^(3/2),
K3_N =(323/1000)*(2pi)^(3/2).
```

Elementary bounds used below are

```text
pi>3, sqrt(6)>12/5,
(2pi)^(3/2)>72/5,
k_N>72*(72/5)>1000,
G3_N>(219/500)*(72/5)>6.
```

## 3. Exact center and exact residual

The permanent B116 constructor gives

| field | exact symbolic rows | spatial modes | time degrees |
| --- | ---: | ---: | --- |
| `H` | 44 | 44 | `0` |
| `D^(1)` | 1,092 | 622 | `0,1` |
| `v=H+D^(1)` | 1,128 | 658 | `0,1` |
| `g` below | 246,460 | 48,828 | `0,1,2` |

Each row is exactly

```text
c_(k,r,d) t^d exp(-r t),
```

with a Gaussian-rational vector `c`, integer `r`, and `d in {0,1,2}`. The
replay also locks the permanent row digests

```text
center  8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d
g       c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b
```

The first Duhamel correction obeys exactly

```text
H_t=Delta H,
D^(1)_t=Delta D^(1)+Q(H,H).
```

Consequently

```text
r_v := v_t-Delta v-Q(v,v)
     = Q(H,H)-Q(H+D^(1),H+D^(1))
     = -g,

g=Q(H,D^(1))+Q(D^(1),H)+Q(D^(1),D^(1)).                 (1)
```

The sign is immaterial to every norm. Because these are finite sums of polynomial
times exponential rows, all temporal and Sobolev regularity hypotheses in DR1 and
MP3 hold automatically. Also `D^(1)(0)=0`, so `v(0)=U0`, and both initial-error
estimators are zero.

## 4. The precise DR1 obligation

To avoid confusing the correction `D^(1)` with theorem growth estimators, write

```text
N1(t)=||v(t)||_H1,
N2(t)=||v(t)||_H2,
eps1(t)=||r_v(t)||_H1=||g(t)||_H1,

E1(T) =integral_0^T eps1(t) dt,
I4(T) =integral_0^T N1(t)^4 dt,
I12(T)=integral_0^T N1(t)N2(t) dt,

beta1(T)
 =(k_N^2/2)[(27k_N^2/2)I4(T)+I12(T)]
 =(27k_N^4/4)I4(T)+(k_N^2/2)I12(T).                    (2)
```

The exact B128 normalization of Dashti--Robinson (6.2) requires the strict gate

```text
E1(T)<k_N^(-1)(27T)^(-1/4)exp(-beta1(T)).                (DR1)
```

The times predeclared in this audit are

```text
T3 =3/10000000,
T35=7/20000000,
T4 =1/2500000,
T6 =1/1000000.
```

## 5. Exact single-channel lower bound for the residual

The following argument uses no quadrature and no sampled trajectory.

Choose

```text
k*=(-13182,4394,0),       |k*|^2=193072360,
L=13895,                  L^2=193071025<|k*|^2,
f(t)=Re (g_(k*)(t))_2.
```

Exact differentiation of the permanent symbolic rows at zero gives

```text
A:=f'(0)
 =317567791723065451120608910924649622250425815467529388329678589659564560
  /287056854030857487206370291573234690672439230339
 >0.                                                       (3)
```

For a scalar row `c t^d exp(-rt)`, on `0<=t<=T3`, the exact absolute caps

```text
d=0: |(c exp(-rt))''|       <=|c|r^2,
d=1: |(ct exp(-rt))''|      <=|c|(2r+r^2 T3),
d=2: |(ct^2 exp(-rt))''|    <=|c|(2+4rT3+r^2 T3^2)
```

sum for this channel to

```text
M=2480043713740395821454265290508820980698002941001189139915199484826306471146204541225014510159534098308149
  /2104118843938628696106461848095439602831428453683664011165670192871093750.
                                                                  (4)
```

Set

```text
delta=A/(2M)
 =9005911248344537729911556292492555397763563089358165333998355658258769387475582673144531250000
  /19190142527804610361730773754506125021331838869831686562839504434249981797672042421859465941152516919089
 <10^(-9)<T3.                                                (5)
```

Here `f(0)=0` from the exact B116 cancellation. For `0<=t<=delta`, the mean
value theorem and (4)--(5) give

```text
|f'(t)-f'(0)|<=Mt<=A/2,
f'(t)>=A/2,
|f(t)|>=At/2.
```

Therefore

```text
eps1(t)>=|k*||f(t)|>=LAt/2,
E1(T3)>=integral_0^delta LAt/2 dt
       =LA delta^2/4
       >1.                                                   (6)
```

The exact rational in (6) has 262 numerator digits and 253 denominator digits;
its non-directed decimal rendering is `8.463812090846858e8`. The replay performs
the decisive `Fraction` comparison to one, so the decimal is not used in the proof.
Since `eps1>=0`, (6) also gives `E1(T)>1` for `T35`, `T4`, and `T6`.

## 6. Exact center lower bounds and the four DR1 decisions

The correction has no horizontally constant row. Thus the four exact shear rows
of `v` are the heat rows at vertical modes `m=+-1,+-2`, with coefficients `1`
and `2/9`. Orthogonality gives

```text
N1(t)^2
 >=2 exp(-2t)+(32/81)exp(-8t)
 >=2 exp(-2t).
```

It follows that, for all four `T<=10^-6`,

```text
I4(T)>=integral_0^T 4exp(-4t)dt
      >=integral_0^T 4(1-4t)dt
      =4T-8T^2
      >3T,                                                   (7)
I12(T)>=0.
```

Together with `k_N>1000`, (2) and (7) give the deliberately weak exact lower
bounds

| time | `I4(T)>3T` | `beta1(T)>(81/4)10^12 T` |
| --- | ---: | ---: |
| `T3` | `9.0e-7` | `6,075,000` |
| `T35` | `1.05e-6` | `7,087,500` |
| `T4` | `1.2e-6` | `8,100,000` |
| `T6` | `3.0e-6` | `20,250,000` |

The failure itself needs an even weaker comparison. For `T>=T3`, direct integer
arithmetic gives `(27T)^(-1/4)<20`. Also `beta1>=0`. Hence

```text
k_N^(-1)(27T)^(-1/4)exp(-beta1(T))<20/1000=1/50<1,
```

whereas (6) says `E1(T)>1`. Thus the strict DR1 gate rigorously fails at all four
times.

## 7. Exact MP3 blow-up obstruction

With B128's safe normalized constants, the least equality control proposed for
Morosi--Pizzocchero Proposition 4.4 is

```text
R'=-R+(G3_N N3+K3_N N4)R+G3_N R^2+eps3,
R(0)=0.                                                     (MP3)
```

Here `Nj=||v||_Hj` and `eps3=||g||_H3`. The same exact witness gives, on
`[0,delta]`,

```text
eps3(t)>=L^3 At/2,
integral_0^delta eps3(t)dt
 >=L^3 A delta^2/4
 =L^2 [LA delta^2/4]
 >L^2.                                                      (8)
```

The equality solution is nonnegative. Dropping nonnegative terms and multiplying
by `exp(t)` gives

```text
R(delta)>=exp(-delta) integral_0^delta eps3(t)dt>L^2/2,     (9)
```

because `delta<10^-9<1/2` and `exp(-delta)>=1-delta>1/2`.
For `t>=delta`, comparison with

```text
y'=G3_N y^2-y,       y(delta)=R(delta)
```

shows blow-up after at most

```text
tau=-log(1-1/(G3_N R(delta)))
    <2/(G3_N R(delta))
    <2/(3L^2).                                               (10)
```

For (10), `G3_N>6` and therefore `G3_N R(delta)>3L^2`; also
`x=1/(G3_N R(delta))<1/(3L^2)<1/2` and
`-log(1-x)<2x`.

Combining (5) and (10), the maximal equality control has blow-up time strictly
less than

```text
10^-9+2/(3*13895^2)
 =103168523/23168523000000000
 =4.452960726067863e-9
 <T3.                                                       (11)
```

Any control supersolution allowed by Proposition 4.4 with the same nonnegative
estimators dominates the equality solution by scalar comparison; it therefore
cannot remain finite past the blow-up in (11). Larger outward estimators only make
the obstruction worse. Thus MP3 with B128's frozen safe constants cannot certify
any of the four endpoints.

This MP3 conclusion is delimited to the B128 constants. This audit does not prove
that every conceivable sharper Kato/basic constant or every different approximate
solution has the same failure.

## 8. Exact-row numerical diagnostic, not proof

The frozen audit diagnostic converted every exact row only after construction and applied
Gauss--Legendre quadrature directly to the finite sums. There is no time-stepper and
no interpolation of solver output. Orders 128 and 256 give the following order-256
values; `rel change` is their relative difference. Neither column is directed
interval arithmetic, so the min/max of the two orders is only a diagnostic
convergence envelope, not a certified bound.

| time | quantity | order-256 value | 128-to-256 relative change |
| --- | --- | ---: | ---: |
| `T3` | `E1` | `1.285832723254486e12` | `3.3e-12` |
|  | `I4` | `9.190476689816596e32` | `1.9e-14` |
|  | `I12` | `4.496942539421478e16` | `6.8e-10` |
|  | `beta1` | `8.206179144365909e46` | `1.9e-14` |
| `T35` | `E1` | `1.285832723255117e12` | `1.5e-11` |
|  | `I4` | `9.190476689816586e32` | `3.0e-14` |
|  | `I12` | `4.496942539421617e16` | `9.5e-10` |
|  | `beta1` | `8.206179144365898e46` | `3.0e-14` |
| `T4` | `E1` | `1.285832723255302e12` | `2.2e-11` |
|  | `I4` | `9.190476689816560e32` | `4.3e-14` |
|  | `I12` | `4.496942539421654e16` | `7.0e-9` |
|  | `beta1` | `8.206179144365876e46` | `4.3e-14` |
| `T6` | `E1` | `1.285832723255010e12` | `2.9e-8` |
|  | `I4` | `9.190476689816985e32` | `2.4e-11` |
|  | `I12` | `4.496942540731274e16` | `9.0e-7` |
|  | `beta1` | `8.206179144366255e46` | `2.4e-11` |

The near saturation across endpoints is plausible: the defect rows have rates up
to `3,686,196,908`, so most positive-norm mass is concentrated in a much shorter
initial layer. This interpretation is diagnostic only.

For MP3, order 256 gives

```text
integral eps3                         ~=6.55630681084e20,
integral (G3_N N3+K3_N N4-1)         ~=3.51144199e15.
```

These values reinforce the exact blow-up argument but are not used in it.

## 9. Permanent certificate

The exact fail-closed certificate is repository-relative:

```text
tests/test_b131_b96_direct_aposteriori_no_go.py
```

Focused replay:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider \
  tests/test_b131_b96_direct_aposteriori_no_go.py -q
```

The certificate fails on source-hash drift, B116 center/defect row-digest drift,
loss of the fixed 22-row channel or its exact `f(0)`, `A`, `M`, and `delta`, loss
of `E1>1`, loss of any of the four DR1 comparisons, or loss of any intermediate
MP3 comparison. It reconstructs a canonical mathematical digest and rejects
predeclared mutations. The frozen scratch replay that produced the nondirected
table in Section 8 had SHA-256
`f515a55f60295b0171dd67073736fc49f21fb46785eeac88145bd5dfc3c58811`;
that floating diagnostic is audit provenance only and is not executed by the
permanent certificate.

## 10. Strict truth boundary and recommendation

Proved here:

1. the exact finite B96 first-Picard center satisfies all qualitative regularity
   requirements of DR1 and MP3;
2. its exact full Navier--Stokes residual is (1);
3. DR1 with B128's normalized explicit Dashti--Robinson constant fails at all four
   requested endpoints;
4. MP3 with B128's safe normalized order-three constants has no finite control
   supersolution through even `T3`.

Not proved here:

1. no statement about existence, nonexistence, regularity, or singularity of the
   exact Navier--Stokes solution;
2. no B95 endpoint `A/D/R` trace or global continuation;
3. no no-go for DR1 or MP3 around a higher-order or validated numerical center;
4. no rigorous enclosure of the diagnostic quadrature table.

Recommendation: do not build a directed integrator merely to evaluate DR1 or MP3
on `H+D^(1)`; the exact lower witnesses already falsify both. If an a posteriori
bridge is pursued, spend validation effort on a center that resolves substantially
more of the initial nonlinear layer. The residual, rather than theorem
applicability or quadrature resolution, is the decisive obstruction here.

Immediate B132 obligation: do **not** transfer this classification to the distinct
exact B125 projected center `c2`. Its residual is the vertical-portal source `g2`,
not the finite first-Picard defect (1). A cheap follow-up should start from the
permanent exact `g2'(0)` rows, select a scalar channel, and derive from the projected
evolution a rigorous local cap for that channel of `g2''` on a predeclared interval.
Only then can the argument in Sections 5 and 7 be replayed for `c2`. B125/B126's
existing energy bounds do not supply that local high-derivative cap, so the `c2`
classification remains **UNDECIDED** here.

The permanent promotion is confined to this proof, its independent review, and
its exact pytest certificate. It does not edit the B96, B116, or B128 inputs.
