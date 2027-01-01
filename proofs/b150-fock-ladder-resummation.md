# B150 bidirectional Fock-ladder resummation

Date: 2026-08-30
Status: exact structural theorem for one complete vertical interaction ladder;
the off-ladder residual remains uncontrolled in sign and size

## Theorem

Let

```text
k0=a=(-338,1690,0),
b=(1690,338,0),
e=(0,0,1),
lambda=|a|^2=|b|^2=2970344,
r_d=k0-d e,  d in Z.
```

For a real divergence-free Leray--Hopf solution, define

```text
x(t)  =(a dot u_e(t))/lambda,
c_d(t)=(b dot u_r_d(t))/lambda.
```

There are exact residuals `F_e` and `R_d`, defined from the complete
Navier--Stokes convolution below, for which

```text
x'=-x+F_e,

c_d'=-(lambda+d^2)c_d
     -i lambda[x c_(d+1)+conj(x)c_(d-1)]
     +R_d.
```

The two displayed nearest-neighbor terms are the complete interactions of the
`a`-polarized `+/-e` pair with the `b`-polarized vertical chain. They are not a
one-sided model. After the Fourier transform in `d`, the homogeneous ladder
is

```text
C_t=C_theta_theta-lambda C
    -i lambda[x e^(-i theta)+conj(x)e^(i theta)]C.
```

The bracket multiplying `-i lambda` is real. Consequently the entire
bidirectional ladder is skew-adjoint apart from heat, and for every prescribed
`x` in `L1_local`,

```text
||C(t)||_2<=exp[-lambda(t-s)]||C(s)||_2.
```

When the low coordinate is itself unforced, `x'=-x`, the backward terminal
observable `-1690 Im c_0` has an exact entire bivariate Fock resummation

```text
V(s,x,c)=1690 Re sum_(p,q>=0)
 i(-i)^(p+q) lambda^(p+q) f_pq(s)
 x^p conj(x)^q c_(p-q),
```

where

```text
f_00=exp(-lambda s),

f_pq'+[lambda+(p-q)^2+p+q]f_pq
 =f_(p-1,q)+f_(p,q-1).
```

The series and its low-coordinate derivatives converge on every bounded
energy ball. Along the full equations it obeys the exact Leray--Hopf
coefficientwise identity

```text
d/dt V(T-t,x(t),c(t))=D_x V[F_e]+D_c V[R].
```

Thus every repeated `+/-e` normal-form degree has been summed and removed.
The remaining problem is the explicit off-ladder defect on the right. B150
does not bound that defect below the B146 budget.

## 1. Exact bidirectional interaction

For transverse Fourier data, write the B144 ordered interaction as

```text
B(p,v;q,w)=P_(p+q)[v cross (i q cross w)].
```

Adding the two orders at output `r=p+q` gives

```text
S_r(p,v;q,w)
=-i P_r[((r dot v)w)+((r dot w)v)].
```

For either pair

```text
(e,a),     (r_(d+1),b),
(-e,a),    (r_(d-1),b),
```

the output is `r_d`, while

```text
r_d dot a=lambda,
r_d dot b=0,
P_r_d b=b.
```

Therefore, for every integer `d`, both complete ordered-pair sums equal

```text
-i lambda b
=(-5019881360 i,-1003976272 i,0).
```

This vector orientation is important: `b=(1690,338,0)`. No coordinate shift
and no extra Hermitian factor is present.

Reality gives `u_-e=conj(u_e)`. Extracting the declared scalar projections
therefore yields exactly

```text
-i lambda x c_(d+1),
-i lambda conj(x)c_(d-1).
```

Every interaction not represented by those two scalar projections is left in
the residual; no invariance assumption is made.

## 2. Exhaustive residual

Let `Q_j(u,u)` be the complete B144 convolution at mode `j`. Define

```text
F_e=(a dot Q_e(u,u))/lambda,

N_d=(b dot Q_r_d(u,u))/lambda,

R_d=N_d+i lambda[x c_(d+1)+conj(x)c_(d-1)].
```

The definition of `R_d` contains all other convolution pairs, all
complementary polarizations of `u_+/-e` and `u_+/-r_d`, and every off-ladder
mode. Since fixed Fourier coefficients of a Leray--Hopf solution are
absolutely continuous, the projected equations in the theorem are genuine
coefficientwise identities.

## 3. Generating equation and contraction

With normalized circle measure `dtheta/(2 pi)`, set

```text
C(theta,t)=sum_(d in Z)c_d(t)e^(i d theta),
R(theta,t)=sum_(d in Z)R_d(t)e^(i d theta).
```

The two shifts obey

```text
sum_d c_(d+1)e^(i d theta)=e^(-i theta)C,
sum_d c_(d-1)e^(i d theta)=e^(i theta)C.
```

The homogeneous generating equation follows. Its potential is real before
multiplication by `-i`, because

```text
x e^(-i theta)+conj(x)e^(i theta)
=2 Re[x e^(-i theta)].
```

Finite Fourier projections of this multiplication operator remain
skew-Hermitian. Their exact energy identity is

```text
0.5 d/dt ||C||_2^2
+||C_theta||_2^2
+lambda||C||_2^2=0.
```

Galerkin passage gives the same homogeneous identity for any prescribed
locally integrable `x(t)`. No smallness of `x` is required. This is the
cancellation that every one-sided finite-degree normal form loses.

## 4. Bivariate Fock coefficients

For the closed homogeneous extended system, let `s=T-t`. For `p,q>=0`, use
the recurrence in the theorem, zero initial data at positive total degree,
and the convention that a negative index is zero. Duhamel induction proves

```text
f_pq(s)>=0.
```

The heat rate has three exact contributions:

```text
lambda+(p-q)^2       from c_(p-q),
p+q                  from x^p conj(x)^q.
```

Differentiating a monomial in the proposed `V` shows that multiplication by
either ladder interaction maps a predecessor phase to its successor:

```text
(-i)[i(-i)^(m-1)]=i(-i)^m.
```

The coefficient recurrence cancels every term. Hence

```text
V(0,x,c)=1690 Re(i c_0)=-1690 Im c_0,
d/dt V(T-t,x(t),c(t))=0
```

along the closed homogeneous system. Including `F_e` and `R` leaves exactly
the two Fréchet derivative terms in the theorem.

The contraction statement in Section 3 allows an arbitrary prescribed low
history. The state-only Fock formula in this section specifically uses
`x'=-x`; when `F_e` is nonzero, its complete effect is the declared
`D_xV[F_e]` defect.

## 5. Monotone atoms recover B148 and B149

Along `q=0,p=d`, write `f_d=f_(d,0)`. Then

```text
f_d'+[lambda+d(d+1)]f_d=f_(d-1),
f_0=exp(-lambda s).
```

The Laplace transform is

```text
fhat_d(z)=product_(j=0)^d [z+lambda+j(j+1)]^-1.
```

The exact denominator identity

```text
product_(0<=m<=d,m!=j)[m(m+1)-j(j+1)]
=(-1)^j (d-j)!(d+j+1)!/(2j+1)
```

gives

```text
f_d(s)=sum_(j=0)^d
 (-1)^j(2j+1)/[(d-j)!(d+j+1)!]
 exp[-(lambda+j(j+1))s].
```

The first three members are

```text
f_0=exp(-lambda s),

f_1=[exp(-lambda s)-exp(-(lambda+2)s)]/2,

f_2= exp(-lambda s)/12
    -exp(-(lambda+2)s)/8
    +exp(-(lambda+6)s)/24.
```

These are exactly the B147 covector, B148 coefficient `g`, and B149 selected
cubic coefficient `h`. B150 is therefore a resummation of the certified
sequence, not a new formal analogy.

## 6. Entire convergence and energy domain

Let

```text
G_m=sum_(p+q=m)f_pq.
```

Dropping the nonnegative `(p-q)^2` term and summing the two predecessor
sources gives

```text
G_m'+(lambda+m)G_m<=2G_(m-1).
```

Induction yields the sharp elementary majorant

```text
G_m(s)
<=exp(-lambda s)[2(1-exp(-s))]^m/m!
<=exp(-lambda s)(2s)^m/m!.
```

Consequently, for every finite `rho`,

```text
sum_(p,q)lambda^(p+q)rho^(p+q)f_pq(s)
<=exp(-lambda s)exp(2lambda s rho).
```

The Fock series, all low-coordinate derivatives, and the aggregated ladder
dual sequence converge absolutely and locally uniformly.

The Fourier energy controls the coordinates more strongly than separate
pointwise estimates:

```text
2lambda[|x|^2+sum_d|c_d|^2]<=E(t).
```

On the frozen B56 energy ball,

```text
E(t)<=E(0)<868277^2,
2lambda*356^2<868277^2<2lambda*357^2,
|x|<357.
```

At `T4=1/2500000`, the crude absolute exponent satisfies

```text
2lambda T4*357
=132551601/156250
=848.3302464<849.
```

This proves entire convergence but is useless as a signed target estimate:
`exp(849)` is enormous. The exact skew contraction, not the absolute
majorant, is the structural gain.

## 7. Leray--Hopf defect chain rule

B146's fixed-output estimate gives

```text
|F_e|<=E/sqrt(lambda),

|N_d|<=sqrt(lambda+d^2)E/sqrt(lambda)
     <=(1+|d|/sqrt(lambda))E.
```

Hence

```text
|R_d|
<=(1+|d|/sqrt(lambda))E
 +lambda|x|[|c_(d+1)|+|c_(d-1)|].
```

Use triangular Fock truncations `p+q<=M`. Each truncation depends on finitely
many absolutely continuous Fourier coefficients and has the ordinary chain
rule. The bounds in Section 6 own the endpoints and the `x` derivatives.
They also own one additional factor `|p-q|<=p+q` in the residual estimate,
because factorial tails remain summable after multiplication by total degree.
The chain part is controlled by the joint `l2` energy bound. Dominated
convergence therefore passes the finite identities to the full displayed
defect identity.

This proves that the defect functional is well-defined and exact on the
energy ball. It does not give it a favorable sign or a small integral.

## 8. Exact boundary of the one-sided obstruction method

For comparison, the usual degree-`D` zero-terminal right-comb coefficient
satisfies

```text
A_D=lambda+D(D-1),
h_D'+A_D h_D=h_(D-1),
h_1=exp(-lambda s).
```

Its next residual on the phase-normalized two-mode witness is

```text
R_(D+1)=1690 lambda^D x^D z h_D(s)>0.
```

This proves algebraic nonclosure at every finite degree, but it is not a
uniform quantitative obstruction. From

```text
h_D(s)<=s^(D-1)/(D-1)!
```

and exact optimization under

```text
2lambda(x^2+z^2)<=S,
S=868277^2,
```

the largest endpoint cost this whole witness class can force is bounded by
`U_D`, where

```text
U_D^2=
 [S*845*lambda^(D-1)*T4^D/D!]^2
 [S/(2lambda)]^(D-1)
 D^D/(D+1)^(D+1).
```

Exact integer arithmetic gives

```text
U_1142^2>X_*^2,
U_1143^2<X_*^2,
X_*=150406478727049/250000000.
```

The first inequality is inconclusive because `U_D` is an upper bound. The
second proves that this witness cannot force the B146 budget at degree 1143.
Moreover

```text
U_(D+1)^2/U_D^2
<3[S/(2lambda)][lambda T4/(D+1)]^2<1
```

for `D>=1143`, so it cannot do so at any later degree. This corrects the
tempting but false extrapolation from the huge degree-two and degree-three
costs. It does not prove that any high-degree full ansatz succeeds.

## 9. Truth boundary

B150 proves the exact bidirectional projected ladder, its homogeneous
contractive generating evolution, an entire bivariate Fock resummation of all
normal-form degrees, the full energy-space defect identity, and the precise
degree-1143 boundary of the earlier one-sided witness method.

It does not bound `D_xV[F_e]+D_cV[R]` below the B146 budget, control the full
off-ladder convolution, prove a reachable-set estimate, enter B106 or B95,
prove strong or mild existence through `T4`, establish uniqueness or
continuation, prove global regularity, cover arbitrary data, or solve the
Clay problem.
