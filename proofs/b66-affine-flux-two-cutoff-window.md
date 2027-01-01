# Affine flux two-cutoff window through `3.604849e-6`

## Exact theorem

Fix the B57--B65 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

B65 certifies both cutoff charts on `[2e-9,2.158305e-6]`. B66 retains every
sealed energy, enstrophy, palinstrophy, and stretching transfer. It replaces
only the cutoff-flux transfer by extracting its affine Taylor action exactly.
The ten contiguous extension slabs, in picoseconds of normalized time, are

```text
[2158305,3259897], [3259897,3534627], [3534627,3591014],
[3591014,3602141], [3602141,3604319], [3604319,3604745],
[3604745,3604828], [3604828,3604845], [3604845,3604848],
[3604848,3604849], all times 1e-12.                         (2)
```

The first endpoint equals the B65 endpoint. On every slab in (2), and at both
cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 have strictly positive exact
lower enclosures. The gap-free common window is therefore

```text
[2e-9,3.604849e-6].                                         (3)
```

Since `X`, `T`, and `H_gamma=P G-X^2T` are positive,
`Gamma_q=P G_q/(X^2T)>1` on (3). This is one fixed-datum local certificate.

## Frozen B65 source

B66 refuses to construct a certificate if either committed B65 artifact
changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b65-vertex-h-gamma-two-cutoff-window.md` | `b93d9875fe07ea9383c308c40d4cef3fd33cee644b5b6d4c93a556b641bd5a8d` |
| `tests/test_b65_vertex_h_gamma_two_cutoff_window.py` | `03b0a573ca26426ec29c4750674af7d9ae83d4b7a8f1cdf313c6575511963011` |

The executable reconstructs the complete B65 Pydantic certificate before
using it. B65's transitive B57--B64 locks and all previously sealed transfers
remain active. It independently reconstructs

```text
c_0:  44 modes, 2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608,
c_1: 658 modes, d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df.
                                                                    (4)
```

## Affine cutoff-flux covector

Let `P_q` be the sharp Fourier projection with the exact mask

```text
|k|^2 <= q^2,                                                   (5)
```

and write

```text
F_q(v)=<P_q v,P_q N(v)>_L2.
```

Because `N` is quadratic, direct differentiation gives

```text
D^2 F_q(c_0)[c_1,e]
 = <P_q e,  P_q DN(c_0)[c_1]>
 + <P_q c_1,P_q DN(c_0)[e]>
 + <P_q c_0,P_q DN(c_1)[e]>.                                (6)
```

Each linearized nonlinear term has two orders, so (6) contains the six trilinear placements of
`c_0`, `c_1`, and `e`, exactly once each.

The implementation evaluates the trilinear form as
`<a,b cross curl(c)>`. Self-adjointness moves `P_q` to the target slot.
The Leray projector on the nonlinear output can be removed only after pairing
with a transverse target. Consequently the target mode is masked by (5), but
the tangent field is not globally cutoff-truncated: a high tangent mode may
still interact into a low target mode. This is also why a cutoff of every input
would be incorrect.

The complete interaction envelope generated from (4) contains 5,214
representative nonzero modes and 20,856 real transverse directions. Every
representative mode is visited, using two transverse integer basis vectors and
both real phases. Zero is evaluated in all three coordinate directions and its
action is exactly zero before it is discarded. The completed fields are
checked mode by mode to be mean-zero, Hermitian, and divergence-free.

The lexicographically sorted envelope contains one representative equality
mode for each cutoff: `(0,8788,0)` and `(0,17576,0)`. This is distinct from the
nonzero gradient support: the high-cutoff covector has zero signed nonzero
coefficients on its equality shell, while the low-cutoff covector has two.
Synthetic fields at `(q,0,0)` and `(q+1,0,0)` independently verify inclusion at
equality and exclusion just outside it.

An independent exact construction checks the optimized trilinear lookup against
a closed-mask pair formula. For `p` in `supp(c_0)`, `r` in `supp(c_1)`,
`k=p+r`, coefficients `u=(c_0)_p`, `v=(c_1)_r`,
`J_pu=i p cross u`, and `chi_m=1_(|m|^2<=q^2)`, the unprojected direct L2
coefficient is

```text
C(p,r)=(chi_k-chi_r)(v cross J_pu)
      +(chi_k-chi_p)(u cross J_rv)
      +(chi_p-chi_r)J_k(u cross v),                         (7)
```

followed only by the transverse projector `P_k`. There is no extra division by
`|k|^2` beyond that projector and no inverse-Laplacian Riesz conversion.

The exact covector ledger is

| cutoff | signed support | field digest | equality support |
| --- | ---: | --- | ---: |
| `17576` | `5,046` | `3bc97e37976dcde29fac7c3e7f014def1ca0bfa91e63ea9e6c7b40409c5da05e` | `0` |
| `8788` | `3,734` | `f5382ef9be71e1d62b6425262ed539987dde10f0d5ec863844f685d1f38bf2ec` | `2` |

Completeness comes from the exhaustive interaction envelope, not from sampled
directions or digest agreement alone.

## Exact Hilbert constants and independent checks

For the direct L2 covector `g_(F,1,q)` reconstructed above, insert the B57 tail
weight once:

```text
gtilde_(F,1,q)(k)=L_c^2/(L_c^2+|k|^2) g_(F,1,q)(k),
K_(F,1,q)^2=||gtilde_(F,1,q)||_2^2.                         (8)
```

The full rational is reconstructed. Its frozen exact ledger is

| cutoff | numerator bits/digest | denominator bits/digest | `K^2` digest | strict ceiling |
| --- | --- | --- | --- | ---: |
| `17576` | `28825`, `fa202e97d9f807486f8e018cc151d9cde3e1bec347a8b021619dbe4c1a220d59` | `28769`, `cca7b612092087abc21b43647cbda609b18f1bae5a1624d6c18990f56d600b10` | `ac046195176c91e99b11dd36ae1757a73e73c026db36491ea1d7be16a3fae181` | `251,775,060` |
| `8788` | `22897`, `a5da231cb38a66192401e74e6387d534974dd01e628e1eedbb5d8d364523d6fe` | `22839`, `dd8dd4b05ba664532f274125b54220959bf6d4774c86fffdf8f53630e01b9795` | `280eccf65c5840c3f758c092c24a58184a7c644375ffb9156f94cbf51e038dd7` | `516,260,860` |

Exact integer arithmetic verifies `(Kbar-1)^2<K^2<Kbar^2` in both rows.

On a separate small exact witness with cutoff `q=2`, the closed-mask pair
formula includes an equality-shell mode and rejects an exterior mode. Its
complete direct covector equals a stock action-by-action reconstruction, its
zero-output sum cancels exactly, its support is 20, and its canonical digest is
`5931799e783d922a67a256b1a9a93c3937386ee57f53b5afe69449edba13623b`.

At 32 real directions from eight edge, interior, and equality modes, the
optimized six-placement lookup, the stock convolution formula (6), and the
final L2 covector pairing agree exactly. Their ordered action digest is
`c7fd81e084296662650ce91dcb41d6fd23a85a694c3aa3a510cd33b6ec84418a`.
Four directions at the outside-support mode `(1,2,4)` give zero action and zero
pairing. Finally, a primary 128-task construction and an independent 191-task
partition replay produce identical complete covectors.

## Refined physical flux transfer

At a slab right endpoint `b`, retain the sealed B57 quantities

```text
A_0=M_(2,0),
Z(b)=sum_(n=1)^4 M_(2,n)b^n,
Z_ge2(b)=sum_(n=2)^4 M_(2,n)b^n,
Y(b)=Y_4(b).                                                (9)
```

After extracting the constant and affine flux actions, the omitted trilinear
terms are bounded by

```text
R_1(b)=6A_0 Z_ge2(b)Y(b)+3Z(b)^2Y(b)
      +3(A_0+Z(b))Y(b)^2+Y(b)^3.                          (10)
```

The `6,3,3,1` coefficients enumerate every remaining cubic placement. Physical
flux scales as `F_q(L_cv)=L_c^4F_q(v)`, while one normalized perturbation
contributes one inverse dilation. The cutoff-specific radius is therefore

```text
epsilon_(F,q)(b)
 =L_c^3(Kbar_(F,0,q)+b Kbar_(F,1,q))Y(b)
  +L_c^4 C_lat R_1(b).                                    (11)
```

Only this flux radius replaces B65's value. The generic `E`, `X`, and `P`
transfers and B64's quadratic `T` transfer are unchanged.

At the old B65 rejected right endpoint `b=2.158306e-6`, the previous and new
flux radii are respectively

| cutoff | old radius | new radius | extracted `6A_0M_(2,1)bY` radius |
| --- | ---: | ---: | ---: |
| `17576` | `1.3579909196536310e16` | `9.7830281839955762e12` | `1.3570126168365568e16` |
| `8788` | `1.3579909304589336e16` | `9.7831362509423359e12` | `1.3570126168365568e16` |

For both rows the exact inequality `1388*new < old` holds. The newly inserted
affine Hilbert term is included in each new radius; it is not silently dropped.

## Exact ten-slab reconstruction

For every slab in (2), B66 reconstructs the quartic central primitive ranges,
right-endpoint high-degree radii, four retained transfers, refined flux
transfer, and the B65 positive-stretching 32-vertex evaluation of
`H_gamma=2EPT-PFX-X^2T`. All comparisons use exact `Fraction` endpoints.
The following table records every vertex minimum; its digest is SHA-256 of the
exact `numerator/denominator`.

| slab (`e-12`) | high `H_gamma` minimum / digest | low `H_gamma` minimum / digest |
| --- | --- | --- |
| `[2158305,3259897]` | `1.66511967141709165e63` / `3558a929e6b5e483c7b023291d72da73a380c2c7e3850900d17ca3d5fe028297` | `3.25587774708139680e63` / `e64f3f487c6cc730837b6fea31ec00fb37e382ad98f68ea06d2033f7392640bf` |
| `[3259897,3534627]` | `2.50831144075943509e63` / `46714631d35530958ff9be1d2013f8d8bc7db2306ba680d96816a804a3f5199e` | `4.91097449605942422e63` / `656213f1180453f8fac9df124fda478fbe85a330534a3eb86b4f09899cc95817` |
| `[3534627,3591014]` | `2.71813433021339103e63` / `0c7da80bc8223d2c6b0549339018bde9f4718a29fd60189f454dc3c2888bd7f2` | `5.32328056019658856e63` / `6095ac0f9069280f8b9b39b4a1691d607cfd5732ae039e4fee4faa41d41e5a72` |
| `[3591014,3602141]` | `2.76117866716181364e63` / `731625fc2d47315b0cf01f9681c50773270929034357e202424cef3f5bfeb678` | `5.40788355486094556e63` / `5ab8c66f4237c4ffccdfc545bf3484d5bbf468349d20b6a9be9aa589f8723013` |
| `[3602141,3604319]` | `2.76967198493523901e63` / `7232e16c988786657426a69d5796e45f870a09f73503c823b512c43220c7c54e` | `5.42457775429524708e63` / `566329e40dddcb409c5be855012318e301f7e6cfb84d3a015ddd4c79ea94f325` |
| `[3604319,3604745]` | `2.77133440375396683e63` / `183bc0928c011db26fabbdc9aae002ff00c0a82117b5e560168d5a43db2c8e71` | `5.42784541439435597e63` / `aaeb0dc493dd431c4853f21fe7aef4248de765a25ea83dd9125b90a9a2150a67` |
| `[3604745,3604828]` | `2.77165958886886922e63` / `9aaf6647dea4bede4d97cf44d96e4c6c9d5edad4346a56c7a488d70ae4c82cdf` | `5.42848457231979203e63` / `274ce6d0bfa5678fc5e8d95fa6b78509deb5fd1a12943f70cbd5b54eab11410b` |
| `[3604828,3604845]` | `2.77172286281460923e63` / `59108db9f8c93a0af23f53ed875acbde7186f348c306c86ac827303c5ad376d4` | `5.42860901937189826e63` / `a8f73ce57ba9674e0f5125628b148600380af3ac498c3caaf24802f4dc2f0b7d` |
| `[3604845,3604848]` | `2.77173587114062923e63` / `4075c9dc4b285373be7ee3960bbbeb1d388cc74a1b738b2e6c52d978220d6c03` | `5.42863455712924795e63` / `3530778d3a426ddf36c266d778ab9f17fd44a52073b8e35dbf4de42a5337e067` |
| `[3604848,3604849]` | `2.77173811926269753e63` / `4328bfa2767c09bf48aed49bef9229ae595abcf923274a94fd7750913f54e8cd` | `5.42863901632752311e63` / `4cc836df60994b1e4fc9e1e0b0f325af39a50ec146ee7749cadedccd8c83cd12` |

The executable additionally freezes the ordered 32-corner digest for every
row. On the final accepted slab, the common stretching lower margin is
`8.98160676939706641e12`, with exact digest
`9d528014045022522a93150fbf641bab184119c0f17b16dd1fb6993941da57a3`.
The high/low lower margins for `(G,H_gamma,P2)` are respectively

```text
high: (9.24973356755827099e35, 2.77173811926269753e63, 9.83162133709353876e27),
low:  (1.81162369512387513e36, 5.42863901632752311e63, 2.10485368187875693e26).
                                                                    (12)
```

## Adjacent stretching-prerequisite barrier

The same primitive enclosure construction is applied to the adjacent slab
`[3604849,3604850]e-12`. At both cutoffs `X`, `P`, `G`, and P2 retain positive
lower enclosures, but the stretching interval straddles zero:

```text
T_lower=-3.88177022395395188e14 < 0 < T_upper,
digest(T_lower)=a9a9f78913c95cd485e761db0132af720cb30c18b4586b12fbf347af5ef4ef21.
                                                                    (13)
```

T is the first failed prerequisite. The B65 vertex lemma assumes `T_->0`
because `d^2H_gamma/dX^2=-2T` must be negative. Therefore H_gamma is not evaluated or certified
on this rejected slab. In particular, B66 does not call
a 32-vertex value beyond the accepted endpoint and does not classify an
`H_gamma` sign there.

The degenerate-in-time primitive box at `s=3.604850e-6` is independently
reconstructed. Again `X`, `P`, `G`, and P2 have positive lower enclosures, while

```text
T_lower=-2.91700267596018812e14 < 0 < T_upper,
digest(T_lower)=b86725b6c2770b4476b48a654faea603cef8e35986e81bb75cfb3459d8e26e0e.
                                                                    (14)
```

Any slab ending at this endpoint under the same coordinatewise polynomial plus
symmetric right-endpoint-radius construction contains that point box. It thus
cannot certify `T_->0`. This is a barrier for the same independent-box method,
not actual stretching negativity, not a claim that only `T` actually fails,
and not horizon optimality. No sub-picosecond optimality is asserted.

## Exact scout provenance

The primary exact scout used 32 forked workers and 128 deterministic tasks. It
recorded 1.6816047667525709 seconds wall time, 45.771750999999995 seconds child
CPU, 232,430 KiB peak tree PSS, and 2,075,268 KiB summed tree RSS. The alternate
replay used 191 tasks. These values describe the recorded scout, not a runtime
guarantee.

Frozen artifact SHA-256 values are

| artifact | SHA-256 |
| --- | --- |
| build script | `b738e0795d19124183e7b04477479adab9de39e8d5f0f696d9b4a461718ebfd6` |
| primary result | `4464159a037c5483b83d5ab0b34e343b492ba89adeeb25db35c72d7ec4dff47a` |
| 191-task replay result | `a5c3217be012e685a882db94c183c050f846c4847c98241883b75221001a3db0` |
| raw window scout result (accepted schedule only) | `5025d18407fd509fd5b3c1d8cf5aaab2d57184aa0643514ea4908167fb6d5ad3` |
| transfer decomposition | `69d99220d24dfcb27f843e8e5380923762a954bf4e5cc5e63b826670dd8438a7` |
| high/low field artifacts | `cb9359719c1506260c3be42d685f998aed854eaaab2a15100db3d9d433ad5dd0`, `11a70c902b61700000c378317a749905545f860b187afe4652b338c0fcd4a0f3` |
| high/low norm artifacts | `8b0daccd4b6fd66126d2ec4a634c4087fd00484784ff839257ffdcd20e39ad51`, `f9f81669fb2e3a2555b4e97270861ae5f0fa0e95fc7e3f5568dafe746614a0d5` |

The locked raw window scout result also contains rejected/point `H_gamma` vertex fields. Those
fields are invalid and unpromoted because `T_->0` fails there; they are not theorem evidence. A
separate boundary helper produced no audit because its strict unequal-length zip failed, so it is
neither cited nor locked as evidence. The theorem executable independently reconstructs the exact
fields, norms, accepted slabs, and endpoint primitive boxes rather than trusting those detached
scout fields.

## Fail-closed certificate and truth boundary

The Pydantic certificate rejects synchronized source, projection, covector,
transfer, primitive, vertex, schedule, endpoint, resource, and nonclaim
forgeries. It reconstructs every mathematical object before accepting it.

B66 proves no actual opposite sign outside its accepted union and no Gamma crossing theorem. It
proves no recurrence theorem and no open-ball theorem. It proves no P1 estimate or critical Morrey control.
It proves no arbitrary-data continuation and no statement beyond the certified slab union. It
proves no singularity or blowup theorem, no global regularity theorem, and no Clay solution.

The fail-closed executable certificate is
[test_b66_affine_flux_two_cutoff_window.py](../tests/test_b66_affine_flux_two_cutoff_window.py).
