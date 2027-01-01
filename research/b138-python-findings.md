# B138 Python findings

Date: 2026-08-29
Status: pre-implementation inventory

## Owned boundary

B137 is sealed and supplies a strict Pydantic certificate for the exact
projected-center tree majorant. B138 must consume that certificate without
changing its frozen arithmetic. The new owned production path is
`src/ns_persistence/certification/projected_center_correction.py`; its focused
test is `tests/test_b138_projected_center_correction.py`.

The implementation has two independent mathematical jobs:

1. refine the positive B137 tree by final vertical grade and bound the
   exterior source `(I-E2)Q(c2,c2)`; and
2. bound the full nonautonomous linearized Volterra inverse around `c2`
   without replacing the weakly singular convolution series by a failed
   one-step contraction.

## Reusable substrate

`projected_center_tail.py` already owns the exact 44 labels, outward
micro-ceilings, first twenty Lagrange coefficients, uniform term 21, and
geometric remainder. B138 can import its public certificate and builder. It
must not import the B134 test module or duplicate the literal launch rows in
production.

The existing semantic types cover exact rationals, SHA-256 digests, exact
Gaussian Fourier fields, positive counts, and word shells. B138 needs one new
bounded semantic type for retained vertical grades `-2,...,2`.

## Exact arithmetic shape

The grade refinement uses the Laurent polynomial

```text
Phi(u,q)=sum_j a_j q^(m_j) exp(2 tau d_j u).
```

For `n<=20`, the grade-`m` coefficient is

```text
y_(n,m)=(1/n)[u^(n-1)q^m]Phi(u,q)^n.
```

A sparse dictionary keyed by `(u_degree,vertical_grade)` is sufficient. The
maximum retained `u_degree` is nineteen and the maximum temporary grade is
forty, so exact `Fraction` arithmetic is small. Omitting intermediate `E2`
kills only adds positive trees and is an outward bound.

The unresolved B137 remainder must be charged to every retained grade unless
a separate exact partition is proved. Charging it five times is conservative
and prevents optimistic assignment.

## Volterra boundary

For `C=sup_t||c2(t)||_W`, the heat kernel and `DN(c2)` give the scalar kernel

```text
k_c(r)=C sqrt(2/e) r^(-1/2).
```

The Neumann series must retain convolution order. Its `n`-interaction term is
controlled by gamma functions, not by `(2C sqrt(tau))^n`. Elementary rational
bounds for `pi`, `e`, and the resulting Mittag--Leffler expression can produce
a strict rational inverse cap.

## Baseline gates

Before B138 edits, the sealed B137 focused test passed four tests. The adjacent
B125/B133/B134/B137 selection passed 45 tests. Repository-wide Ruff and strict
mypy passed on 181 source files. The general scanner parsed 181 files with
zero parse errors, 414 incomplete-annotation review sites, and one broad
exception site. The Pydantic scanner parsed 181 files with zero parse errors,
155 `model_construct` review sites, and four required-nullable review sites.

The repository-wide 1,545-test run was deliberately interrupted after the
first 29 passes because the next pre-existing exact obstruction test did not
finish within several minutes. No failure was observed; this is not recorded
as a full-suite pass.
