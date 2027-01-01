# Affine stretching two-cutoff window through `2.147184e-6`

## Exact theorem

Fix the B57--B62 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

B62 certifies both cutoff charts on `[2e-9,527.775e-9]`. B63 extracts the affine part of the
stretching derivative and closes the eight exact contiguous extension slabs

```text
[527775,1714220]e-12, [1714220,2077886]e-12,
[2077886,2136960]e-12, [2136960,2145694]e-12,
[2145694,2146968]e-12, [2146968,2147153]e-12,
[2147153,2147180]e-12, [2147180,2147184]e-12.              (2)
```

The first slab begins exactly where B62 ends. Their gap-free union is

```text
[2e-9,2.147184e-6].                                          (3)
```

On every accepted slab and at both cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 are strictly
positive. Therefore `Gamma_q=P G_q/(X^2T)>1` throughout (3). This is a fixed-datum local
certificate, not a crossing, recurrence, or neighborhood theorem.

## Frozen B62 and B57 sources

B63 refuses to construct a field, transfer, or interval if the committed B62 theorem packet or
the B57 coefficient generator changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b62-hilbert-flux-two-cutoff-window.md` | `840ea924ef50a633837e4fa1481068114fceaaacbfc97d8a3af388ca55078994` |
| `tests/test_b62_hilbert_flux_two_cutoff_window.py` | `44c7684bd444343c56b591eda6230c44d32bdf22c32e959f21f1f0dcd27c70d5` |
| `tests/b57_two_scale_p4_generator.py` | `edbfd33ccf3dfa48ae5c52c65aabac87886058c19617fe6017e53bdd00a4a2a7` |

The B62 Pydantic certificate is reconstructed before use. Its transitive B57 diagnostic and tail
locks are retained. Independently, the executable reconstructs the first two normalized Taylor
coefficients

```text
c_0=U_0/L_c,       c_1=U'_0/L_c^3.                          (4)
```

Their exact support/digest pairs are

```text
c_0: 44 modes,  2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608,
c_1: 658 modes, d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df.
                                                                    (5)
```

Both digests must also equal the corresponding entries in the sealed B57 tail certificate.

## Exact affine Hessian covector

Let

```text
Q(a,b)=P(a cross curl(b)),
C(a,b,c)=<a,Q(b,c)>_enstrophy,
S(v)=C(v,v,v).                                               (6)
```

Since `S` is cubic, its mixed second derivative is the sum of six exact trilinear placements:

```text
D^2S(c_0)[c_1,e]
 =C(c_1,e,c_0)+C(c_1,c_0,e)
 +C(e,c_1,c_0)+C(e,c_0,c_1)
 +C(c_0,e,c_1)+C(c_0,c_1,e).                               (7)
```

This identity, rather than a sampled finite-difference assertion, is the algebraic proof used for
the reconstruction. For arbitrary exact Fourier fields `a,b,c`, each term is evaluated by

```text
C(a,b,c)
 =Re sum_(k=p+q) conjugate(|k|^2 a_k)
                    dot [b_p cross (i q cross c_q)].        (8)
```

The Leray projector may be omitted in (8): `a_k` is divergence-free, multiplication by `|k|^2`
preserves that property, and the orthogonal projector is self-adjoint. For each target `k`, the
executable iterates the smaller of the two input supports and obtains its partner as `q=k-p`.
Thus (8) is the optimized form of the same exact convolution, with no truncation or floating-point
operation.

The possible nonzero action is supported on

```text
supp(c_0) union supp(c_1) union (supp(c_0)+supp(c_1)).       (9)
```

After Hermitian pairing, (9) contains exactly 5,214 representative modes. At every representative
mode, the two integer transverse vectors and their real and imaginary phases form four mutually
orthogonal real `L2` directions. Directions outside (9) have zero action by (8). Consequently the
complete real mean-zero Hermitian divergence-free tangent space is represented by

```text
g_1=sum_d d D^2S(c_0)[c_1,d]/||d||_2^2,                    (10)
```

where the sum runs over all `4*5214=20856` directions. Equation (10) is the full proof of the Riesz
representation; the deterministic 24-direction edge/quartile comparison in the executable only
regresses the optimized implementation against the older stock Hessian action. It is not used as
the mathematical proof.

The result is a 9,634-mode L2 Riesz covector with canonical digest

```text
a1ecf9e457bed3c74ead028eeb3ec457cf42e8a5a9c852c91e5f7b1dd4ceadd8. (11)
```

## Exact Hilbert dual constant and scale

Because (10) is an `L2` covector, insert the B57 tail weight directly:

```text
gtilde_1(k)=L_c^2/(L_c^2+|k|^2) g_1(k),
K_1^2=||gtilde_1||_2^2.                                    (12)
```

The executable freezes and reconstructs the full exact rational numerator and denominator of
`K_1^2`. The numerator and denominator have 46,751 and 46,649 bits, respectively. Their canonical
`numerator/denominator` SHA-256 is

```text
937b0ac0d1fc7d0a2098e4e1089e60a8bfa7706b4fa4da8ef4bd3dd8c7cb787c. (13)
```

It also checks the strict exact ceiling bracket

```text
(2,399,724,417,342,326)^2 < K_1^2
                          <=(2,399,724,417,342,327)^2.      (14)
```

Therefore, for every admissible tail `e`,

```text
|D^2S(c_0)[c_1,e]|
 <=K_1 ||(I+Lambda/L_c^2)e||_2
 <=2,399,724,417,342,327 Y.                                (15)
```

The last step uses exactly the sealed weight-two Wiener tail inequality already used by B60:
Euclidean component norm is bounded by box norm and
`1+|k|_2^2/L_c^2 <=(1+|k|_1/L_c)^2`.

## Refined stretching transfer

Write the quartic center as

```text
p_4(s)=c_0+s c_1+z_ge2(s),
Z(s)=sum_(n=1)^4 M_(2,n)s^n,
Z_ge2(s)=sum_(n=2)^4 M_(2,n)s^n,
A_0=M_(2,0),                   ||e(s)||_(Wiener,2)<=Y(s).   (16)
```

On a slab with right endpoint `H`, extract `DS(c_0)[e]` and
`s D^2S(c_0)[c_1,e]` exactly. The second extraction removes all six `c_0,c_1s,e` placements.
The remaining cubic placements are bounded by

```text
R_aff(H)=6 A_0 Z_ge2(H)Y(H)+3 Z(H)^2Y(H)
        +3(A_0+Z(H))Y(H)^2+Y(H)^3.                         (17)
```

The four terms account for the remaining six `c_0,z_ge2,e` placements, three `z,z,e`
placements, three `(c_0+z),e,e` placements, and the single `e,e,e` placement. In particular, the
`(s c_1,s c_1,e)` term remains safely inside `3Z^2Y`; it has not been discarded.

Using the B60 launch-gradient ceiling `Kbar_0=7,099,878,220,263`, `0<=s<=H`, and the physical
identity `T(L_cv)=L_c^3S(v)`, the complete targeted radius is

```text
epsilon_T(H)
 =L_c^3(Kbar_0+H Kbar_1)Y(H)
  +L_c^6 C_lat[6A_0 Z_ge2(H)Y(H)+3Z(H)^2Y(H)
               +3(A_0+Z(H))Y(H)^2+Y(H)^3].                (18)
```

Thus the affine factor has physical scale `L_c^3`; the generic remaining trilinear estimate keeps
the already proved `L_c^6 C_lat` scale. At the final accepted endpoint `H=2.147184e-6`, exact
reconstruction gives

```text
Y(H)                  =2.799471416773771e-10,
Z(H)                  =1.7818898852538345,
Z_ge2(H)              =1.0553592514487321e-3,
R_aff(H)              =1.5351208382472516e-8,
linear affine radius  =1.687416007053520e14,
nonlinear radius      =1.820482712849787e20,
epsilon_T(H)          =1.8204844002657944e20.              (19)
```

All displayed decimals are derived summaries; every gate uses the exact `Fraction` value.

Only B62's stretching-transfer entry is replaced. Its cutoff-specific Hilbert flux transfers are
retained independently for the high and low cutoffs, while the generic B59 `E`, `X`, and `P`
transfers and every central high-degree remainder remain unchanged.

## Old boundary improvement and accepted margins

On B62's rejected slab `[527.775,527.776]e-9`, the old stretching transfer was
`5.091365386320496e19` and gave

```text
T_lower,old=-4.732235703438143e14.                          (20)
```

The affine transfer there is `8.967424827055618e15`, and fresh exact interval reconstruction gives

```text
T_lower,new=5.0904213214807564e19                           (21)
```

for both charts. Hence the first B63 slab genuinely absorbs the exact B62 obstruction; the result
is not obtained by merely relabeling the old endpoint.

Fresh Horner interval arithmetic is then applied separately on every slab in (2), always using
that slab's right-endpoint tail. On the final accepted slab `[2.147180,2.147184]e-6`, the exact
lower margins have the following displayed scales:

| cutoff | `X` | `P` | `T` | `G` | `H_gamma` | P2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `17576` | `4.152692115900e19` | `2.996610607805e27` | `2.544128771884e14` | `1.465013958178e34` | `4.318618165375e61` | `9.831710466720e27` |
| `8788` | `4.152692115900e19` | `2.996610607805e27` | `2.544128771884e14` | `5.427778592208e35` | `1.625779308600e63` | `2.104696606787e26` |

The products are reconstructed as

```text
G_q=2TE-F_qX,       H_gamma,q=PG_q-X^2T,       P2_q=q^2X-P. (22)
```

Because `X`, `T`, and `H_gamma,q` have positive lower enclosures, (22) also gives
`Gamma_q=P G_q/(X^2T)>1` without a quotient interval near a zero denominator.

## Exact rejected boundary

The identical construction is applied to the next slab `[2.147184,2.147185]e-6`. At both cutoffs,
`X`, `P`, `G`, `H_gamma`, and P2 keep positive lower enclosures. Only `T` loses a positive lower
enclosure:

```text
T_lower=-2.297016808389e13 < 0 < T_upper.                   (23)
```

The high-cutoff `G` and `H_gamma` lower enclosures still have scales `1.464962391507e34` and
`4.318463509083e61`; the low-cutoff values have scales `5.427783274134e35` and
`1.625780710262e63`. This is enclosure insufficiency, not an opposite-sign theorem. It does not
prove that actual stretching is nonpositive, and the rejected endpoint is not part of (3).

## Truth boundary

B63 proves no `Gamma=1` crossing, no recurrence, no open-ball theorem, no P1 estimate or critical
Morrey control, no arbitrary-data continuation, and no statement beyond the certified slab union.
The rejected extension is not an opposite-sign theorem. There is no singularity or blowup theorem,
no global regularity theorem, and no solution of the Clay problem.

The fail-closed executable certificate is
[test_b63_affine_stretching_two_cutoff_window.py](../tests/test_b63_affine_stretching_two_cutoff_window.py).
