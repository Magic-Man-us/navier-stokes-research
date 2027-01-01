# B151 off-ladder Fock-defect preflight

Date: 2026-08-30
Status: resolved by an actual-history dual reduction and an exact
invariant-lattice scalar-energy obstruction

## Resolution

The actual-history chain propagator absorbs `F_e` and converts the target into
an exact residual-only transposition integral. The universal full-energy-ball
route nevertheless fails. The Hermitian quartet on `2e` and `k0-2e` lies in
the frozen datum's invariant Gamma lattice, makes every positive Fock degree
vanish, and leaves the exact defect

```text
5019881360*exp(-lambda*s).
```

The resulting scalar-energy cost is strictly greater than
`17872450.663246896`, versus the complete B146 budget
`601625.914908196`. The next packet must restrict the residual support problem
to a certified reachable enclosure of the frozen datum. Full details are in
`proofs/b151-off-ladder-fock-obstruction.md`.

## Starting point

B150 removes the complete repeated `+/-e` ladder exactly. For the target
horizontal fiber, its entire adjoint storage satisfies

```text
d/dt V(T-t,x(t),c(t))
=D_xV[F_e]+D_cV[R].
```

Every dangerous vertical shift owned by the selected low coordinate is inside
the skew contractive propagator. The residual is exhaustive:

```text
F_e=(a dot Q_e(u,u))/lambda,

R_d=(b dot Q_r_d(u,u))/lambda
    +i lambda[x c_(d+1)+conj(x)c_(d-1)].
```

It contains all other convolution pairs, complementary polarizations, and
off-ladder modes.

## The exact question

The target budget remaining after B146 is

```text
X*=150406478727049/250000000
  =601625.914908196.
```

B151 must decide whether the full defect contribution can be bounded with the
required sign and time integral below `X_*` for the frozen B56 datum. Entire
convergence is already proved and is not the active issue.

## Why absolute Fock bounds are forbidden

The energy ball gives `|x|<357`, and the crude absolute series exponent at
`T4` is below `849`. This proves legality but produces `exp(849)`, which is
quantitatively meaningless. Independent replay found the complete adjoint
norm near `0.298`, while the omitted-path one-sided norm was about `1e128`.
Therefore any useful B151 estimate must retain the skew propagator or an
equivalent signed cancellation.

## Dual-propagator formulation

Let `U_x(t,s)` be the nonautonomous contractive propagator for

```text
C_t=C_theta_theta-lambda C
    -i lambda[x e^(-i theta)+conj(x)e^(i theta)]C.
```

The terminal covector is propagated by `U_x(T4,t)^*`. A sound residual theorem
should take the form

```text
target correction
=integral_0^T4 <U_x(T4,t)^* terminal, R(t)> dt
 +the exact low-coordinate variation term from F_e.
```

The first gate is to derive this formula with the dependence of `U_x` on the
forced low history treated correctly. Replacing that history by the endpoint
state would silently drop `D_xV[F_e]`.

## Fast adverse-witness route

Before proving a large tail theorem, optimize the instantaneous defect over
sparse Hermitian fields inside the B56 energy ball.

1. At `s=0`, the Fock gradient is only the terminal `c_0` covector. Search
   convolution pairs producing `r_0=k0` outside the isolated `+/-e` chain.
2. Move to a small positive `s` and include total Fock degrees one and two.
   These are exactly the sealed B148/B149 coefficients.
3. Enforce the complete physical Hermitian normalization and transversality.
4. Include every other residual term surviving on the same field; do not
   isolate one adverse monomial.
5. If a witness forces a scalar-energy cost above `X_*`, seal a narrow Fock
   residual obstruction and abandon universal full-state comparison.

## Positive route if no witness fires

The exact coefficient bounds are

```text
|F_e|<=E/sqrt(lambda),

|R_d|<=(1+|d|/sqrt(lambda))E
       +lambda|x|[|c_(d+1)|+|c_(d-1)|].
```

The last term belongs to the ladder geometry and may admit further cancellation
against the propagator. The first term is too coarse if summed without support
information. A positive theorem should separate:

- horizontal branching that actually reaches the target fiber;
- complementary polarization stretching;
- low-mode forcing that changes the skew propagator; and
- remote vertical indices controlled by heat and factorial dual decay.

Launch support can matter here. The B56 target fiber is initially absent, so
the chain starts from zero; the first nonzero contribution is a forced Duhamel
term rather than arbitrary initial `l2` data.

## First promotion gates

1. Exact sparse terminal-gradient residual census.
2. Complete sign audit for the first two Fock corrections.
3. A converged finite-chain/finite-degree numerical scout with direct
   residual recomputation and exactification of any adverse support.
4. A dual Duhamel formula retaining the full low history.
5. A signed residual integral below `X_*`, or a rational witness proving this
   universal comparison cannot achieve it.
6. Only after that, translate the result into B106/B95 endpoint language.

## Nonclaim

B151 proves no favorable reachable-set residual estimate, target endpoint,
strong existence or uniqueness through `T4`, continuation, global or
arbitrary-data regularity, or Clay solution. Its obstruction applies only to
the declared universal scalar-total-energy comparison, including its
invariant-Gamma restriction.
