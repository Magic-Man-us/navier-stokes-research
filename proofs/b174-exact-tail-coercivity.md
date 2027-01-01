# B174 exact rho12 pure-tail coercivity

Status: **the analytic pure-tail block at the exact B170 rho12 center is
certified; all coupled and nonlinear conclusions remain open**.

Let `v12` be the normalized strict-radial rho12 center certified by B170.  On
the `2*pi` periodic torus, write

```text
e(u) = (1/2) integral |curl u|^2,
D(u) = integral |Delta u|^2,
S(u) = integral curl u . ((curl u . grad)u),
log Theta(u) = 4 log S(u) - 3 log e(u) - 3 log D(u).
```

The `E` and `X` norms are

```text
||t||_E^2 = integral |curl t|^2,
||t||_X^2 = integral |Delta t|^2.
```

This packet proves, for every Hermitian divergence-free Fourier field `t`
supported on signed modes with `|k| >= 12`,

```text
-D2 log Theta(v12)[t,t] >= c_T ||t||_X^2,
c_T >= 5792443723355714785/12850343904767239728
    > 11/25.
```

## The negative Hessian and the pure-tail reduction

Differentiating the three logarithms gives the exact quadratic form

```text
-D2 log Theta
 = -4 D2S/S + 4 DS tensor DS/S^2
   +3 D2e/e - 3 De tensor De/e^2
   +3 D2D/D - 3 DD tensor DD/D^2.
```

The center has strict support `|k|<12`, while `t` has support `|k|>=12`.
Fourier orthogonality therefore gives

```text
De(v12)[t] = DD(v12)[t] = 0.
```

The quadratic definitions give

```text
D2e[t,t] = ||t||_E^2,
D2D[t,t] = 2 ||t||_X^2.
```

The remaining rank-one term is the complete square

```text
4 DS(v12)[t]^2/S^2 >= 0.
```

It is dropped only as this complete pure-tail square.  This is not a claim
that an isolated low-tail block of the same tensor has a sign.

## Directed stretching and Fourier-tail bounds

Put `omega=curl v12` and `eta=curl t`.  Expanding
`S(v12+s*t)` twice gives

```text
D2S(v12)[t,t]
 = 2 integral [eta . (grad v12) eta
               + eta . (grad t) omega
               + omega . (grad t) eta].
```

Hölder's inequality, periodic integration by parts where needed, and the
divergence-free identity `||grad t||_2=||curl t||_2` imply

```text
|D2S(v12)[t,t]|
 <= 2 sup_x(||grad v12(x)||_F + 2||curl v12(x)||_2) ||t||_E^2.
```

B168 certifies the exact multiplier endpoint

```text
M_hi = 47638013/45200000.
```

Before using any Fourier tail conversion, the preceding identities give

```text
Q(t) := -D2 log Theta(v12)[t,t]
 >= (6/D(v12)) ||t||_X^2
    +(3/e(v12)-8 M(v12)/S(v12)) ||t||_E^2.
```

## Endpoint monotonicity and exact arithmetic

B170 certifies

```text
D(v12) <= D_hi = 3332934/1000000,
e(v12) <= e_hi = 1194791/1000000,
S(v12) >= S_lo = 10709/250000.
```

The dissipation reciprocal uses its upper endpoint.  The full coefficient of
the `E` norm has the directed lower bound

```text
C_lo = 3/e_hi - 8*M_hi/S_lo
     = -280956994951415/1445836900547
     < 0.
```

The sign is essential.  The enstrophy and stretching summands may not be
converted separately.  Only after they have been grouped and `C_lo<0` has
been proved do we use the tail inequality.  For every tail coefficient,
`|k|^2>=12^2`; coefficientwise comparison with the same nonnegative Fourier,
Hermitian, and volume weights gives

```text
||t||_E^2 <= ||t||_X^2/12^2,
C_lo ||t||_E^2 >= C_lo ||t||_X^2/12^2.
```

Thus the exact reduced-rational ledger is

```text
Q(t) >= (6/D_hi) ||t||_X^2 + C_lo ||t||_E^2
     >= (6/D_hi+C_lo/12^2) ||t||_X^2,

6/D_hi                 = 1000000/555489,
C_lo                    = -280956994951415/1445836900547,
C_lo/12^2               = -280956994951415/208200513678768,
c_T lower               = 5792443723355714785/12850343904767239728,
c_T lower - 11/25       = 3457310131453232617/321258597619180993200 > 0.
```

No sampled Fourier grid or finite tail truncation enters this step.

The factors `6`, `3`, and `8` are respectively `3*2`, `3*1`, and `4*2`:
the logarithmic coefficient times the corresponding second-variation
coefficient.  The frozen schema rejects changing any factor, sign, cutoff,
endpoint, or endpoint role.

## Source closure, replay, and truth boundary

The certificate hashes the B168 multiplier summary, implementation, direct
scanner, and certificate, together with the B170 center summary,
implementation, direct scanner, and certificate.  It reconstructs the four
endpoints from those frozen bytes.  The summary hashes of both packets are
also checked against the promoted source and certificate hashes.  B172 is
not used by this proof.

From the repository root, replay the certificate with

```bash
uv run python -m ns_persistence.certification.stationary_tail_coercivity \
  /tmp/b174-exact-tail-coercivity.json
cmp /tmp/b174-exact-tail-coercivity.json \
  research/runs/b174-exact-tail-coercivity/b174-exact-tail-coercivity.json
```

This proves only analytic pure-tail coercivity at the fixed exact rho12
center.  It does not certify the restricted residual, the low block, the
low-collar cross norm, a stationary root, local or global maximality, Ward
multiplier elimination, Navier--Stokes regularity, or any Clay-problem
claim.
