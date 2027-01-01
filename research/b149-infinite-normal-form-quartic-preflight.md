# B149 infinite normal-form and quartic-ladder preflight

Date: 2026-08-30
Status: preflight gates closed by the B149 proof and executable certificate

## Why B148 points here

B148 proves that one cubic coefficient cannot close the explicit infinite
family in `R3=DB2[Q]`. A finite cutoff is not the only response. The family is
one-dimensional, and its heat rates grow quadratically. Solving a separate
normal-form ODE for every heat block produces coefficients with `n^-2` decay.
That opens an infinite-storage route that is unavailable for a generic
three-dimensional lattice family.

The route has two logically separate questions.

1. Does the infinite cubic storage exist and obey a legitimate chain rule for
   every Leray--Hopf solution?
2. Even if it does, can its quartic derivative be absorbed below the B146
   signed threshold?

The second question already has an exact adverse witness. It can be certified
without pretending the first question is closed.

## Exact heat-block coefficients

For every nonzero integer `n`, set

```text
A_n=lambda+2n^2+2n+2.
```

For nonnegative rates `A,r`, define

```text
J(A,r;s)=[exp(-r s)-exp(-A s)]/(A-r),  A!=r,
J(A,A;s)=s exp(-A s).
```

The unique zero-initial-value solution of

```text
h_n'+A_n h_n=g,
h_n(0)=0
```

is

```text
h_n(s)=[J(A_n,lambda;s)-J(A_n,lambda+2;s)]/2.
```

Writing

```text
d_n=A_n-lambda=2(n^2+n+1),
```

the nonresonant heat atoms are

```text
h_n=
 exp(-lambda s)/(2d_n)
-exp(-(lambda+2)s)/(2(d_n-2))
+exp(-(lambda+d_n)s)/(d_n(d_n-2)).
```

The excluded mean-zero index `n=0` and the admissible index `n=-1` are the two
solutions of `d_n=2`. Only `n=-1` therefore needs the resonant formula

```text
h_-1=
 [exp(-lambda s)-exp(-(lambda+2)s)]/4
 -(s/2)exp(-(lambda+2)s).
```

Since `g(s)>=0`, every `h_n>=0`. Also `g(s)<s`, so

```text
0<=h_n(s)
 =integral_0^s exp[-A_n(s-r)]g(r)dr
 <=s/A_n
 <=T4/A_n
 <=T4/n^2.
```

## Certified infinite-family theorem

Let `C_n(u)` be the complete Hermitian cubic orbit with modes

```text
e,
n e,
s_n=k0-(n+1)e.
```

The symmetrized B144 identity proves

```text
|C_n(u)|<=M3 |u_e| |u_ne| |u_s_n|,
M3=4*1724^2=11888704,
```

Cauchy--Schwarz gives absolute endpoint convergence of

```text
P3_infinity(s,u)=sum_(n!=0) h_n(s) C_n(u)
```

on `L2`. It vanishes at `s=0`. It also vanishes on the frozen launch because
every `s_n` has horizontal coordinate `k0`, which is absent from the B56
support.

For heat-rate truncations

```text
J_R={n!=0:A_n<=R},
```

each finite `P3^J_R` is a legal Fourier-cylinder polynomial. Passing its chain
rule to `R=infinity` requires all of the following, with explicit constants:

1. absolute endpoint convergence;
2. pointwise convergence of the cancelled cubic family;
3. a dominated-convergence owner for that cubic family; and
4. an integrable owner for the quartic derivatives.

B146's fixed-output coefficient estimate

```text
|Q_j(u,u)|<=|j|E
```

owns the fourth term. Define

```text
H0=sup_n h_n,
H1^2=sum_n n^2 h_n^2,
Hs^2=sum_n [lambda+(n+1)^2]h_n^2.
```

The `T4/n^2` bound makes all three finite in one dimension and yields a bound
of the form

```text
|sum_n h_n DC_n[Q]|<=M3 E^2(H0+H1+Hs).
```

The B149 proof owns the exact tensor normalization, orbit multiplicity,
rational series constant, and integrated truncation passage. It proves

```text
H0<T4, H1<2T4, Hs<2T4,
|sum h_n DC_n[Q]|<5 M3 T4 E^2.
```

This is time-integrable because `E(t)<=E(0)`. In three dimensions, the
analogous shell count destroys the same elementary square summability. B149
does not extend this argument to the other full-lattice cubic families
without a different cancellation or norm.

## Exact quartic ladder

Set

```text
r3=k0-3e,
a=k0,
b=(1690,338,0),
u_+/-e=x a,
u_+/-r3=-z b.
```

Repeated exact B144 bilinear substitution gives

```text
V_r2=i lambda b,
V_r1=lambda^2 b,
V_k0=-i lambda^3 b.
```

Only `V_r2` is a raw witness coefficient of `Q(u,u)`; the next two values are
recursive substitutions inside the quartic derivative.

The `n=1` cubic storage therefore generates the quartic terminal pairing

```text
R4=1690 lambda^3 x^3 z h_1(s).
```

At `x=z=251`, the certified physical ledger is

```text
E=748538569376<868276^2,
R4/(h_1 E)=234848425728228076960,
2D/E=lambda+10=2970354.
```

The complete residual must be evaluated on this field. In particular, B149
must prove directly that the B147 quadratic term, B148 pair storage, uncancelled
cubic family, and every other retained cubic block vanish on this witness or
include them with their actual signs. Isolating only the new quartic term is
not a valid obstruction.

## Proposed exact scalar stop gate

Set

```text
C=lambda+10,
delta=1/(2C)=1/5940708,
q0=1-lambda delta=742591/1485177.
```

For `0<s<=delta`, the elementary lower bound is

```text
h_1(s)>q0(s^2/4-s^3/6).
```

If the complete ladder witness leaves only the displayed adverse quartic
term, every scalar multiplier enforcing the corresponding universal
full-state comparison must obey

```text
beta'+C beta
 >=234848425728228076960 h_1(s).
```

The rational integrating-factor and low-mode retention argument then gives

```text
beta(T4)
>4808432676871718405741198560838684533252339
 /206049003477702066786793669161175570348800000,

beta(T4)868276^2
>226568302539101923073576954697282039386329228529079979
 /12878062717356379174174604322573473146800000
=17593352937.6080....
```

This exceeds

```text
X*=150406478727049/250000000
```

by more than four orders of magnitude. Exact replay and complete-residual
isolation reject the infinite explicit cubic storage plus scalar-energy
ansatz. They do not reject a degree-four storage, a generating
function, the infinite full-family storage with additional cancellations, or
a reachable-set argument.

## Closed executable packet

1. Strictly attach B148 and the frozen B56 launch.
2. Reconstruct `J`, the nonresonant `h_n` atoms, and the resonant `n=-1`
   formula without floating transcendental evaluation.
3. Directly replay the three bilinear ladder levels and physical Hermitian
   normalization.
4. Enumerate every residual term surviving on the quartic witness.
5. Reconstruct the exact beta comparison and positive gap above B146.
6. Reconstruct the infinite-family tensor, endpoint, chain-rule, truncation,
   and quartic-majorant constants.
7. Emit a narrow quartic obstruction only if the complete witness residual is
   adverse with the stated sign.

The closed proof is
[`proofs/b149-infinite-normal-form-quartic-obstruction.md`](../proofs/b149-infinite-normal-form-quartic-obstruction.md).

No B149 result implies a stronger endpoint, B106 or B95 entry, strong
existence, uniqueness, continuation, arbitrary-data or global regularity, or
a Clay solution.
