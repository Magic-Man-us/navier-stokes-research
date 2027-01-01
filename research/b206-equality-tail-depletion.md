# B206 research record: equality-tail depletion

## Result

B204 left one concrete infinite-support obstruction: high nearly opposite
modes can feed the fixed lowest output at every exponential rate. B206 turns
that obstruction into a necessary quantitative recurrence on the standard
cubic `2pi`-periodic torus, where the Fourier wavevector lattice is `Z^3`.

For every active shell `r>m`, the lowest-output equation is

```text
sum selected ordered B = -(2nu/A0)(r-m)a_r v_k0.
```

Exact symmetrization reduces the apparent high derivative to the fixed factor
`2sqrt(m)`. The selected pair count is bounded by `r3(m+4r)`, hence by
`O_epsilon(r^(1/2+epsilon))`. With the packet's Parseval convention this gives
the retained exact coefficient

```text
(2nu c_T |v_k0|)/(A0 sqrt(m)).
```

The pre-existing exponential moment can then be bootstrapped without reducing
its exponential weight. Each application gains `1/2-epsilon` inverse powers.
Taking `epsilon=1/4`, `4N` finite applications prove

```text
a_r = O_N(r^-N exp(-2eta r))
```

for every `N`.

## Why the iteration closes

The input shells are not allowed to wander into a fixed low core during the
iteration. Selected geometry gives both

```text
mu_p*mu_q >= r^2
min(mu_p,mu_q) >= r/2 for r>=2m.
```

Thus, once the current induction estimate holds beyond `R_beta`, choosing
`r>=2R_beta` guarantees that it applies to both inputs. Constants and
thresholds depend on the fixed trajectory and on the number of iterations.
There is no uniform-in-data estimate.

## Corrected scalar boundary

The abstract sequence

```text
a_r=exp(-2eta r-sqrt(r)), h_r=0
```

on admissible Stokes shells satisfies the terminal exponential moment,
arbitrary inverse-power improvement, and shellwise zero-helicity condition.
It shows that those terminal scalar conditions alone do not force finite
support.

It is not compatible with the selected-pair recurrence. Its selected product
ratio stays bounded by `exp(-eta m)`, while the recurrence requires growth at
least `r^(1/2-epsilon)`. Therefore it is not an NSE equality-interval or
full-rate counterexample. The full coupled recurrence may still force finite
support.

## High-output limitation

Repeating the argument at an active high output retains a `sqrt(rho)` factor,
while the three-square count costs `rho^(1/2+epsilon)`. These cancel the
order-`rho` coefficient. The input-shell difference is also order `rho`, so
one input can remain low while the other is high. The packet records this as a
limitation of the direct copied estimate, not as an exclusion of all
high-output arguments.

## Exact evidence

The executable packet reconstructs:

- an integer low-output pair and its centered-sphere geometry;
- divergence-free rational polarizations and both ordered projected terms;
- the exact symmetrized vector, norm, and factor-of-two bound;
- `r3(17)=48`, the parity-selected count `16`, and the complete two-square
  slice reconstruction;
- retained-`2nu` and deliberately weakened-`nu` rational recurrence constants;
- a twelve-step witness for the `epsilon=1/4` gain reaching `r^-3`;
- a high-output pair with shells `(1,17)` that directly witnesses band
  failure.

The vector witness stores real coefficients after suppressing the common
Fourier factor `i`; the proof states this conversion explicitly.
All vector, lattice-count, constant, iteration, and high-output witnesses are
independent exact checks. They are not asserted to form one common Fourier
datum or NSE state.

## Next falsifiable gate

Study the complete graph of selected-pair recurrences across all active shells,
including compatibility between the maximizing pairs for different `r` and
the absent-output vector equations. The scalar terminal example does not close
that gate.

## Boundary

No uniform constants, no infinite-support rigidity, no continuation, no
all-data global regularity, no Clay result, and no literature-novelty claim are
made.
