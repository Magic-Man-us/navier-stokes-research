# B138 projected-center correction certificate design

Date: 2026-08-29
Status: implementation contract before arithmetic observation

## 1. Certificate outputs

The frozen certificate will contain:

1. the sealed B137 mathematical digest;
2. exact grade-resolved coefficients through leaf count twenty;
3. one outward `C_m` bound for each retained grade `m=-2,...,2`;
4. the ordered exterior grade pairs and their exact source contributions;
5. a strict rational cap `epsilon_bar` for `||g2||_(C_tW_-1)`;
6. rational heat-kernel, Volterra-argument, exponential, and right-inverse
   caps;
7. the direct quadratic radii discriminant and one exact admissible radius;
8. canonical fraction and mathematical payload digests.

Every model is strict, frozen, extra-forbidden, default-validating, and
instance-revalidating. Validators reconstruct arithmetic rather than checking
only labels.

## 2. Grade algorithm

Aggregate the B137 label terms by `(Taylor degree,signed vertical grade)`, then
multiply the sparse Laurent polynomial exactly. For each leaf count `n`, keep
Taylor degree at most `n-1` and read the coefficient at degree `n-1` for each
retained final grade.

For each `m`, define

```text
C_m=sum_(n=1)^20 y_(n,m)+B_21,
```

where `B_21` is B137's complete unresolved remainder. This intentionally
charges the full remainder to every grade. Hermitian launch symmetry should
be reconstructed as `C_-m=C_m`, but the source computation retains ordered
pairs explicitly.

The exterior source cap is

```text
epsilon=sum_(p,q in [-2,2], |p+q|>2) C_p C_q.
```

The first acceptance target is the strict exact inequality `epsilon<8`.

## 3. Volterra algorithm

Let `Cbar=2222670` and `tau=10^-12`. The nonautonomous linear equation is

```text
h=Kf+K DN(c2)h.
```

The heat derivative-loss kernel is bounded by
`(2er)^(-1/2)`. Iterating the center kernel gives an absolutely convergent
weakly singular Volterra series. The implementation will certify

```text
q=Cbar sqrt(2 pi tau/e),
q^2<(44/19)Cbar^2 tau
 =543428812179/47500000000 <23/2,
e^(q^2)<(11/4)^11(5/3)
 =1426558353055/12582912.
```

The exact shifted Volterra series is

```text
||S|| <=[E_(1/2)(q)-1]/(2Cbar).
```

Since `E_(1/2)(q)=exp(q^2)(1+erf(q))<2exp(q^2)`, this gives

```text
Rbar=285311670611/5593532203008 <0.051008 <0.074.
```

An earlier draft separately bounded the numerator and divided by an upper
bound for `q`, which has the wrong inequality direction. That route is
rejected. The repaired series cancels the denominator before applying any
rational bound.

## 4. Direct nonlinear gate

With `S` the certified right inverse, solve

```text
h=S(g2+Q(h,h)).
```

For `Y=Rbar epsilon_bar` and `Z=Rbar`, the ball map closes when

```text
Y+Z r^2<=r,                 2Zr<1.
```

Equivalently the discriminant `1-4Rbar^2 epsilon_bar` is positive. The
certificate will use an exact rational radius chosen before observing any
floating result. It must validate both inequalities directly.

## 5. Fail-closed tests

Focused tests will prove:

- B137 source locks and mathematical digest match;
- every grade coefficient, grade bound, source pair, and digest reconstructs;
- dropping an ordered exterior pair fails;
- assigning the common remainder to only grade zero fails;
- replacing the weakly singular series by a one-step geometric contraction
  cannot produce the baseline certificate;
- every rational transcendental comparison is strict;
- the selected radius satisfies self-map and contraction gates;
- JSON round-trip, extra-field rejection, and frozen mutation rejection work;
- no production or test source depends on `/tmp`.

The proof artifact and independent review are required before any claim that
the correction exists.
