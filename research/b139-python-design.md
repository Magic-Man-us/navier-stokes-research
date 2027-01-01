# B139 extended correction horizon certificate design

Date: 2026-08-29
Status: implementation contract before frozen output

## 1. Inputs and source locks

The builder accepts the exact Gaussian-rational launch field and constructs
the sealed B138 certificate. The serialized B139 ledger nests B138 so every
time rescaling revalidates the original launch, tree, grade, source, and
inverse data. Tests lock the B138 proof, review, implementation, test, and
mathematical payload bytes.

## 2. Exact rescaling

For every resolved leaf count `n=1,...,20`, set

```text
y_n(T)=s^(n-1)y_n(tau0),
y_(n,m)(T)=s^(n-1)y_(n,m)(tau0),
s=27/25.
```

Recompute

```text
x_T=s x_0,
q_T=s q_0,
R_21(T)=Abar 21^20 x_T^20/[21!(1-q_T)].
```

The acceptance gates are `q_T<1`, total center `<2230000`, and grade-resolved
exterior source `<15/2`. Canonical digests independently cover the rescaled total
coefficients, grade coefficients, remainder, grade ledger, exterior pairs,
and exact source fraction.

## 3. Rescaled Volterra inverse

With `Cbar=2230000`, the exact rational argument-square bound is

```text
q^2<(44/19)Cbar^2 T=14769513/1187500<25/2.
```

Use `e<87/32` and `sqrt(e)<5/3` to obtain

```text
exp(q^2)<(87/32)^12(5/3),
Rbar=(87/32)^12(5/3)/2230000 <61/500.
```

The certificate reconstructs every rational multiplication and strict
comparison.

## 4. Nonlinear radius

The independent exact replay sharpened the initial `epsilon_bar=9`, `r=3/2`
design before sealing. Freeze `epsilon_bar=15/2` and `r=5/4`. Using the
simpler `Rbar<1/8`, the caps alone give

```text
Rbar(15/2+r^2)<(1/8)(145/16)=145/128<5/4,
2Rbar r<(1/4)(5/4)=5/16<1,
1-4Rbar^2*(15/2)>17/32>1/2.
```

The executable stores the sharper exact rational margins.

## 5. Fail-closed tests

Tests will cover:

- exact strict comparison with the B92--B93 horizon;
- recomputation rather than naive scaling of the unresolved remainder;
- all total and grade coefficient digests;
- all six ordered exterior pairs and source `<15/2`;
- the Volterra argument, exponential, inverse, and radius gates;
- rejection of a forged scale, omitted pair, stale B138 digest, source cap,
  inverse cap, or radius;
- strict frozen JSON round-trip and extra-field rejection; and
- absence of temporary-path dependencies.

A written theorem and three independent reviews are required before the new
endpoint is called certified.
