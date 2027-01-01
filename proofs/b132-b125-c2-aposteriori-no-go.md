# B132: exact local a posteriori no-go for the B125 `K=2` projected center

Date: 2026-08-29

## 1. Decision

The B131 conclusion cannot be transferred to the distinct B125 center. Rebuilding
the argument from the B125 projected equation nevertheless gives the following new,
center-specific result.

| route, with the constants frozen by B128 | classification for `c_2` | decisive exact mechanism |
| --- | --- | --- |
| Dashti--Robinson Theorem 6.1 (`DR1`) | **RIGOROUS FAIL** at `T3`, `T35`, `T4`, and `T6` | a single exterior-source coefficient gives a positive rational lower bound for `E1`, while a separately persisted center coefficient makes the exponential threshold smaller |
| Morosi--Pizzocchero Proposition 4.4 at `n=3` (`MP3`) | **RIGOROUS FAIL** at the same four times | the same source coefficient seeds the least Riccati control, and the persisted center coefficient amplifies it enough to force scalar blow-up before `T3` |

The local source interval is extremely small (`delta ~=1.173e-96`). This is not a
trajectory estimate of practical quality. It is sufficient for the binary theorem
decisions because every comparison is exact and the positive-norm gates are much
more sensitive than the projected dynamics.

This is a no-go only for these two sufficient criteria, this exact center, and the
explicit constants frozen in B128. It is not a statement about Navier--Stokes
existence, nonexistence, regularity, or singularity.

## 2. Frozen inputs and independent source reconstruction

Permanent inputs:

| input | SHA-256 |
| --- | --- |
| `proofs/b125-fixed-vertical-band-global-center.md` | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` |
| `tests/test_b125_fixed_vertical_band_global_center.py` | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` |
| `research/b126-fixed-band-source-relative-energy.md` | `1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31` |
| `research/b128-aposteriori-strong-solution-audit.md` | `caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a` |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `tests/test_finite_support_clean_edge_obstruction.py` | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |

Primary sources were read again rather than importing B131's conclusion:

1. Dashti--Robinson, arXiv:math/0701341v1, local PDF
   `/tmp/dashti-robinson-0701341.pdf`, SHA-256
   `e26208c756d7cfa1021b9cff8dd9cb698f98609c20d1ee01aa4d8dbb17750264`.
   Theorem 6.1 and (6.2) are on PDF p. 10.
2. Morosi--Pizzocchero, arXiv:1405.3421v4, local PDF
   `/tmp/morosi-pizzocchero-1405.3421.pdf`, SHA-256
   `8dc5ab466febfce92d18005843a9cbdfdb68dd3d7ef6cdea101c8190e200abc3`.
   Definition 4.1 is on PDF p. 7 and Proposition 4.4, (4.19)--(4.22), is
   on PDF pp. 9--10.

For normalized-Haar Fourier coefficients,

```text
||f||_Hm^2=sum_(k!=0)|k|^(2m)|f_k|_2^2.
```

The source papers use ordinary `L2` measure. The B128 conversion of a quadratic
source constant is therefore multiplication by `(2pi)^(3/2)`. The constants used
here are exactly

```text
k_N  =72*2^(3/4)*(2pi)^(3/2),
G3_N =(219/500)*(2pi)^(3/2),
K3_N =(323/1000)*(2pi)^(3/2).
```

The elementary inequalities `pi>3` and `sqrt(6)>12/5` imply

```text
(2pi)^(3/2)>72/5,  k_N>1000,  G3_N>6,  K3_N>4.          (1)
```

No B96 or B116 constructor is imported by the replay. The 44 exact B56 rows are
literal Gaussian rationals, and Leray projection, curl, convolution, `E_2`, and all
time-zero differentiations are rebuilt using only the Python standard library.

## 3. Signs and the two theorem obligations

Write

```text
Q(u,v)=P_sigma(u cross curl v)=-P_sigma[(u dot grad)v]
```

when `u=v` (the two bilinearizations agree after summing both orders). B125 gives

```text
c_t=Delta c+E_2 Q(c,c),                c(0)=U0,
g_2=(I-E_2)Q(c,c).
```

Thus the conventional full-equation defect is

```text
r_c=c_t-Delta c-Q(c,c)=-g_2.                            (2)
```

This agrees with both primary-source conventions:

- Dashti--Robinson write `A=-P_sigma Delta` and
  `B(u,u)=P_sigma[(u dot grad)u]=-Q(u,u)`, so their residual is (2).
- Morosi--Pizzocchero define `P(v,w)=-L(v dot grad w)` and
  `e(c)=c_t-Delta c-P(c,c)=-g_2`.

The sign is immaterial to the norms, but it is fixed rather than inferred.
Because B125 proves that `c_2` is a global smooth mean-zero solution, all qualitative
regularity assumptions in DR1 and MP3 hold. Also `c_2(0)=U0`, so both datum-error
terms vanish.

For DR1 define

```text
E1(T)  =integral_0^T ||g_2(t)||_H1 dt,
I4(T)  =integral_0^T ||c_2(t)||_H1^4 dt,
I12(T) =integral_0^T ||c_2(t)||_H1 ||c_2(t)||_H2 dt,
beta1  =(27 k_N^4/4)I4+(k_N^2/2)I12.
```

Dashti--Robinson (6.2), after normalization, is the strict gate

```text
E1(T)<k_N^(-1)(27T)^(-1/4) exp(-beta1(T)).               (DR1)
```

For MP3 the least equality control with tautological estimators is

```text
R'=[-1+G3_N||c_2||_H3+K3_N||c_2||_H4]R
   +G3_N R^2+||g_2||_H3,
R(0)=0.                                                   (MP3)
```

Any admissible larger estimators and any control supersolution dominate this least
equality solution by scalar comparison.

## 4. Exact launch jets and strongest scalar channel

The independent exact reconstruction first reproduces

```text
U0: 44 modes,
digest 090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4,
g_2(0)=0.
```

Put

```text
c_1=c'(0)=Delta U0+E_2Q(U0,U0).
```

Then

```text
g_2'(0)=(I-E_2)[Q(c_1,U0)+Q(U0,c_1)].                   (3)
```

The replay obtains 160 modes and the permanent digest

```text
3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508.
```

The greatest absolute scalar among all real and imaginary vector components is tied
by Hermitian symmetry. The deterministic positive representative is

```text
k*=(6591,2197,3), component 1 (zero based), real part,
|k*|^2=48268099,  6947^2<|k*|^2<6948^2,
A:=Re (g_2'(0)_(k*))_1
 =30889936520125956292726796700/3979371285238477
 ~=7.762516816340442e12.                                 (4)
```

As a separate exact cross-check, differentiation once more gives

```text
c_2jet=Delta c_1+E_2[Q(c_1,U0)+Q(U0,c_1)],
g_2''(0)=(I-E_2)[Q(c_2jet,U0)+2Q(c_1,c_1)+Q(U0,c_2jet)]. (5)
```

The field in (5) has 2,952 modes and digest

```text
4cc35e203f0fa0dc9e997dea60b3c4c2a0efee88d6de0855e4f01035178b3908.
```

At the selected scalar its real and imaginary parts are

```text
-2981996780994818140606369664322573000/3979371285238477,
-503333496465815717648812394928425/3979371285238477.
```

In particular the real second jet divided by `A` is exactly `-96536190`. This
launch jet is a diagnostic cross-check; the proof below uses a uniform interval cap,
not continuity or this time-zero value alone.

## 5. Rigorous local cap for `g_2''`

For a mean-zero Fourier field set

```text
W_s(u)=sum_(k!=0)|k|^s |u_k|_2.
```

The exact replay uses the rational majorant

```text
Y_s(u)=sum ceil(|k|)^s sum_components(|Re u_kj|+|Im u_kj|)>=W_s(u).
```

For every integer `s>=1`, coefficient convolution, contraction of Leray and `E_2`,
and `|p+q|^s<=2^(s-1)(|p|^s+|q|^s)` give

```text
W_s(Q(u,v))
 <=2^(s-1)[W_s(u)W_1(v)+W_0(u)W_(s+1)(v)].              (6)
```

For `s=0`, directly

```text
W_0(Q(u,v))<=W_0(u)W_1(v).                               (7)
```

These are normalized-Fourier estimates with no hidden volume factor. B125 smoothness
allows termwise Dini estimates; equivalently, apply them to horizontal Galerkin
approximants and pass by lower semicontinuity.

Let `y=W_5(c)` and `z=W_7(c)`. Mean zero gives `W_0,W_1<=y`, while Cauchy--Schwarz
gives `W_6<=sqrt(yz)`. Equations (6)--(7) and the projected equation imply

```text
D^+ y<=-z+16y^2+16y^(3/2)sqrt(z)
      <=144y^3,                                           (8)
```

where `16y^(3/2)sqrt(z)<=z/2+128y^3` and `y>=1` on the only
nontrivial comparison branch.

The exact initial majorant is

```text
Y5=12076087555770010413879228446710747433631610
   /35814341567146293
   ~=3.371858039922145e26.
```

Define

```text
tau5=1/(576Y5^2),              B=2Y5.                    (9)
```

Comparison with `q'=144q^3`, `q(0)=Y5`, proves

```text
W_5(c(t))<=B for 0<=t<=tau5,
tau5~=1.526999703565723e-56.                              (10)
```

For `j=0,1,2,3`, (6)--(7) then give

```text
W_j(c')<=P_j:=B+2^j B^2.                                 (11)
```

Differentiate the projected equation. Exact bilinearity yields

```text
W_0(c'')<=C0:=P2+B(P0+P1),
W_1(c'')<=C1:=P3+B(P0+2P1+P2).                           (12)
```

Finally,

```text
g_2''=(I-E_2)[Q(c'',c)+2Q(c',c')+Q(c,c'')],
|Re (g_2'')_(k*,1)|
 <=M:=C0 B+2P0P1+B C1                                   (13)
```

throughout (10). Every number in (9)--(13) is rational. The replay obtains

```text
M~=3.309154871139696e108,
delta:=min(tau5,A/(2M))~=1.172885089791367e-96.           (14)
```

No sampled trajectory or floating comparison enters (14).

## 6. Exact residual lower bound

Let

```text
f(t)=Re (g_2(t)_(k*))_1.
```

Equations (3)--(4) give `f(0)=0`, `f'(0)=A`. Equations (13)--(14) give, for
`0<=t<=delta`,

```text
|f'(t)-A|<=Mt<=A/2,
f'(t)>=A/2,
f(t)>=At/2.                                               (15)
```

With `L=6947<|k*|`,

```text
E1(T3)>=integral_0^delta L|f(t)|dt
      >=L A delta^2/4
      =:E_* >10^(-200).                                  (16)
```

The non-directed decimal is

```text
E_*~=1.854602292727076e-176.
```

The replay stores the full numerator and denominator and performs the exact
comparison in (16). Nonnegativity makes the same lower bound valid at every later
requested endpoint.

## 7. A center coefficient persisted from energy alone

This step does not assume that any horizontal-mean shear row remains a pure heat
row. Such an assumption would be unjustified because later nonzero-horizontal pairs
can feed horizontal-mean grades.

Choose instead the exact launch coefficient

```text
k0=(6591,-2197,0),
lambda0=|k0|^2=48268090,
Re (U0_(k0))_1=-402051,
6947<|k0|<6948.                                           (17)
```

B125's exact energy identity and the exact launch norm give

```text
||c(t)||_2<=||U0||_2<868277=:E.                           (18)
```

For completeness, the coefficient estimate used next comes from the convective
form, not from discarding a derivative in the curl form. If `p+q=k`, divergence
freedom gives `c_p dot q=c_p dot k`. Cauchy--Schwarz in the convolution index and
Leray contraction therefore give

```text
|Q(c,c)_k|_2<=|k| ||c||_2^2.                              (19)
```

The coefficient ODE, (18)--(19), and (17) give the uniform rational bound

```text
|d/dt Re(c_(k0))_1|
 <=lambda0 E+6948 E^2
 =P=5280041656150022.                                    (20)
```

Set

```text
eta=402051/(2P)
   =402051/10560083312300044
   ~=3.807271099193924e-11.                               (21)
```

Then for every `0<=t<=eta`,

```text
|Re(c_(k0)(t))_1|>=402051/2,
||c(t)||_H1>=6947*402051/2,
||c(t)||_H4>=6947^4*402051/2.                             (22)
```

This persistence is derived solely from the sealed energy identity and the exact
launch coefficient. It is independent of the `W_5` source bootstrap.

## 8. DR1 fails at all four endpoints

Since `eta<T3`, (22) gives

```text
I4(T3)>=eta*(6947*402051/2)^4=:I_*,
I_*~=1.448130169862071e26.                                (23)
```

Using `I12>=0` and (1),

```text
beta1(T3)>(27*10^12/4)I_*>1000.                           (24)
```

The exact lower bound in the replay is approximately `9.775e38`; only the final
integer comparison in (24) is used.

For any requested `T>=T3`, direct integer arithmetic gives

```text
(27T)^(-1/4)<20,
k_N^(-1)(27T)^(-1/4)<1/50.                               (25)
```

The elementary series bound `e^5>10` and (24) imply

```text
exp(-beta1(T))<10^(-200).                                 (26)
```

Combining (16), (25), and (26),

```text
E1(T)>10^(-200)
     >k_N^(-1)(27T)^(-1/4)exp(-beta1(T)).
```

Thus the strict DR1 inequality is false at

```text
T3=3e-7, T35=3.5e-7, T4=4e-7, T6=1e-6.                  (27)
```

## 9. MP3 fails before `T3`

On `[0,eta]`, (1) and (22) make the linear coefficient in MP3 at least

```text
a0=4*(6947^4*402051/2)-1
  =1872838539788826841061>0.                              (28)
```

The exact replay verifies `delta<eta`. Since the least equality solution is
nonnegative, (15)--(16) and (28) first give

```text
R(delta)>=integral_0^delta ||g_2(t)||_H3 dt
        >=L^3 A delta^2/4
        =L^2 E_*>10^(-200).                              (29)
```

Dropping the nonnegative quadratic and source terms on `[delta,eta]` gives

```text
R(eta)>=R(delta) exp[a0(eta-delta)].                      (30)
```

Exact rational comparison gives

```text
a0(eta-delta)>4000                                       (31)
```

(its non-directed value is about `7.130404046e10`). Since `e>2` and
`2^10>10^3`, (29)--(31) imply the deliberately weak bound

```text
R(eta)>10^200.                                            (32)
```

After `eta`, discard all nonnegative linear-growth and source contributions and use
`G3_N>6`:

```text
R'>=-R+6R^2.                                              (33)
```

The equality comparator starting at any `R0>10^200` blows up after

```text
-log(1-1/(6R0))<2/(6R0)<1/(3*10^200).                    (34)
```

Here `-log(1-x)<2x` for `0<x<1/2`. The replay verifies exactly

```text
eta+1/(3*10^200)<T3.                                     (35)
```

Therefore the least MP3 equality control blows up before `T3`. Any admissible
growth/error estimators are no smaller than the tautological ones, and any control
supersolution dominates the equality control. Hence Proposition 4.4 with the B128
order-three constants cannot certify any endpoint in (27).

## 10. Fail-closed permanent certificate

Permanent executable certificate:

```text
tests/test_b132_b125_c2_aposteriori_no_go.py
```

Run from the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q tests/test_b132_b125_c2_aposteriori_no_go.py
```

The certificate is self-contained apart from its hash-locked permanent evidence
files. It fails closed on source drift, literal launch drift, loss of `g_2(0)=0`,
either launch jet digest, witness drift, failure of the rational local source
comparison, failure of center persistence, loss of the DR comparison, loss of the MP
amplification or blow-up comparison, or canonical-payload drift. Its expected
canonical payload digest is

```text
8a3248591b956ca0f426fa50911cfc35606d3fd80231e766696ddc59b52929ed.
```

The printed decimals are diagnostics only; all decisive branches compare
`fractions.Fraction` values or integers. The certificate is enforced by the
repository Ruff formatter and checker. It writes no bytecode under the displayed
invocation.

## 11. Strict truth boundary

Proved in this permanent packet:

1. the signs of the B125 defect agree with the independently read DR and MP source
   conventions;
2. the permanent `g_2'(0)` oracle is independently reproduced and its strongest
   scalar channel is selected exactly;
3. an explicit `W_5` comparison supplies a rigorous, non-sampled cap for that
   channel of `g_2''` on a predeclared interval;
4. DR1 with B128's explicit normalized constant fails for the exact B125 `c_2`
   center at all four requested endpoints;
5. MP3 with B128's safe normalized order-three constants has no finite control
   through `T3`, hence fails at all four endpoints.

Not proved:

1. no statement about existence, nonexistence, regularity, singularity, or blow-up
   of the full three-dimensional Navier--Stokes solution;
2. no B95 endpoint `A/D/R` trace and no global continuation theorem;
3. no no-go for a different reconstruction, a higher vertical-band center, a
   sharper theorem, or unknown optimal bilinear constants;
4. no validated numerical trajectory and no transfer of any B131 center estimate;
5. no Clay Millennium result.

The useful conclusion is narrow: direct evaluation of DR1 or B128's MP3 control on
the exact `K=2` projected center is already falsified by exact local information, so
a future validated-integration effort should target a more accurate full-equation
center or a genuinely different continuation criterion.
