# Adaptive simultaneous two-cutoff window

## Exact theorem

Fix the B57/B58 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,              s=L_c^2t.       (1)
```

For its exact smooth solution, the eight exact rational slabs

```text
[ 2,10]e-9, [10,20]e-9, [20,30]e-9, [30,40]e-9,
[40,50]e-9, [50,52]e-9, [52,54]e-9, [54,55]e-9             (2)
```

form a contiguous common window. On every slab and at both cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 are strictly positive. Consequently,

```text
Gamma_q = P G_q/(X^2 T) > 1,
q in {8788,17576},             2e-9 <= s <= 55e-9.          (3)
```

Here `G=2TE-FX`, `H_gamma=PG-X^2T`, and P2 is `q^2X-P`. The endpoint assertions in (3)
are included. This is a theorem about one fixed genuinely three-dimensional B57/B58 center
trajectory; it is not an open-neighborhood statement.

## Frozen sources

The executable certificate refuses to run if any sealed input byte changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b57-two-scale-p4-diagnostics.json` | `22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555` |
| `proofs/b58-simultaneous-two-cutoff-window.md` | `df244ca09434fb682fb9524f1f29d0d6c378a7116a0d10d8bc565084472ced13` |
| `tests/test_b58_simultaneous_two_cutoff_window.py` | `a6e255b7876b487d2cc3109fe21915ff1942440f7244559bae4f41f12eb11e6a` |

The B57 JSON is then parsed through its own fail-closed model. Thus B59 starts from the sealed exact
primitive coefficients, Wiener moments, residual moments, lattice constant, cutoffs, and primitive
digests; it does not silently replace them by decimal data.

## Right-endpoint state tail on each slab

Let `b` be the exact right endpoint of one slab in (2), let `M_(j,n)` be the B57 Wiener table, and
let `R_d` be its five residual moments, indexed by `d=4,...,8`. B59 reconstructs anew

```text
C_mix(b) = 2 sum_(n=0)^4 M_(3,n)b^n,
R_4(b)   = sum_(d=4)^8 R_d b^(d+1)/(d+1),
D(b)     = 1-(C_mix(b)+1/4)b,
Y_4(b)   = R_4(b)/D(b),                 e(b)=L_c Y_4(b).    (4)
```

Every one of the eight denominators is positive and every `Y_4(b)` stays below the frozen B57
bootstrap threshold. At the largest accepted endpoint,

```text
C_mix(55e-9) = 54241.87980471711...,
D(55e-9)     = 0.9970166828607406...,
Y_4(55e-9)   = 2.734838344892890...e-18,
e(55e-9)     = 1.201687968745936...e-14.                   (5)
```

These decimals only display scale. The executable comparisons use `Fraction` throughout.

## Independent local diagnostic enclosure

For each cutoff chart and each slab `I=[a,b]`, B59 independently rescales the frozen normalized
primitive polynomials. The `E,X,P` coefficients receive `L_c^2`; the `T,F` coefficients receive
`L_c^4`. Exact Horner interval arithmetic evaluates each physical polynomial on `I`.

The degree-five-and-higher polynomial-product remainders at the local right endpoint are

```text
rho_E = (L_c^2/2) sum_(i+j>=5) M_(0,i)M_(0,j)b^(i+j),
rho_X =  L_c^4    sum_(i+j>=5) M_(2,i)M_(0,j)b^(i+j),
rho_P =  L_c^6    sum_(i+j>=5) M_(2,i)M_(2,j)b^(i+j),
rho_T = 3L_c^6 sum_(i+j+k>=5) M_(2,i)M_(2,j)M_(3,k)b^(i+j+k),
rho_F = 3L_c^4 sum_(i+j+k>=5) M_(2,i)M_(2,j)M_(3,k)b^(i+j+k).       (6)
```

Let

```text
C(b)  = L_c sum_(n=0)^4 M_(2,n)b^n,
Q_2   = 2C(b)e(b)+e(b)^2,
Q_3   = 3C(b)^2e(b)+3C(b)e(b)^2+e(b)^3.                   (7)
```

The actual-state transfer radii are reconstructed independently on every slab as

```text
(epsilon_E,epsilon_X,epsilon_P,epsilon_T,epsilon_F)
 = (Q_2/2, L_c^2Q_2, L_c^4Q_2, L_c^3 C_lat Q_3, L_c C_lat Q_3).   (8)
```

Thus each primitive interval is exactly

```text
primitive(I) = center(I)+[-rho,rho]+[-epsilon,epsilon].     (9)
```

Fresh interval products then reconstruct `G`, `H_gamma`, and P2. The result is also loaded into the
B57 `DiagnosticSlab` model, whose separate product validator checks these three derived intervals.
No B58 bridge-enclosure helper supplies a B59 sign.

On the last accepted slab `[54,55]e-9`, the lower margins are

| cutoff | `X` | `P` | `T` | `G` | `H_gamma` | P2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `17576` | `4.152757060992e19` | `2.996683438335e27` | `2.298690638315e17` | `1.410045113504e34` | `4.223684233384e61` | `9.831838227174e27` |
| `8788` | `4.152757060992e19` | `2.996683438335e27` | `2.298690638315e17` | `2.738269064704e34` | `8.203950950346e61` | `2.104469519056e26` |

The certificate checks all six lower margins on every slab, rather than inferring the earlier
slabs from this final table.

## The immediate extension is not certified

The same declared construction is applied to `[55,56]e-9`. The current high-cutoff `T` enclosure
has lower endpoint

```text
T_center,lower = 5.308350180963e18,
rho_T          = 3.031254372813e11,
epsilon_T      = 5.451942002710e18,
T_lower        = -1.435921248721e17.                       (10)
```

The high-cutoff lower bounds for `X`, `P`, `G`, `H_gamma`, and P2 remain positive on this slab;
`T` is the only required sign that the current enclosure loses.

The dominant-error decomposition splits

```text
epsilon_T = 5.451942002710e18
          + 2.280243792668e-3
          + 3.178996738786e-25,                            (11)
```

into the linear actual-state stretching transfer, its quadratic correction, and its cubic
correction. The linear term is larger than `rho_T` and than the sum of the other two transfer
terms. This identifies the present enclosure bottleneck. It does not prove that the exact `T` is
negative on any part of `[55,56]e-9`; rejection is certificate insufficiency only.

## Truth boundary

B59 proves a local fixed-center positive window. It proves no `Gamma=1` crossing, no recurrence,
no open-ball theorem, no P1 estimate or critical Morrey control, no arbitrary-data continuation,
and no statement beyond the certified slab union. In particular, the rejected next slab is not an
opposite-sign theorem. There is no blowup theorem, no global regularity theorem, and no solution of
the Clay problem.

The fail-closed executable certificate is
[test_b59_adaptive_two_cutoff_window.py](../tests/test_b59_adaptive_two_cutoff_window.py).
