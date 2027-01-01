# B152 reachable Fock-jet boundary

Date: 2026-08-30
Status: proven
Scope: exact launch-jet and selected homogeneous-ancestry boundary; no
reachable residual budget or time-interval sign theorem

## Theorem boundary

Retain the B150--B151 notation

```text
k0=a=(-338,1690,0),
b=(1690,338,0),
e=(0,0,1),
lambda=|a|^2=2970344,
r_d=k0-d e,
x=(a dot u_e)/lambda,
c_d=(b dot u_r_d)/lambda.
```

For the sealed B56 datum `U0`, the following statements are exact.

1. The first three complete material fields have respectively 658, 7,478,
   and 58,142 nonzero Fourier rows, with the canonical digests recorded in
   Section 1.
2. The complete row-zero residual has the coefficientwise launch expansion

   ```text
   R_0(t)=C1*t+(C2+i*B2)*t^2+O(t^3),
   ```

   where `C1>0`, `C2<0`, and `B2>0` are the exact rationals in Section 2.
   Consequently the complete imaginary quadratic coefficient is favorable
   for the degree-zero B151 dual. No bound on the `O(t^3)` remainder is
   currently certified, so this is not a sign theorem on any positive time
   interval.
3. In the homogeneous launch-amplitude expansion, one selected degree-three
   ancestry at `r_2` resums for all `t>=0` to the expression in Section 3.
   Its polarization is exactly `b`-orthogonal for all time. Pairing that
   selected row with the degree-one launch row at `2e` gives a degree-four
   residual whose degree-zero dual contribution is strictly favorable for
   every `t>0`.
These are finite exact algebraic statements about the launch vector field and
one declared homogeneous subtree. They do not prove the B151 residual budget.

## 1. Complete material fields

Use the complete B144 ordered Fourier convolution and write

```text
F(u)=-Lambda u+Q(u,u).
```

The material fields at the finite B56 datum are

```text
J1=F(U0),

J2=-Lambda J1+Q(J1,U0)+Q(U0,J1),

J3=-Lambda J2+Q(J2,U0)+2Q(J1,J1)+Q(U0,J2).
```

They are the first three time derivatives at zero of the local classical
solution issued from `U0`. The complete canonical exact-field census is

| field | nonzero rows | canonical exact-field digest |
| --- | ---: | --- |
| `J1` | 658 | `4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a` |
| `J2` | 7,478 | `98c0f508a9cdbc79c964e767087a4f2c00338adb568fcb224193f9bf94174788` |
| `J3` | 58,142 | `a778a5f92569f2a2059befac3c8d561b394c5c94136ef0395e15913fdcc223eb` |

This is the complete census, not a target-fiber or selected-pair census.
Separately, `Q(U0,U0)` has 622 nonzero rows and no target-horizontal-fiber
row. The complete `J2` has five target-fiber rows. At `r_2`,

```text
J2_r2=A*(1,-5,-4394),

A=
127903633641306322383639802736053517639680000
/35277477240236655454725727590844804569.
```

The vector

```text
v=(1,-5,-4394)
```

is transverse to `r_2=(-338,1690,-2)` and satisfies

```text
r_2 dot v=0,
b dot v=0.
```

Therefore

```text
c_2(0)=c_2'(0)=c_2''(0)=0.
```

The first nonzero material chain jet is

```text
c_2'''(0)=i*A3,

A3=
7826110290392169463701553382098920870665564280615665947244819914277535150080000
/3043975721373276798152013100210754625816411440942507841591021.
```

Its bare Taylor contribution `A3*T4^3/6` is approximately
`0.0274241706916513`. No remainder enclosure accompanies that number.

## 2. Complete row-zero residual jet

The B150 residual is exhaustive:

```text
R_d=(b dot Q_r_d(u,u))/lambda
    +i lambda[x c_(d+1)+conj(x)c_(d-1)].
```

Substituting the complete `J1`, `J2`, and `J3` fields, rather than retaining a
chosen ancestry, gives

```text
R_0(t)=C1*t+(C2+i*B2)*t^2+O(t^3),
```

with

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

Their reduced-fraction-text SHA-256 locks are

```text
C1  f50bf56d34e9536fcabd28ef3f123abad7f8f9f2a3b6c10b1f6802bc1ef44c0c
C2  fe5522904b147f40741fb099ee7312759eedeac3eb5717b1d0303d301f8472fa
B2  ea1233ea4d1a9451bc60208dc21c816629c7c2b5695ff3aed97e9a232e535e96
```

Numerically,

```text
C1= 1.1409829141552948...e16,
C2=-2.2368137570880387...e24,
B2= 1.7088510082299380...e25.
```

The degree-zero actual-history dual row is

```text
psi_0^[0](t)=-1690 i exp[-lambda(T4-t)].
```

Hence its pairing with the displayed imaginary coefficient is

```text
1690 exp[-lambda(T4-t)] Re(i*i*B2*t^2)
=-1690 B2 exp[-lambda(T4-t)]t^2<0.
```

The real coefficients `C1` and `C2` are invisible to this degree-zero row.
This favorable infinitesimal sign is not an interval statement: no directed
bound currently controls the complete coefficientwise `O(t^3)` remainder,
the other residual rows, or the positive-degree actual-history dual rows.

## 3. Selected `2e+r_2` homogeneous ancestry

Introduce a launch-amplitude marker `epsilon` and expand the formal
homogeneous Picard hierarchy

```text
u(t;epsilon)=sum_(m>=1) epsilon^m u^[m](t),

(partial_t+Lambda)u^[1]=0,

(partial_t+Lambda)u^[m]
=sum_(j=1)^(m-1)Q(u^[j],u^[m-j]).
```

At every fixed degree this is a finite Duhamel-tree identity. It does not, by
itself, bound the sum of omitted degrees for the frozen amplitude
`epsilon=1`.

For the selected ancestry, set

```text
p=2e,
q=r_2=k0-2e,
H=48268090,
L=|q|^2=lambda+4=2970348,
delta=2H+4-L=93565836.
```

The selected degree-three source at `q` is exactly

```text
(partial_t+L)u_q,sel^[3]
=A*t*exp[-(2H+4)t]v
=A*t*exp[-(L+delta)t]v,

u_q,sel^[3](0)=0.
```

Variation of constants therefore gives, without a Taylor truncation,

```text
u_q,sel^[3](t)
=A exp(-L t)
  [1-exp(-delta t)(1+delta t)]/delta^2 v.              (1)
```

Indeed,

```text
integral_0^t s exp(-delta s)ds
=[1-exp(-delta t)(1+delta t)]/delta^2.
```

The scalar bracket is positive for every `t>0`, since `exp(delta*t)>1+delta*t`.
Equation (1) remains transverse because `q dot v=0`, and it remains exactly
invisible to the chain coordinate because

```text
b dot u_q,sel^[3](t)=0
```

for every `t>=0`. Its small-time expansion begins with `(A/2)t^2 v`,
recovering the exact selected contribution to `J2_r2`.

The degree-one row at `p` is

```text
u_p^[1](t)=exp(-4t)*(2/9,0,0).
```

The complete ordered interaction of this row and (1), including both orders,
has the selected row-zero residual

```text
R_0,pq^[4](t)
=i*(1690*A/1521)*exp[-(lambda+8)t]
  [1-exp(-delta t)(1+delta t)]/delta^2.                (2)
```

Thus `Im R_0,pq^[4](t)>0` for every `t>0`, and the degree-zero dual pairing is

```text
1690 exp[-lambda(T4-t)]Re(i R_0,pq^[4](t))<0.          (3)
```

The selected degree-four channel is therefore favorable for all positive
time. This statement concerns exactly (2), not the sum of all degree-four
ancestries and not the complete residual.

## 4. Exact 66-mode finite core

Depth four is the smallest actual-history dual depth retaining the two rows
created by the B151 quartet. Define

```text
F=supp(U0) union {+/-r_d: |d|<=5}.
```

The sets are disjoint. The launch contributes 44 modes and the Hermitian
chain contributes 22 modes, so

```text
|F|=66.
```

The canonical support serialization has SHA-256 digest

```text
247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4
```

Writing

```text
z=P_Fu,
h=(I-P_F)u,
eta=||h||_2^2,
```

gives the exact launch conditions

```text
z(0)=U0,
eta(0)=0.
```

This is only a decomposition. It does not assert that `F` is invariant.

## 5. Numerical action scout

Status: numerical evidence

A non-directed numerical projection was run only to decide whether a rigorous
66-mode tube is worth attempting. It solved

```text
z'=-Lambda z+P_FQ(z,z)
```

with all 330 ordered `F x F -> F` incidences, complex `long double` RK4, and
uniform step counts from 1,024 through 32,768 on `[0,T4]`. The finest step was

```text
1.220703125e-11.
```

The stable nominal values were

```text
2I=0.0002703999459200072,
average |x|=0.00011379151115157335,
action-gate margin factor about 1232.74.
```

The Hermitian defect stayed below `1.3e-32`, the absolute transversality defect
was about `1e-9`, and the projected energy decreased from

```text
753904589632.1969
```

to

```text
2.09877571518517.
```

These figures are not interval enclosures. The projected run omits `h`, its
tail energy, finite/tail and tail/tail interactions, directed rounding, and
ODE truncation remainders. The signed residual integral was about `1e-17` but
changed sign under refinement; even its exactly zero initial integrand was
evaluated as approximately `9.17e-9` in floating point. That signed integral
is rejected as evidence. No maximum of `|x|` was recorded.

## 6. Next theorem

Status: open

There are two legitimate promotion routes.

The preferred route is a rational reachable tube. With the 66-mode split,
certify

```text
z(t) in Z(t),
eta(t)<=eta_bar(t)
```

for every Leray--Hopf solution from `U0`, using a directed Nagumo boundary
inequality for `Z(t)` and the distributional tail-energy inequality

```text
eta'+D_H<=2C(z)_+ eta+G_H(z)^2.
```

Propagate the actual-history depth-four dual over that tube, retain every
finite operator sign, and bound finite/tail, tail/tail, omitted-dual, and time
discretization terms by directed rational slabs. The exact pass gate is

```text
sum_j Delta_t_j M_j
<X*=150406478727049/250000000.                           (5)
```

Equivalently, an energy-normalized support rate must satisfy

```text
integral_0^T4 m(t)_+dt
<150406478727049/188476237182250000000.                  (6)
```

The first useful depth-four action subgate is

```text
2lambda integral_0^T4 X(t)dt<=1/3,
```

where `X` is a proved upper bound for `|x|` on the whole tube.

The alternative is a rigorous homogeneous remainder theorem. It must enclose
the complete, not selected, homogeneous sum at frozen amplitude, including
all residual rows and the actual-history dual. A remainder only for (1)--(2)
cannot promote the favorable selected sign.

Failure of an outer enclosure to pass (5) or (6) is inconclusive. A no-go
requires a rigorous reachable lower bound, not a loose upper estimate.

## Nonclaim

B152 presently proves exact launch jets, one exact selected homogeneous
resummation, and its theorem boundary. It proves no positive-time sign for the
complete residual, no reachable residual budget, no B106 or B95 entry, no
strong existence or uniqueness through `T4`, no continuation, no global or
arbitrary-data regularity, no singularity, and no Clay Millennium solution.
