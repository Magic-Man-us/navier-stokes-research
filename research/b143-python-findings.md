# B143 resonant-launch and parabolic-divisor findings

Date: 2026-08-30
Status: pre-implementation inventory

## Owned boundary

B143 owns the exact Fourier interaction boundary behind the next B56-to-B95
attempt. It determines which quadratic launch rows are heat resonant, proves
the sharp phase-mismatch floor in the B122 shear sector, and records why a
static `1/|delta|` normal form cannot be the quantitative bridge. It does not
own a trajectory, a nonlinear remainder ball, the B106 endpoint, B95 entry, or
global continuation.

## Exact launch decomposition

For an unordered occupied pair `p<=q`, let `C_(p,q)` be its complete projected
contribution to `Q(u,u)`: one ordered interaction on the diagonal and the sum
of both ordered interactions off the diagonal. Put

```text
lambda_p=|p|^2,
lambda_q=|q|^2,
mu=|p+q|^2,
delta=mu-lambda_p-lambda_q=2 p dot q.
```

Exact reconstruction gives 480 nonzero rows for the 40-mode planar datum
`P0`. None is resonant, and the smallest nonzero `|delta|` is `48268090`.

The full 44-mode datum `U0=P0+S0` gives 640 nonzero rows. Exactly 160 are
resonant. Every resonant row is a planar-shear pair, its output is unique, and
their aggregate is exactly

```text
DN(P0)S0=2Q(P0,S0).
```

The remaining 480 rows are byte-for-byte the planar rows. Thus B122 absorbs
all launch resonances into its linearized shear evolution; no other launch
resonance is hidden in the datum.

## The large launch divisor does not propagate

Write the horizontal Gamma lattice in the orthogonal basis

```text
g1=(-46,9),       g2=(9,46),       |g1|^2=|g2|^2=2197.
```

For Gamma coordinates `P=(a,b,m)` and `Q=(c,d,n)`, the heat mismatch is

```text
delta(P,Q)=2(2197(ac+bd)+mn).
```

If both vertical grades lie in `{-2,-1,1,2}`, resonance is impossible: `mn`
is nonzero with magnitude at most four and cannot cancel a multiple of 2197.
Every nonzero mismatch is an even integer, so `|delta|>=2`; this bound is
sharp.

The sharp structural witness has Gamma coordinates `(0,1,1)` and `(1,0,1)`,
physical modes

```text
p=(9,46,1),       q=(-46,9,1),       k=(-37,55,2),
lambda_p=lambda_q=2198,       mu=4398,       delta=2.
```

Its projected unordered coefficient is nonzero. More decisively for the
actual B122 source, exact differentiation gives

```text
b_t(0)=Delta S0+DN(P0)S0,
d/dt Q(b,b)(0)=DN(S0)b_t(0).
```

The source jet has 640 nonzero underlying shear-generated rows and 360
aggregated output modes. Its canonical source rows are typed with the shear
mode first and the generated `DN(P0)S0` mode second; they are not the
lexicographically unordered launch convention. Both advective orders are
summed inside every typed row. Its absolute mismatch counts are

```text
|delta|=2: 160 rows,
|delta|=4: 320 rows,
|delta|=8: 160 rows.
```

Therefore the `48268090` launch floor collapses in the first source jet. Even
`2197` is not a valid generated phase-divisor floor.

## What survives: the full parabolic divided difference

For positive heat rates `mu,r`, define

```text
J_t(mu,r)=integral_0^t exp(-mu(t-s)) exp(-rs) ds.
```

This is the confluent divided difference

```text
J_t(mu,r)=(exp(-rt)-exp(-mu t))/(mu-r),      mu!=r,
J_t(mu,mu)=t exp(-mu t).
```

It stays regular as `mu-r` tends to zero and obeys both

```text
J_t(mu,r)<=1/max(mu,r),
J_t(mu,r)<=1/(e min(mu,r)).
```

The mismatch-two B122 rows retain very large common heat rates. Consequently
near phase resonance is not itself a loss of parabolic damping. A valid
bridge must evaluate the divided difference as a whole, keep the small-phase
rows in a signed core, and use ordinary heat decay for the remote tail.

## Surviving theorem architecture

The minimal live architecture is an arbitrary finite `C1` center with its
complete full-equation residual, coupled to:

1. an exact signed finite core containing every small or confluent phase row,
   the B121 witness, and its direct reach/return directions;
2. exact or outward-rounded Volterra divided differences in the core;
3. an analytic-Wiener tail using word-metric heat coercivity and every
   core-tail portal;
4. a block inverse and vector radii inequality owning `Q(tail,tail)` returns;
5. direct endpoint evaluation of the signed total
   `v(T4)-a_B106(T4)+h(T4)`, followed by the strict bounds `A<1/2`, `D<1`,
   and `R<213/50` relative to the B106 first-Picard center.

This combination is not rejected by B121, B131, or B132 because it changes
the center/inverse and preserves signed output aggregation. It is not yet a
proof because no finite core evolution, analytic tail gain, vector radius, or
endpoint box has been validated.

## Prohibited shortcuts

- Do not propagate the launch mismatch floor through generated trees.
- Do not multiply `1/|delta|` factors as though they were parabolic kernels.
- Do not infer smallness of `Q(b,b)` from `Q(b(0),b(0))=0`.
- Do not discard the cubic terms created by differentiating a B122 normal
  form.
- Do not replace an infinite analytic tail by a finite-core computation.
- Do not claim existence through `T4`, B95 entry, global regularity, or a Clay
  solution from this substrate.
