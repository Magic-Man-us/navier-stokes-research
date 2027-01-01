# B151 actual-history dual reduction and off-ladder Fock obstruction

Date: 2026-08-30
Status: exact residual-only reduction and invariant-lattice no-go theorem for a
universal scalar total-energy correction; frozen-datum reachability remains open

## Theorem

Retain the B150 notation

```text
k0=a=(-338,1690,0),
b=(1690,338,0),
e=(0,0,1),
lambda=2970344,
r_d=k0-d e,
x=(a dot u_e)/lambda,
c_d=(b dot u_r_d)/lambda.
```

The complete selected chain obeys

```text
c'=A_x(t)c+R,

(A_x(t)c)_d=-(lambda+d^2)c_d
 -i lambda[x(t)c_(d+1)+conj(x(t))c_(d-1)].
```

Let `U_x(t,s)` be its evolution family on `l2(Z)`, with the actual low-mode
history of the solution. For the real pairing

```text
[g,c]_R=Re sum_d conj(g_d)c_d
```

and terminal covector `g_*=-1690 i e_0`, define

```text
psi(t)=U_x(T4,t)^*g_*.
```

B150's skew identity gives

```text
||psi(t)||_2<=1690 exp[-lambda(T4-t)].
```

The frozen B56 launch has

```text
x(0)=-1/8788,
c_d(0)=0 for every d.
```

Consequently the terminal target has the exact transposition identity

```text
-Im u_k0,x(T4)
=integral_0^T4 [psi(t),R(t)]_R dt.                 (1)
```

The unknown low forcing `F_e` is not estimated separately in (1): it is
already inside the actual history that defines `U_x`. This improves the B150
state-only Fock chain rule, but it does not yet bound the right side.

The simplest universal repair is impossible even after restricting comparison
states to the frozen datum's invariant additive lattice

```text
Gamma=span_Z{(-46,9,0),(9,46,0),(0,0,1)}.
```

Consider the physical Hermitian quartet

```text
p=2e=(0,0,2),              u_p=a,
q=k0-2e=(-338,1690,-2),    u_q=b,
u_-p=a,                    u_-q=b.
```

Every coefficient not displayed is zero. It lies in `Gamma`, is mean zero,
real, and divergence free. On this field the complete B150 defect is exactly

```text
D_xV[F_e]+D_cV[R]
=5019881360 exp(-lambda s).                        (2)
```

For every nonnegative absolutely continuous reverse-time scalar multiplier
`beta`, the universal full-state comparison sufficient to make `V+beta E`
outward must therefore satisfy

```text
beta'+(lambda+8)beta>=(845/2)exp(-lambda s).        (3)
```

Together with the defect-free `+/-e` retention state, (3) forces

```text
beta(T4)>485380470278295423
         /20474522636272073600000,

beta(T4)||U0||_2^2
>22870618479394026003348666903
 /1279657664767004600000
=17872450.663246896... .                            (4)
```

B146 improvement requires a cost below

```text
X*=150406478727049/250000000
  =601625.914908196.
```

The exact positive gap is

```text
27625929082574114114150909991623
/1599572080958755750000000.
```

Thus the complete B150 Fock storage plus a nonnegative scalar multiplier of
total energy cannot improve B146 through a universal comparison, even if the
comparison is restricted to `Gamma`. This does not obstruct a comparison on
a certified reachable subset of `Gamma`.

## 1. Actual-history propagator

For prescribed locally integrable `x`, the multiplication potential in the
B150 circle representation is

```text
-i lambda[x exp(-i theta)+conj(x)exp(i theta)].
```

The bracket is real. Finite chain compressions are therefore skew-Hermitian
apart from `partial_theta^2-lambda`, and their energy identity is

```text
0.5 d||C||_2^2+||C_theta||_2^2+lambda||C||_2^2=0.
```

Galerkin passage gives the evolution family and its contraction. Duality gives
the same contraction for `U_x(T4,t)^*`.

The target normalization has no hidden Hermitian factor:

```text
[g_*,c(T4)]_R=-1690 Im c_0(T4)=-Im u_k0,x(T4).
```

The exact B56 coefficient at `e` is `(1,0,0)`, hence

```text
x(0)=(-338)/2970344=-1/8788.
```

No launch mode has horizontal component `(-338,1690)`, so the entire chain
vanishes initially. To justify the infinite residual pairing, let

```text
I(s)=lambda integral_(T4-s)^T4 |x(t)|dt.
```

Strip the common `exp(-lambda s)` factor from the backward adjoint and expand
the two shifts by Duhamel--Dyson iteration. A term with `n` shifts has at most
`2^n` paths, total time-simplex weight `I(s)^n/n!`, and final index of
absolute value at most `n`. Every intervening `exp(-d^2 tau)` is at most one.
Therefore

```text
sum_d (1+|d|)|psi_d(T4-s)|
<=1690 exp(-lambda s)
  sum_(n>=0)(1+n)[2I(s)]^n/n!
=1690 exp(-lambda s) exp(2I(s))[1+2I(s)].             (5)
```

B150's exact energy-domain gate gives `|x|<357`, hence

```text
2I(s)<2lambda T4*357
=132551601/156250
<849.                                                   (6)
```

The exhaustive B150 residual estimate is

```text
|R_d|<=(1+|d|/sqrt(lambda))E
       +lambda|x|(|c_(d+1)|+|c_(d-1)|).
```

Combining it with (5), `sqrt(lambda)>1`, and Cauchy--Schwarz gives

```text
|[psi,R]_R|
<=E sum_d(1+|d|)|psi_d|
  +2lambda|x| ||psi||_2 ||c||_2.                       (7)
```

The energy inequality, joint low/chain energy bound, adjoint contraction, and
(5)--(6) make (7) integrable on the complete time interval. The same bound
dominates the boundary rows of finite chain cylinders; the `l2` tails of `c`
and weighted-`l1` tails of `psi` make those rows vanish. Finite variation of
constants therefore passes to (1).

This proves the transposition identity without asserting the stronger and
unneeded statement `R in L1_t l2_d`; that norm bound remains open. The
`exp(849)` domination is a legality bound only and is far too large for the
endpoint budget.

## 2. Exact reachable-set acceptance gate

If a certified reachable enclosure `A(t)` supplied a support rate `m(t)` with

```text
[psi(t),R(v)]_R<=m(t)E(v) for every v in A(t),
```

then energy monotonicity and (1) would give

```text
-Im u_k0,x(T4)<=E(0) integral_0^T4 m(t)_+ dt.
```

Using `E(0)<868277^2`, the exact acceptance gate is

```text
integral_0^T4 m(t)_+ dt
<150406478727049/188476237182250000000
=7.9801295365...e-7.                                 (8)
```

Equivalently, the average support rate must be below

```text
150406478727049/75390494872900
=1.9950323841... .                                   (9)
```

A dissipative reachable comparison can instead evolve `beta` against its
reachable Rayleigh envelope. Its executable gate is

```text
beta(T4)*868277^2<X_*.
```

Equations (8)--(9) are exact targets, not achieved estimates.

## 3. The in-lattice quartet

The horizontal lattice coordinates are

```text
p       ->(0,0,2),
q       ->(14,34,-2),
k0      ->(14,34,0),
k0-4e   ->(14,34,-4).
```

Here the first two entries are the coefficients of `(-46,9)` and `(9,46)`;
the third is the vertical coordinate. Direct dot products give

```text
p dot a=0,
q dot b=0.
```

The exact cross-curl projector, summing both ordered pairs, gives

```text
Q_k0^(p,q)(a,b)
=-i lambda b
=(-5019881360 i,-1003976272 i,0).                  (10)
```

The complete sixteen-pair census has exactly four nonzero outputs:

```text
Q_(k0-4e)=Q_k0=-i lambda b,
Q_-k0=Q_(-k0+4e)=+i lambda b.
```

Thus no generated output reaches `e`. The witness coordinates are

```text
x=0,
c_2=1,
c_d=0 for d!=2,
F_e=0,
R_0=R_4=-i lambda.
```

## 4. Why every positive Fock degree vanishes

B150's storage monomials have the form

```text
x^j conj(x)^l c_(j-l).
```

Every positive-degree `D_cV` term retains at least one factor of `x` or
`conj(x)`, so it vanishes. At `x=0`, only total degree one could survive in
`D_xV`; those two derivatives multiply `c_1` and `c_-1`, both zero. The
nonzero `c_2` first appears with `x^2`, whose derivative at zero is zero.
Also `F_e=0` independently.

Only the degree-zero covector remains. From (10),

```text
R_0=(b dot Q_k0)/lambda=-i lambda,

1690 exp(-lambda s) Re(i R_0)
=1690 lambda exp(-lambda s),
```

which proves (2) for every reverse time. No Fock-degree or chain-width
truncation is involved.

## 5. Scalar comparison obstruction

The physical Hermitian energy and dissipation are

```text
E_w=2(|a|^2+|b|^2)=4lambda=11881376,

D_w=2[|2e|^2|a|^2+|k0-2e|^2|b|^2]
   =2lambda(lambda+8)
   =17645934482176.
```

Consequently

```text
(1690lambda)/E_w=845/2,
2D_w/E_w=lambda+8=2970352,
```

and the universal Rayleigh condition implies (3).

Set

```text
A=lambda+8,
delta=1/(2A)=1/5940704<T4,
q0=1-lambda delta=371295/742588.
```

On `0<=s<=delta`,

```text
exp(-lambda s)>q0.
```

Multiplication of (3) by `exp(As)`, retention of any nonnegative initial
multiplier, and `1-exp(-1/2)>1/3` give

```text
beta(delta)>(845/2)(q0/A)(1/3).
```

A field supported only at `+/-e` has zero complete Fock defect and `D/E=1`.
It forces `beta'+2beta>=0` on the remaining interval. Since

```text
exp[-2(T4-delta)]>1-2(T4-delta)
=116029321239/116029375000,
```

the endpoint lower bound in (4) follows. Multiplication by the strict B146
launch lower bound `||U0||_2^2>868276^2` gives the exact cost and gap.

## 6. Boundary

B151 proves two things:

1. the actual-history dual converts the endpoint target into a residual-only
   transposition integral; and
2. a universal scalar total-energy envelope for that residual fails by a
   factor greater than `29.7`, even inside the invariant `Gamma` lattice.

The quartet is a legal comparison state but is not proved reachable from the
frozen B56 launch. B151 therefore does not obstruct reachable-set estimates,
mode- or matrix-weighted energies, extra signed moments, or a different
storage that owns the `2e+(k0-2e)` quartet.

It proves no B106 or B95 entry, strong existence or uniqueness through `T4`,
continuation, global regularity, arbitrary-data result, singularity, or Clay
Millennium solution.
