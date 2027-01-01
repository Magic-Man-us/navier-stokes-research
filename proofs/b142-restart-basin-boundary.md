# B142: adaptive restart obstruction and exact B95 no-entry boundary

Date: 2026-08-29
Status: two exact route-boundary theorems for the B56 trajectory

## 1. Results

This document proves two statements that delimit the current continuation
program.

First, every weighted-Wiener restart policy that retains only the scalar
heat-Duhamel self-map cap has a finite total guaranteed lifetime. The ball
radius, contraction gain, and step size may all vary adaptively.

Second, the exact B56 solution at both currently certified endpoints lies
outside the B95 invariant-lattice global basin. A single occupied
nonhorizontal Fourier mode has magnitude greater than `337000` at B140 and
greater than `335000` after B141, whereas every B95 basin point necessarily
has total nonhorizontal Wiener mass less than `23`.

The two results close tempting but invalid proof routes. They do not say that
the B56 solution can never enter B95 later, and they do not exclude a restart
that uses mode-resolved PDE information rather than a propagated scalar cap.

## 2. Universal obstruction for scalar self-map restarts

Consider any sequence of restarts that uses only the B137--B141 scalar
weighted-Wiener estimates. At step `n`, let `M_n` be the strict datum cap and
let the fixed-point ball have arbitrary radius

```text
a_n M_n,                  a_n>1.                        (2.1)
```

Write

```text
A_n=sqrt(2 delta_n/e),
s_n=A_n a_n^2 M_n>0.                                   (2.2)
```

The scalar self-map and difference estimates are

```text
||Phi(u)||_W <(1+s_n)M_n,

||Phi(u)-Phi(z)||_W
 <=(2s_n/a_n)||u-z||_W.                                (2.3)
```

Ball invariance and strict contraction therefore require

```text
a_n>=1+s_n,                 a_n>2s_n.                  (2.4)
```

The step and any cap propagated solely from (2.3) obey

```text
delta_n=(e/2)(s_n^2/a_n^4)M_n^-2,

M_(n+1)>=(1+s_n)M_n.                                   (2.5)
```

Put `x_n=M_n^-2`. Then

```text
x_n-x_(n+1)
 >=x_n s_n(2+s_n)/(1+s_n)^2,                           (2.6)

delta_n/(x_n-x_(n+1))
 <=(e/2) s_n(1+s_n)^2/[a_n^4(2+s_n)].                 (2.7)
```

There are two exhaustive regimes. If `0<s_n<=1`, the first inequality in
(2.4) and `(1+s_n)^2>=4s_n` give

```text
delta_n/(x_n-x_(n+1))
 <=(e/2) s_n/[(1+s_n)^2(2+s_n)]
 <=e/[8(2+s_n)]<e/16.                                 (2.8)
```

If `s_n>=1`, the second inequality in (2.4), together with
`1+s_n<=2s_n` and `2+s_n>=3`, gives

```text
delta_n/(x_n-x_(n+1))
 <(e/32)(1+s_n)^2/[s_n^3(2+s_n)]
 <=e/(24s_n)<=e/24<e/16.                              (2.9)
```

Thus every finite partial sum telescopes. The elementary rational bound
`e<87/32` yields the universal estimate

```text
sum_(n>=0) delta_n
 <e/(16M_0^2)
 <87/(512M_0^2)<infinity.                              (2.10)
```

The first positive step already has a strict gap in (2.8) or (2.9), so that
gap survives passage from finite partial sums to the infinite sum; no uniform
pointwise gap is required.

This includes every adaptive ball factor, gain, and positive step compatible
with the scalar estimates. Larger propagated caps only decrease
`x_(n+1)` and preserve (2.6).

For the B140 endpoint cap `M_0=2231502`, the exact universal upper and horizon
are

```text
87/(512M_0^2)
 =29/849851934038016,

11/10^13+29/849851934038016
 =4706235973837/4149667646670000000000000
 =1.134123591226307...*10^-12.                         (2.11)
```

The fixed B141 ball `a_n=2` admits a sharper sub-bound. In this case
`s_n=L_n`, `0<L_n<1`, and

```text
delta_n/(x_n-x_(n+1))
 <=(e/32) phi(L_n),

phi(L)=L(1+L)^2/(2+L).                                 (2.12)
```

Direct differentiation gives

```text
phi'(L)
 =(2+8L+8L^2+2L^3)/(2+L)^2>0,                         (2.13)
```

so `phi(L)<phi(1)=4/3`. Therefore

```text
sum_(n>=0) delta_n
 <87/(768M_0^2)
 =29/1274777901057024,                                 (2.14)

T+sum_(n>=0) delta_n
 <13977106359011/12449002940010000000000000.           (2.15)
```

The theorem concerns a proof architecture, not the maximal PDE solution. A
restart may escape it by replacing the scalar propagated cap in (2.5) with a
sharper endpoint estimate derived from dissipation, cancellation, or resolved
Fourier dynamics, or by proving a stronger function-space estimate.

## 3. A necessary condition for B95 entry

At a B95 handoff, decompose the lattice-supported field into its horizontal
mean `S` and nonhorizontal complement `q`. B95 defines

```text
A=sum_m |S_(0,0,m)|,
D=sum_m |m| |S_(0,0,m)|,
R=sum_(k_h !=0) |q_k|.                                 (3.1)
```

Its gate asks for some `0<c<1` such that

```text
c+(A+R+R^2/(23c))/23
  +2(D+4R^2/c)/2197 <1.                                (3.2)
```

All terms are nonnegative. In particular, (3.2) contains `R/23`, so every
B95 basin point necessarily satisfies

```text
R<23.                                                   (3.3)
```

It is therefore enough to lower-bound one nonhorizontal Fourier coefficient
by more than `23`.

## 4. Selected launch mode at the B140 endpoint

Choose the occupied launch mode

```text
k=(6591,2197,0),
|k|^2=48268090.                                        (4.1)
```

The sealed B137 launch label gives the exact coefficient square

```text
|a_k|^2
 =2844142236729382973782454276669287715256250
  /15835395825780528276922761279529
 >423800^2.                                             (4.2)
```

The B140 time is `T=11/10^13`, and hence

```text
|k|^2 T=53094899/10^12.                                (4.3)
```

Since `exp(-x)>1-x` for positive `x`, the selected heat coefficient obeys

```text
|exp(-T|k|^2)a_k|
 >423800(1-53094899/10^12).                            (4.4)
```

The first positive B140 tree coefficient is

```text
1096992607706061/512000000>2142563.                   (4.5)
```

The complete projected-center positive majorant is strictly below `2231209`.
Consequently all higher trees together have weighted Wiener norm less than

```text
2231209-2142563=88646.                                 (4.6)
```

The full correction has weighted Wiener norm less than `3/2`. At this mode
the B137 horizontal word weight is `eta=33/32`, so coefficient extraction
from both complete norm bounds costs a factor `1/eta`. The reverse triangle
inequality, (4.4), and (4.6) give

```text
|u_k(T)|
 >423800(1-53094899/10^12)-(88646+3/2)/(33/32)

 =55739687232997627/165000000000
 >337000.                                               (4.7)
```

Because `k_h` is nonzero, `R(T)>=|u_k(T)|`. Equations (3.3) and (4.7) prove
that the B140 endpoint is not in the B95 basin.

## 5. Transport through the B141 restart

The B141 duration and complete path upper are

```text
delta=1/79673618816064,

sup_(0<=s<=delta)||u(T+s)||_W
 <16736265/4.                                           (5.1)
```

For the selected mode,

```text
|k|^2 delta=142805/235720765728<1,

|k|<6948.                                               (5.2)
```

Coefficient extraction from the bilinear estimate
`||Q(u,u)||_(W_-1)<=||u||_W^2` and direct integration of the heat multiplier
give the complete nonlinear Duhamel upper

```text
delta (6948/eta) (16736265/4)^2
 =130275/88.                                            (5.3)
```

Applying `exp(-x)>1-x` once more and using the B140 lower (4.7),

```text
|u_k(T+delta)|
 >[55739687232997627/165000000000]
    [1-142805/235720765728]
   -130275/88

 =13081415315929362377020803721
  /38893926345120000000000
 >335000.                                               (5.4)
```

Therefore `R(T+delta)>335000>23`, and the B141 endpoint is also outside the
B95 basin.

## 6. Exact executable certificate

The production certificate is
`src/ns_persistence/certification/restart_basin_boundary.py`; its focused
test is `tests/test_b142_restart_basin_boundary.py`. It nests strict B141,
reconstructs the selected B137 launch label, derives every displayed B140 and
B141 fraction, and validates both telescoping ledgers.

The independently specified 18-line selected-mode oracle has digest

```text
eff6027e158a0b72dcab71a611c6ed43e4db8515dcd04552c4afef0b039f4b3f,
```

and the complete frozen mathematical ledger has digest

```text
4866daf664d79976132b3fa0faae0318fab836711a5ed9cdfdd26d295ad90a01.
```

Strict Pydantic validation rejects altered modes, frequencies, heat factors,
tree budgets, correction radii, restart durations, nonlinear increments,
B95 thresholds, fixed-ball adaptive ratios, variable-ball coefficients, or
total-time bounds. Tests also lock the B141 proof, review, implementation, and
test and the B95 proof and test.

## 7. Truth boundary and next theorem target

B142 does not prove blowup or regularity beyond B141. It proves neither that
the trajectory remains outside B95 nor that it later enters B95. It does not
control a mode-resolved restart, derive a uniform future norm, exclude a
finite-time singularity, handle arbitrary smooth data, or solve the Clay
Millennium problem.

It does identify the next positive target without ambiguity. At the later B106
time

```text
T_4=1/2500000,                                          (7.1)
```

the exact first-Picard center would satisfy the B95 gate if the full
remainder could be proved to obey the separate bounds

```text
A(remainder)<1/2,
D(remainder)<1,
R(remainder)<213/50.                                   (7.2)
```

A viable proof must establish existence through (7.1) while exploiting the
occupied launch gap `48268090`, the invariant generated-mode gap `2197`, and
signed horizontal ancestry. B142 rules out every restart that uses only the
current unsigned scalar weighted-Wiener self-map cap, even with adaptive ball
radii; such an argument cannot supply (7.2).
