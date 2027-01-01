# B178 exact instantaneous NSE transversality

## Result and boundary

Let `w` be the exact stationary shape sealed by B175 on
`T3=(R/(2*pi*Z))^3`, and write

```text
N(u)=P(u cross curl(u)),       Lambda=-Delta,
X=real mean-zero divergence-free dot H2(T3).
```

B178 proves that, for every `nu>0`,

```text
inf_(a,alpha in R,c in R3)
  ||a N(w)-nu Lambda w-alpha w+c dot grad w||L2 > nu/26.       (1)
```

Thus the instantaneous Navier--Stokes vector field at `w` is not tangent to
the positive-amplitude/translation orbit, even after arbitrary real scaling
of `N(w)`. This is an instantaneous non-tangency theorem only. It is not a
trajectory estimate, a blowup theorem, an NSE regularity theorem, or a Clay
claim.

## Fourier and volume conventions

Set `V=(2*pi)^3` and use

```text
f_hat(k)=(1/V) integral_T3 f(x) exp(-i k dot x) dx.
```

For a coefficient sequence `d=(d_k)`, define

```text
||d||ell2_seq^2 = sum_(k!=0) |d_k|^2,
||d||X_seq^2    = sum_(k!=0) |k|^4 |d_k|^2.                 (2)
```

Parseval and the homogeneous `H2` definition give, exactly,

```text
||sqrt(V) f_hat||ell2_seq = ||f||L2_physical,
||sqrt(V) f_hat||X_seq    = ||f||X_physical.                (3)
```

This volume cancellation is essential. The direct matrix below acts on
coefficient sequences, not on a physically normalized Fourier field.

The frozen rho32 bytes give a real parameter vector `c_raw`,
`Q32=sum_j c_raw_j^2`, and the energy-normalized center `v32`. Put

```text
vtilde_hat = sqrt(V) v32_hat = c_raw/sqrt(Q32),
wtilde_hat = sqrt(V) w_hat.
```

B170 and the exact rho32 parser independently reconstruct `Q32`. The sealed
B175 root radius is

```text
r0=3/250000000000,
||wtilde_hat-vtilde_hat||X_seq
 = ||w-v32||X_physical < r0.                                (4)
```

## The six-row direct matrix

For a coefficient sequence `d`, define the six-column operator

```text
M_seq(d)=[Nhat(d),d,i*k1*d,i*k2*d,i*k3*d,|k|^2*d].          (5)
```

Here `Nhat(d)` is the direct convolution for the formal Fourier series with
coefficients `d`. The verifier reconstructs all 17,070 signed modes on the
strict source support `|k|<16`, with Hermitian rule
`d_-k=conjugate(d_k)`. It uses

```text
d_p cross (i l cross d_l)
 = i(l(d_p dot d_l)-d_l(d_p dot l)),                         (6)
```

retains the Leray projector until pairing with a transverse output basis,
and then removes it only because that basis is perpendicular to the output
mode. The derivative and Laplacian columns use `i*k_j` and `|k|^2` with the
displayed signs.

The real-coordinate functional at a positive Hermitian representative is

```text
ell=sqrt(2) Re or sqrt(2) Im of a transverse coefficient.    (7)
```

Consequently the real rows are orthonormal coordinate covectors for
`ell2_seq`; there is no second Hermitian factor. The six semantic rows are:

| mode | component | basis/phase | rho32 rep | parameter | `|k|^2` | ordered signed pairs |
|---|---:|---|---:|---:|---:|---:|
| `(0,0,1)` | 0 | `b1/Re` | 0 | 0 | 1 | 16,276 |
| `(0,1,0)` | 2 | `b2/Re` | 62 | 250 | 1 | 16,276 |
| `(1,0,0)` | 1 | `b1/Im` | 3,204 | 12,817 | 1 | 16,276 |
| `(1,0,0)` | 0 | `b1/Re` | 3,204 | 12,816 | 1 | 16,276 |
| `(0,1,-1)` | 3 | `b2/Im` | 61 | 247 | 2 | 15,946 |
| `(2,0,1)` | 2 | `b2/Re` | 6,406 | 25,626 | 5 | 15,288 |

The component order is `b1/Re,b1/Im,b2/Re,b2/Im`. The basis is rebuilt by
choosing the first coordinate of minimum absolute magnitude and setting

```text
b1=(e_a cross k)/sqrt(|k|^2-k_a^2),   b2=(k cross b1)/|k|.
```

The semantic indices, basis vectors, support, pair counts, and all 36 entries
are reconstructed rather than trusted as labels.

## Directed singular-value certificate

The verifier parses every binary64 rho32 coordinate as its exact dyadic
rational. Each selected convolution entry is accumulated through exact
integer/rational identities and rounded outward to fixed dyadic precision.
Independent deterministic workers evaluate 128, 160, and 192 bits. The 160
bit matrix is contained in the 128 bit matrix and the 192 bit matrix is
contained in the 160 bit matrix.

At each precision the verifier constructs, by outward interval arithmetic,

```text
G=M_seq(vtilde_hat)^T M_seq(vtilde_hat)-(1/625) I6.          (8)
```

It then performs an interval `LDL^T` elimination. Every division uses a
strictly positive interval pivot. At 192 bits the six pivot midpoints are
approximately

```text
0.2157196492, 0.6444542936, 0.5478121287,
0.4187273349, 0.4558706793, 0.003050829082.
```

The stored rational lower endpoints are all positive. Hence (8) is positive
definite and

```text
sigma_min(M_seq(vtilde_hat)) > 1/25.                         (9)
```

This uses the matrix shift `1/625=(1/25)^2`. Neither a determinant test nor
an incorrect `1/25` matrix shift is used.

## Complete perturbation bound

Let

```text
A4=sum_(k in Z3, k!=0) |k|^-4.
```

With max-shell index `n`, shell one contributes exactly `89/9`, and shell
`n` has `24n^2+2` lattice points. Therefore

```text
A4 < 89/9 + 24 sum_(n>=2)n^-2 + 2 sum_(n>=2)n^-4
   < 89/9 + 18 + 5/24
    = 2023/72 < (27/5)^2 < 49.                              (10)
```

The two strict series bounds follow from the first term plus the decreasing
integral tail:

```text
sum_(n>=2)n^-2 < 1/4+integral_2^infinity x^-2 dx=3/4,
sum_(n>=2)n^-4 < 1/16+integral_2^infinity x^-4 dx=5/48.
```

Cauchy--Schwarz yields
`sum_k |d_k|<=sqrt(A4)||d||X_seq`. Parseval for the formal coefficient
series, the pointwise cross-product inequality, and contraction of Leray
give

```text
||Nhat(vtilde_hat+z)-Nhat(vtilde_hat)||ell2_seq
 <= sqrt(A4)(2||vtilde_hat||X_seq+||z||X_seq)||z||X_seq.    (11)
```

The exact rho32 reconstruction gives
`||vtilde_hat||X_seq^2< (183/100)^2`. For `||z||X_seq<r0`,

```text
(27/5)(2(183/100)+r0) < 20,                                 (12)
```

so the nonlinear column changes by less than `20 r0`.

For the other five columns, their Frobenius norm squared is bounded by

```text
||z||ell2_seq^2 + sum_j||i*k_j*z||ell2_seq^2
  + |||k|^2*z||ell2_seq^2
 <= 3||z||X_seq^2.                                         (13)
```

Thus their joint operator norm is at most `sqrt(3)||z||X_seq`, strictly less
than `2||z||X_seq`. Combining (12)--(13),

```text
||M_seq(wtilde_hat)-M_seq(vtilde_hat)||operator
 < 22 r0 < 27 r0.                                          (14)
```

Weyl's singular-value inequality, (9), and (14) imply

```text
sigma_min(M_seq(wtilde_hat))
 > 1/25-27r0
 = 9999999919/250000000000
 > 1/26.                                                    (15)
```

## Conversion to the physical residual

For

```text
R=a N(w)-nu Lambda w-alpha w+c dot grad w,
q=(a/sqrt(V),-alpha,c1,c2,c3,-nu),
```

quadratic homogeneity of `N` and the definitions above give the exact
coefficient-sequence identity

```text
M_seq(wtilde_hat) q = sqrt(V) R_hat.                         (16)
```

The six selected rows contract `ell2_seq`, `||q||2>=nu`, and (3), (15),
(16) give

```text
||R||L2_physical
 = ||sqrt(V)R_hat||ell2_seq
 >= ||selected(sqrt(V)R_hat)||2
 > (1/26)||q||2
 >= nu/26.
```

Taking the infimum over `a,alpha,c` proves (1).

## Evidence and truth boundary

The strict Pydantic-v2 certificate re-hashes and reparses the exact rho32
input/parser, the B170 normalization bridge, and the sealed B175 source,
proof, certificate, and summary at commit
`657983bcaf029b6f60d7ec0c91be2832775b5388`. It also locks the direct verifier
and all three precision results, reconstructs the shifted Gram and interval
LDL, and recomputes every rational bound in (4), (10)--(15).

The frozen verdict is
`EXACT_INSTANTANEOUS_NSE_TRANSVERSALITY_ONLY`. It does not promote B177 or
any trajectory argument and does not claim blowup, NSE regularity, or a Clay
solution.
