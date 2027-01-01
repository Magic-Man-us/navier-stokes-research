# B115 permanent homogeneous-ladder hostile review

Date: 2026-08-29

## Verdict

**GO.  No actionable findings.**

The permanent B115 proof and executable reproduce the exact homogeneous
even-cutoff ladder derived independently from B114.  The source locks,
transitive B114 reconstruction, ordered constant digest, symbolic
monotonicity identity, threshold predecessor gates, band endpoints/counts,
recurrence indexing, strict decimal product comparison, Pydantic mutation
rejection, and truth boundary all pass on stable bytes.

This verdict applies only to the conditional homogeneous coefficient carrying
`E_448292` to `E_500000`.  It does not promote the result to an inhomogeneous
tail bound or a Navier--Stokes trajectory theorem.

## Stable reviewed bytes

The hashes matched before and after every verification command:

```text
c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2
proofs/b115-homogeneous-even-cutoff-ladder.md

5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924
tests/test_b115_homogeneous_even_cutoff_ladder.py
```

The six permanent source locks also matched exactly:

```text
c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2
proofs/b115-homogeneous-even-cutoff-ladder.md

d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf
proofs/b114-anisotropic-vertical-portal.md

2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6
tests/test_b114_anisotropic_vertical_portal.py

8fa933079ac10cd7f340c39366c9a33012d07eed5f86ef9d19dc10defc6f74c4
research/b114-anisotropic-vertical-portal-review.md

beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf
research/b111-vertical-boundary-flux-route.md

9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab
research/b111-vertical-boundary-flux-review.md
```

The certificate reconstructed source-lock digest
`066a7e4cb85d867fc1726f7eeccf65269374c69d3b6dc7264252a65a6726cc07`,
B114 mathematical digest
`1fb6431a3fde38253c33423936940198e6b8f84180c805f76d15e7a8cf27cd0d`,
ordered constant digest
`7b9c19e9ef44ee79af11b57b3b4c73a2fec37ee11e871fa08af39a4c442896e2`,
and B115 mathematical digest
`6f75e715a7b1517e8b6bc9e4290a827a21aece12cc131226df46f7a579f42360`.

## Exact mathematical audit

### Constant and source ownership

The B115 builder calls B114's ordinary `build_certificate()`, so B114 first
verifies all thirteen of its own source locks and reconstructs its exact caps.
B115 then requires the frozen B114 mathematical digest and recomputes the
ordered exact `(A_h,A_3,G_x,S_bar,B)` digest, where

```text
B=77910 A_h+G_x.
```

No decimal or copied threshold value enters this reconstruction.

### Symbolic monotonicity

Writing `A=A_3`, B115 stores the exact coefficients of

```text
A M^2+(A+2B)M+(3B-A+A S_bar).
```

All three coefficients are strictly positive.  The executable checks at four
distinct exact integer arguments that this polynomial equals

```text
c(M)delta(M+1)-c(M+1)delta(M).
```

Both expressions are visibly quadratic in `M`; three distinct identities
would suffice, and the fourth is a redundant hostile gate.  Therefore the
identity is established exactly for every integer.  Positive damping at
`M=448292` and

```text
delta(M+1)-delta(M)=2M+3>0
```

own every denominator.  Dividing by positive consecutive denominators proves
strict decrease of `theta(M)=c(M)/delta(M)` over the entire ladder.

### Thresholds, counts, and indexing

For each `q` in `(1,2,10,100,700)`, the executable searches by exact rational
comparison for the first even cutoff with

```text
q c(M)<delta(M)
```

and separately requires its even predecessor not to pass.  The certificate
then freezes the exact disjoint bands:

| upper bound | first cutoff | last cutoff | count |
|---:|---:|---:|---:|
| `<1` | 448294 | 448370 | 39 |
| `<1/2` | 448372 | 448996 | 313 |
| `<1/10` | 448998 | 455966 | 3,485 |
| `<1/100` | 455968 | 499978 | 22,006 |
| `<1/700` | 499980 | 500000 | 11 |

Each count is reconstructed from its inclusive even endpoints.  The total is
25,854, and the exact recurrence gate is

```text
448292+2*25854=500000.
```

Thus the factors are precisely `theta(448294),...,theta(500000)` and multiply
`E_448292`.  Neither endpoint is shifted.

### Strict product comparison

The permanent executable reconstructs

```text
D=2^313 10^3485 100^22006 700^11
```

and checks the exact integer inequality

```text
D>10^47622.
```

Because every factor is strictly below its band's upper bound, this proves

```text
product(theta(M): M=448294,448296,...,500000)<10^-47622.
```

As an independent cross-check outside the packet, the complete 25,854-factor
rational product was materialized again.  Its length-prefixed exact
numerator/denominator pair reproduced digest
`6fac7911638de9537b4a03118eb70545224ec6cce53d16a2610de5f03f647546`
and the stronger exact bracket

```text
10^-62135 <= P < 10^-62134.
```

This stronger bracket remains audit evidence, not the promoted theorem.

## Pydantic and mutation audit

The strict frozen model rejects extra fields and owns the literal schema,
source-lock count, cutoff endpoints, parity step, factor count, product
exponent, and pass flag.  Its validator reconstructs the source digest,
B114 digest, constant digest, positive base damping, positive monotonicity
coefficients, exact bands, count total, endpoint equation, strict product
comparison, decimal target, source-index formula, nonclaims, and final
mathematical digest.

The 18 mutation cases cover every proof-bearing field class: source count,
constant digest, base/first/last cutoffs, step, count, damping sign,
monotonicity sign, bands, count total, product denominator/target/exponent/pass,
inhomogeneous source formula, nonclaims, and mathematical digest.  All reject
through `ValidationError`.

The proof is the first source lock with its exact digest.  Any proof drift,
B114 cap drift, B111 route drift, or B114/B111 review drift fails before
certificate construction.

## Verification

All commands were read-only with respect to the permanent packet and exited
zero:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q \
  tests/test_b115_homogeneous_even_cutoff_ladder.py \
  tests/test_b114_anisotropic_vertical_portal.py
# 33 passed in 4.11s

.venv/bin/ruff check tests/test_b115_homogeneous_even_cutoff_ladder.py
# All checks passed

.venv/bin/ruff format --check \
  tests/test_b115_homogeneous_even_cutoff_ladder.py
# 1 file already formatted

env MYPYPATH=src .venv/bin/mypy --strict src tests
# Success: no issues found in 165 source files

/usr/bin/time -v .venv/bin/python \
  /tmp/b115_homogeneous_ladder_check.py
# exit 0; 19.06 s wall; 124220 KiB max RSS; zero swap

git diff --check

sha256sum proofs/b115-homogeneous-even-cutoff-ladder.md \
  tests/test_b115_homogeneous_even_cutoff_ladder.py
```

The final hashes matched the initial snapshot exactly.  Existing unrelated
untracked inventory, lock, and `__pycache__` paths were not staged, removed, or
modified by this review.

## Truth boundary

The proof source lock freezes the complete nonclaim list.  The Pydantic
certificate separately freezes the inhomogeneous source-index formula and
rejects weakened nonclaim tuples.  B115 owns only the homogeneous coefficient
in

```text
E_(M_N)<=P E_(M_0)
 +sum_(ell=1)^N eta_(M_ell)[H_(M_ell)+F_(M_ell)]
    product_(j=ell+1)^N theta(M_j).
```

It does not bound the base shell, high-horizontal forward/return portal, B109
memory operator, center defect or residual, time/quantization errors,
nonlinear correction, nonzero initial tail, B106 endpoint box, B95 entry,
continuation, an actual trajectory, blowup, arbitrary-data or global
regularity, or a Clay result.
