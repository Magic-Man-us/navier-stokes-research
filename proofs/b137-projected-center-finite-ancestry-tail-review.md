# B137 independent finite-ancestry tail review

Date: 2026-08-29
Disposition: GO at the exact projected-center tail boundary

## Review basis

Three independent read-only passes reviewed the B137 theorem and executable:

1. a functional-analysis pass checked the Wiener algebra, derivative-loss
   map, finite-tree induction, convergence, mild-solution construction, and
   identification with B125;
2. an exact replay parsed the frozen B134 launch rows without importing B137
   and recomputed every scalar coefficient and digest; and
3. a hostile pass checked constants, factors, shell directions, zero modes,
   and every portal nonclaim.

No reviewer edited repository files.

## Repaired findings

Review caused two changes before GO:

- an unrelated `ordinary_contraction_lower_squared=128/3` field was removed
  from the certificate because it was hard-coded rather than reconstructed;
- the analytic-strip comparison was changed from a strict inequality to
  `|kappa_h(h)|<=35426 ell(h)`, which also covers the zero horizontal mode.

A wording ambiguity in the uniform Cayley bound was also repaired: the proof
now states that it uses `sum_j a_j<=Abar` and `d_j<=Fbar`, not that it replaces
each label amplitude by `Abar`.

## Mathematical disposition

The reviewers found the following chain closed:

- the weight `eta^ell(h)(1+|m|)nu^|m|` is submultiplicative;
- the symmetric divergence kernel gives
  `||Q(a,b)||_(W_-1)<=||a||_W||b||_W` with constant one;
- finite homogeneous trees are coefficientwise dominated by
  `partial_t Y=D(Y^2)`;
- characteristics and Lagrange inversion give the implemented positive
  coefficients;
- the exact first twenty terms plus the Cayley geometric remainder converge;
- the M-test and absolute convergence of the quadratic double series justify
  the Duhamel passage;
- the resulting analytic, fixed-vertical-band mild solution lies in B125's
  uniqueness class and therefore is the exact projected center `c2`; and
- shell ancestry yields the strict exact-center remote bound `<4453`.

The ordinary heat-Volterra consequence `<0.008906` is valid. It is not a raw
B135 signed-core block gain and cannot replace the missing nonautonomous
portal analysis.

## Independent exact replay

The replay recovered

```text
A=1096992607706061/512000000,
max |k_j|^2=1254970340,
Fbar=35426,
x=9487809033/62500000000,
q=825439385871/2000000000000.
```

It matched all `y_1,...,y_20`, the coefficient digest, all seven exact tail
fractions, all strict ceilings, and the revised mathematical payload digest

```text
a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c.
```

Named hostile changes were distinguished: deleting the factor two, rounding
micro-ceilings downward, or starting the shell-three tail at four leaves each
changes an independent oracle or violates an exact outward check.

## Reviewed bytes

```text
f111030046c4ddb35d18198c6036a789a4600029460ec2026386db6abaffed7a  proof
7f3c4078b09a65badacc18f89bb65ba6614bd284cb2393e42c7cb600e2340b50  implementation
8de00f370b6f8e35f5dbf6e78399e8dc0d10a38a26b8cc451f6307c9eb0d1404  test
```

Focused verification passed four tests in the locked environment. Ruff and
strict mypy passed on the owned paths, and the diff check was clean.

GO certifies a genuine infinite-horizontal-tail theorem for the exact B125
projected center on `0<=t<=10^-12`. It does not certify the full correction,
a Newton right inverse, a full 3D trajectory, arbitrary-data regularity, or a
Clay Millennium solution.
