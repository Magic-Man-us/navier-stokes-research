# B170 exact canonical-center bridge

## Scope

This note certifies one finite algebraic bridge between the frozen B166 rho32
center and the normalized strict-radial rho12 center used by B168. It proves
the exact center distance, the rho12 `e,D,S` denominator box, a coarse global
Hessian-transfer allowance, and rank of one raw fixed-coordinate Ward matrix.

It does **not** certify the B166 residual at the algebraic center, either B168
finite Hessian block, a stationary root, local or global maximality, a
Navier--Stokes trajectory statement, regularity, or the Clay problem.

The sources are the immutable parameter arrays in
`../research/runs/b166-radial-newton/`, the exact algebraic basis construction
in `../src/ns_persistence/certification/stationary_tail_multiplier.py`, and the
direct B170 evidence in `../research/runs/b170-canonical-center/`.

## Canonical centers

For the canonical representative set `Sigma_r`, parse each JSON number as its
exact binary64 dyadic and write the four real coordinates at `k` as `q_(k,j)`.
Use the exact transverse frame

```text
b1 = cross(e_a,k)/sqrt(|k|^2-k_a^2),
b2 = (e_a |k|^2-k k_a)/sqrt(|k|^2(|k|^2-k_a^2)),
```

where `a` is the first coordinate minimizing `|k_a|`. Put

```text
c_k = (q_(k,0)+i q_(k,1)) b1 + (q_(k,2)+i q_(k,3)) b2,
c_-k = conjugate(c_k),
Q_r = sum_(k in Sigma_r) sum_j q_(k,j)^2,
v_r(x) = (Q_r V)^(-1/2) sum_(k in Sigma_r union -Sigma_r) c_k exp(i k.x),
V = (2 pi)^3.
```

This is exact algebraic normalization. NumPy's rounded normalization is not a
definition in this theorem.

Exact reconstruction proves that rho32 is rho16 embedded byte-for-byte and
that every coordinate outside rho16 is zero. Thus the rho32 theorem center has
strict support `|k|<16` even though its container has radius 32.

## Quadratic ledger and distance

Define

```text
A = 2 sum_(|k|<12) |k|^4 |q_k|^2,
B = 2 sum_(12<=|k|<32) |k|^4 |q_k|^2,
Eraw = sum_(|k|<12) |k|^2 |q_k|^2.
```

Then

```text
e12 = Eraw/Q12,
D12 = A/Q12,
epsilon^2 = B/Q32 + A (Q32^(-1/2)-Q12^(-1/2))^2.
```

The subtraction is evaluated through the stable positive identity

```text
(Q32^(-1/2)-Q12^(-1/2))^2
= (Q32-Q12)^2/[Q12 Q32 (sqrt(Q12)+sqrt(Q32))^2].
```

Exact rational accumulation and 280-step square-root bisection prove

```text
epsilon < 381/200000000000 = 1.905e-9,
1.194789 <= e12 <= 1.194791,
3.332931 <= D12 <= 3.332934.
```

The exact quadratic-ledger digest is
`9cfcf4c40ecc80bec7dcc8933724a7caaadb3009ac68057875c9dda7986c28c7`.

## Direct stretching certificate

Let `a_k=c_k/sqrt(Q12 V)`. The repository convention is
`N(v)=P(v cross curl(v))`. Self-adjointness of `P_k` and exact transversality
of the outer coefficient give

```text
S12 = V Re sum_(p+l=k) |k|^2 conjugate(a_k)
      . [a_p cross (i l cross a_l)].
```

The sum is over all ordered triples in the signed support. Thus Hermitian
multiplicity is already present and no extra factor two is permitted.

The direct checked-integer program reads the B168 algebraic coefficient
enclosures, rounds them outward to scale `2^65`, enumerates all `7,122^2`
ordered candidate pairs, and accepts exactly `23,768,838`. Every addition,
subtraction, scaling, and product has explicit signed-128 overflow checks.
There is no FFT or floating arithmetic in the scan. It proves

```text
6371178207569506/2^65 <= S12/V <= 6371194473686200/2^65.
```

Combining this with the exact Machin enclosure of `pi` proves

```text
0.0428360719905995... <= S12 <= 0.0428361813544445...,
10709/250000 <= S12 <= 42837/1000000.
```

Release and `-O0`/UBSan builds emit identical JSON bytes.

## Stable transfer bound

Use `Ccub=143/500`, `r<=381/200000000000`, and the rational `e,D,S` boxes.
For `x0=sqrt(D)` and `e0=sqrt(2e)`, evaluate the denominator losses as

```text
e- = e-e0 r+r^2/2,
D- = D-2 x0 r+r^2,
S- = S-Ccub(3 D r+3 x0 r^2+r^3).
```

The expanded formula for `S-` is required: subtracting two independently
enclosed cubes loses the useful interval margin. Directed rational arithmetic
proves

```text
e- > 597/500,
D- > 833/250,
S- > 8567/200000,
K3(r) < 2439000,
K3(r) r < 93/20000.
```

The exact `K3` expression and every interval endpoint are serialized in the
certificate and reconstructed by its Pydantic validators.

## Raw Ward rank

For fixed X-coordinate indices `[0,90,1745,1744]` and columns ordered as
amplitude and the three translations,

```text
B Gamma_raw(v12) = sqrt(2/Q12) *
[[q0,    0,       0,    -q1],
 [q90,   0,    -q91,      0],
 [q1745, q1744,   0,       0],
 [q1744,-q1745,   0,       0]].
```

Its Gram matrix is rational. Exact LDL factorization of
`Gram-(1/4)I` has four positive pivots, approximately

```text
0.42487101852466431,
0.29915457067563951,
0.13908427767883757,
0.15475740417683175.
```

Hence `sigma_min(B Gamma_raw(v12))>1/2`. The exact Gram/LDL digest is
`f05bfd5ea3fb2647a8d6c480889ffca0540cfb9144b9eba7ac03ea2b01d64247`.

## Validation and hostile mutations

The certificate models are frozen, strict Pydantic-v2 boundaries with
`extra="forbid"` and instance revalidation. The focused test reconstructs the
certificate from the three independently hash-locked sources and the frozen
direct scan. It also compiles and replays the scan in release and
`-O0`/UBSan configurations.

The following mutations must be rejected:

- enlarged distance endpoint or a nonreduced exact fraction;
- an extra Hermitian factor, a reversed stretching sign, or a changed triad
  formula;
- changed enstrophy normalization, raw X-square value, or rational-ledger
  digest;
- unstable distance or stretching-loss formulas;
- a failed `K3` endpoint;
- a changed Ward formula, Gram entry, or LDL pivot;
- any promoted theorem truth flag;
- a nested `model_copy` revalidation bypass;
- coordinated rho32 or coefficient-table source drift;
- extra fields or floating integer counts.

The summary file independently locks every promoted artifact, while the test
also hard-codes the B168 coefficient, B166 center, and stationary-tail helper
source hashes.

## Required next gate

The floating B166 residual report cannot be promoted. It used NumPy bases,
floating projection, and FFT evaluation at a rounded operational center. A
separate direct outward enclosure of the complete restricted dual residual at
the exact algebraic rho32 center remains mandatory before any radii theorem.

Therefore the exact conclusion of B170 is only `EXACT_CENTER_BRIDGE_ONLY`.
