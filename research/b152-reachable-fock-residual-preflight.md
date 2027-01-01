# B152 reachable off-ladder Fock-residual preflight

Date: 2026-08-30
Status: open
Scope: active rational reachable-tube design; the exact jet and selected
homogeneous boundary is proved in
`proofs/b152-reachable-fock-jet-boundary.md`

## Objective and exact budget

B151 proves the actual-history transposition identity

```text
-Im u_k0,x(T4)=integral_0^T4 [psi(t),R(t)]_R dt
```

and excludes a universal scalar total-energy correction, including on the
frozen launch's invariant lattice. Its adverse quartet is a legal comparison
state, not a state proved reachable from B56. B152 asks for a support estimate
on the actual reachable set.

The endpoint allowance is

```text
X*=150406478727049/250000000
  =601625.914908196.
```

An energy-normalized nondissipative support rate must pass

```text
integral_0^T4 m(t)_+dt
<150406478727049/188476237182250000000.
```

## Frozen launch and finite core

Use

```text
e=(0,0,1),
k0=a=(-338,1690,0),
b=(1690,338,0),
r_d=k0-d e,
lambda=2970344.
```

The sealed B56 launch gives

```text
x(0)=-1/8788,
u_2e(0)=(2/9,0,0),
u_r2(0)=0,
u'_2e(0)=(-8/9,0,0),
u'_e(0)=(-1,0,0),
u'_r2(0)=0,
(a dot u_2e)/lambda=-1/39546.
```

Thus the `2e` leg of the B151 universal quartet is present with small
normalized amplitude, while its `r_2` leg is absent.

Retain dual depth `D=4` and define

```text
F=supp(U0) union {+/-r_d: |d|<=5}.
```

The 44 launch modes and 22 Hermitian chain modes are disjoint, so `|F|=66`.
The canonical support serialization has SHA-256 digest

```text
247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4
```

Writing

```text
z=P_Fu,
h=(I-P_F)u,
eta=||h||_2^2
```

gives `z(0)=U0` and `eta(0)=0`. The split makes no invariant-support claim.

## Complete material census

For

```text
F_NS(u)=-Lambda u+Q(u,u),
```

the complete first three material fields are

```text
J1=F_NS(U0),
J2=-Lambda J1+Q(J1,U0)+Q(U0,J1),
J3=-Lambda J2+Q(J2,U0)+2Q(J1,J1)+Q(U0,J2).
```

Their complete exact-field census is

| field | support | digest |
| --- | ---: | --- |
| `J1` | 658 | `4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a` |
| `J2` | 7,478 | `98c0f508a9cdbc79c964e767087a4f2c00338adb568fcb224193f9bf94174788` |
| `J3` | 58,142 | `a778a5f92569f2a2059befac3c8d561b394c5c94136ef0395e15913fdcc223eb` |

`Q(U0,U0)` itself has 622 nonzero rows and no target-horizontal-fiber row.
`J2` has five target-fiber rows. At `r_2`,

```text
J2_r2=A*(1,-5,-4394),

A=
127903633641306322383639802736053517639680000
/35277477240236655454725727590844804569.
```

Both `r_2 dot (1,-5,-4394)` and `b dot (1,-5,-4394)` vanish. Therefore

```text
c2(0)=c2'(0)=c2''(0)=0.
```

The first nonzero chain jet is

```text
c2'''(0)=i*A3,

A3=
7826110290392169463701553382098920870665564280615665947244819914277535150080000
/3043975721373276798152013100210754625816411440942507841591021.
```

The bare value `A3*T4^3/6=0.0274241706916513...` has no certified remainder.

## Complete material `R_0` jet

Substitution of the complete material fields into the exhaustive B150
residual gives

```text
R_0(t)=C1*t+(C2+i*B2)*t^2+O(t^3),
```

where

```text
C1=
718989464173375948747138547164843064558703447942613964800000000
/63014919439496274627661627440563270266423237333,

C2=
-140952638704059745800954453048827368111734790668793278487552819200000000
/63014919439496274627661627440563270266423237333,

B2=
26310312894790228091081551648340269295559954998325640149232165241475216708625584456706087239967692415334770106279754939965385342279680000
/1539649318055116797763551370150796394291508365971513202135944358942959827384226372301530840967863461997854612059.
```

Reduced-fraction-text digests are

```text
C1  f50bf56d34e9536fcabd28ef3f123abad7f8f9f2a3b6c10b1f6802bc1ef44c0c
C2  fe5522904b147f40741fb099ee7312759eedeac3eb5717b1d0303d301f8472fa
B2  ea1233ea4d1a9451bc60208dc21c816629c7c2b5695ff3aed97e9a232e535e96
```

Since `B2>0`, the degree-zero dual row gives the favorable quadratic
contribution

```text
-1690 B2 exp[-lambda(T4-t)]t^2.
```

This is not an interval sign. No directed constant bounds the complete
`O(t^3)` remainder, the other residual rows, or the positive-degree dual.

## Selected homogeneous ancestry

The homogeneous amplitude hierarchy is

```text
(partial_t+Lambda)u^[1]=0,

(partial_t+Lambda)u^[m]
=sum_(j=1)^(m-1)Q(u^[j],u^[m-j]).
```

For the declared selected ancestry at `q=r_2`, define

```text
H=48268090,
L=lambda+4=2970348,
delta=2H+4-L=93565836,
v=(1,-5,-4394).
```

The exact selected degree-three source and its complete Duhamel resummation are

```text
(partial_t+L)u_q,sel^[3]=A*t*exp[-(L+delta)t]v,

u_q,sel^[3](t)
=A exp(-L t)
 [1-exp(-delta t)(1+delta t)]/delta^2 v.
```

The scalar factor is positive for every `t>0`, while `b dot v=0`. Thus this
selected `r_2` ancestry stays exactly outside the dangerous chain
polarization for all time.

Pair it with

```text
u_2e^[1](t)=exp(-4t)*(2/9,0,0).
```

The selected degree-four row-zero residual is

```text
R_0,pq^[4](t)
=i*(1690*A/1521)*exp[-(lambda+8)t]
 [1-exp(-delta t)(1+delta t)]/delta^2.
```

It has positive imaginary part, hence a strictly favorable degree-zero dual
pairing, for every `t>0`.

The first adverse channel in this same selected-pair homogeneous family is
degree six. Its leading coefficient is the positive exact rational whose
decimal value is

```text
F6=5.430920712648567...e31.
```

The exact degree-four leading magnitude is

```text
F4=
1080785704269038424141756333119652224055296000000
/317497295162129899092531548317603241121
=3404078462.2027583... .
```

Therefore the leading balance scale is

```text
sqrt(F4/F6)=7.9170438371...e-12.
```

The huge exact `F6` fraction remains scratch evidence until an executable
B152 packet owns its canonical serialization. More importantly, this is not
a full-residual balance: omitted homogeneous trees and the actual-history
dual remain, and the complete target observable has a negative cubic time
coefficient.

## Numerical 66-mode scout

One non-directed reconnaissance run solved

```text
z'=-Lambda z+P_FQ(z,z)
```

using all 330 ordered `F x F -> F` incidences, complex `long double` RK4, and
uniform step counts from 1,024 through 32,768. The finest step was
`1.220703125e-11`. The stable nominal outputs were

```text
2I=0.0002703999459200072,
average |x|=0.00011379151115157335,
action-gate margin factor about 1232.74.
```

Hermitian error stayed below `1.3e-32`, absolute transversality error was about
`1e-9`, and projected energy decreased from `753904589632.1969` to
`2.09877571518517`.

These numbers are not proof evidence. The run omits tail state, finite/tail
and tail/tail interactions, directed rounding, and truncation remainders. Its
signed residual integral was about `1e-17` but changed sign under refinement;
the exactly zero initial integrand was evaluated as about `9.17e-9`. Reject
that signed integral. No maximum `|x|` was reported.

## Reachable tube and tail theorem target

The preferred next theorem is a rational interval enclosure

```text
Z(t)={z:(z-zbar)^*P(t)(z-zbar)<=rho(t)^2},
eta(t)<=eta_bar(t).
```

For a finite normal `y`, construct the exact cross Riesz vector by

```text
[y,P_F(Q(z,h)+Q(h,z))]_R=[L_(y,z),h]_R.
```

The unknown support is then bounded by

```text
sqrt(eta)||L_(y,z)||_2+eta*kappa_y.
```

The tube must pass a directed Nagumo boundary inequality. Its scalar tail
envelope must follow from the Leray--Hopf energy inequality and the exact
finite coefficient equations:

```text
eta'+D_H<=2C(z)_+ eta+G_H(z)^2,
eta_bar(0)=0.
```

For the depth-four actual-history dual, reconstruct the signed finite residual
operator and allocate finite, finite/tail, tail/tail, omitted-dual, interval,
and propagation contributions separately. On rational time slabs the exact
pass gate is

```text
sum_j Delta_t_j M_j<X*.
```

The first useful action subgate is

```text
2I_*=2lambda integral_0^T4 X(t)dt<=1/3,
```

where `X(t)` is a proved tube bound for `|x(t)|`. Equivalently,

```text
integral_0^T4 X(t)dt<=1/17822064,
average X<=156250/1113879.
```

Under it, the depth-four weighted Dyson tail satisfies

```text
sum_(n>=5)(1+n)(1/3)^n/n!<=1/4545,
```

and the principal omitted-dual allocation is

```text
868277^2*1690*T4/4545
=127409936335201/1136250000
=112131.957170694...
<X*/4.
```

This allocation owns no other residual contribution.

## Alternative promotion route

A rigorous homogeneous route must bound the complete frozen-amplitude
remainder, not only the selected `2e+r_2` family. It must also control all
residual rows and the difference between the truncated homogeneous covector
and the actual-history dual. A remainder theorem only for the displayed
selected degree-four and degree-six terms cannot establish a residual sign or
budget.

## Promotion gates

1. Executably reconstruct the 66-mode set and all material-field digests.
2. Freeze the exact complete `R_0` coefficients and their derivation from
   `J1`, `J2`, and `J3`.
3. Build a directed rational tube and zero-start tail-energy envelope.
4. Reconstruct the exact depth-four signed residual operator with the owned
   ladder removed.
5. Pass the action gate or replace it with a deeper-dual tail bound.
6. Allocate every finite, cross, tail/tail, dual-tail, and propagation term.
7. Prove the complete integral strictly below `X_*` by integer
   cross-multiplication.
8. Only then translate the target coefficient into B106/B95 language.

Failure of an outer upper bound is inconclusive. A no-go needs a certified
reachable lower bound.

## Nonclaim

B152 currently proves exact launch jets and one selected homogeneous
resummation. It proves no positive-time sign for the complete residual, no
reachable residual budget, no target endpoint, no strong existence or
uniqueness through `T4`, no continuation, no global or arbitrary-data
regularity, no singularity, and no Clay solution.
