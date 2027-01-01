# B151 implementation findings

Date: 2026-08-30
Status: exact implementation complete and independently reviewed

## Structural finding

The state-only Fock chain rule is not the smallest representation of the
actual trajectory. Evolving the chain adjoint with the complete low-mode
history absorbs `F_e` into the propagator and gives a residual-only Duhamel
identity. This removes one apparent defect term without estimating it.

The `l2` contraction alone is not enough to legalize the infinite residual
pairing. A weighted Dyson expansion gives

```text
sum_d(1+|d|)|psi_d|
<=1690 e^(-lambda s)e^(2I)(1+2I),
2I<132551601/156250<849.
```

Together with the complete B150 coefficientwise residual bound, this owns
absolute time integrability and finite-cylinder boundary passage while
leaving the stronger assertion `R in L1_t l2_d` false.

The residual is still not controlled on a full energy ball. The smallest
in-lattice quartet missed by the `+/-e` ladder is

```text
2e+(k0-2e)=k0.
```

It has `x=0`, only `c_2=1`, and no forcing at `e`. The complete convolution
has four nonzero rows: `+/-k0` and `+/-(k0-4e)`. Both positive rows are
`-i lambda b`, so `R_0=R_4=-i lambda`.

Every positive Fock degree vanishes algebraically. Positive-degree chain
derivatives contain the zero low coordinate. The only low derivative that can
survive at zero is degree one, but it sees `c_+/-1=0`; `c_2` first enters at
degree two. The exact defect is therefore already complete at degree zero and
chain width zero.

The physical ratio is

```text
defect/E=845/2,
2D/E=lambda+8.
```

The resulting scalar-energy cost is

```text
17872450.663246896...,
```

which exceeds B146's complete improvement budget by

```text
17270824.7483387... .
```

The witness has Gamma coordinates `(0,0,2)` and `(14,34,-2)`. Restricting the
universal comparison to the invariant lattice therefore does not repair the
method.

## Correct next packet

The remaining route must use frozen-datum reachability. The exact dual must
be propagated using an enclosure of the actual low history, while a finite
Hermitian support operator bounds the residual on a reachable word/rate
truncation and a heat estimate owns its tail. The first gate is

```text
integral m_+ dt
<150406478727049/188476237182250000000,
```

or its dissipative counterpart `beta(T4)*868277^2<X_*`.

No claim that the adverse quartet is reachable has been made.
