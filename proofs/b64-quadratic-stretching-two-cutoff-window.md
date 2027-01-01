# Quadratic stretching two-cutoff window through `2.158282e-6`

## Exact theorem

Fix the B57--B63 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

B63 certifies both cutoff charts on `[2e-9,2.147184e-6]`. B64 extracts the full quadratic
coefficient of the stretching derivative and closes the eight exact contiguous extension slabs

```text
[2147184,2155076]e-12, [2155076,2157356]e-12,
[2157356,2158014]e-12, [2158014,2158205]e-12,
[2158205,2158260]e-12, [2158260,2158276]e-12,
[2158276,2158281]e-12, [2158281,2158282]e-12.              (2)
```

The first slab begins exactly where B63 ends. Their gap-free union is

```text
[2e-9,2.158282e-6].                                          (3)
```

On every accepted slab and at both cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 are strictly
positive. Therefore `Gamma_q=P G_q/(X^2T)>1` throughout (3). This is a fixed-datum local
certificate, not a crossing, recurrence, neighborhood, or continuation theorem.

## Frozen B63 and B57 sources

B64 refuses to construct a field, transfer, or interval if the committed B63 theorem packet or
the B57 coefficient generator changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b63-affine-stretching-two-cutoff-window.md` | `3ae3ca456b62e1e4f05c1a9fbb57d1ef18c0ab7f0446e55cf8a6634b90241b72` |
| `tests/test_b63_affine_stretching_two_cutoff_window.py` | `9c391384890758bae49a419e0eed5da63f46723a733db41f57102b87847b9203` |
| `tests/b57_two_scale_p4_generator.py` | `edbfd33ccf3dfa48ae5c52c65aabac87886058c19617fe6017e53bdd00a4a2a7` |

The B63 Pydantic certificate is reconstructed before use. Its transitive B62, B57 diagnostic, and
B57 tail locks remain enforced. Independently, B64 reconstructs the first three normalized Taylor
coefficients

```text
c_0=U_0/L_c,       c_1=U'_0/L_c^3,       c_2=U''_0/(2L_c^5).  (4)
```

Their exact support/digest pairs are

```text
c_0:    44 modes, 2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608,
c_1:   658 modes, d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df,
c_2: 7,478 modes, 1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555.
                                                                    (5)
```

Every digest must also equal the corresponding entry in the sealed B57 tail certificate.

## Exact quadratic direct L2 covector

Let

```text
Q(a,b)=P(a cross curl(b)),
C(a,b,c)=<a,Q(b,c)>_enstrophy,
S(v)=C(v,v,v).                                               (6)
```

For the quartic center `p_4(s)=c_0+s c_1+s^2c_2+s^3c_3+s^4c_4`, the coefficient of `s^2` in
`DS(p_4(s))[e]` is

```text
g_2[e]=D^2S(c_0)[c_2,e]+DS(c_1)[e].                         (7)
```

The first summand contains the six trilinear placements of `c_0,c_2,e`; the second contains the
three placements of `c_1,c_1,e`. Thus (7) includes both order-two mechanisms and no higher-order
term.

The executable derives every Fourier coefficient directly rather than calling the stock Hessian
once per tangent direction. Put `J_pu=i p cross u`, `k=p+q`, `u=(c_0)_p`, and `v=(c_2)_q`.
After moving the three enstrophy Laplacians onto the test coefficient and collecting the six mixed
placements, the unprojected pair contribution to the direct L2 covector is

```text
C_02(p,q)
 =(|k|^2-|q|^2)[v cross J_pu]
 +(|k|^2-|p|^2)[u cross J_qv]
 +(|p|^2-|q|^2)J_k[u cross v].                             (8)
```

For the `c_1,c_1` term, each unordered off-diagonal pair uses the same formula with the two `c_1`
coefficients. A diagonal pair contributes

```text
3|p|^2[(c_1)_p cross J_p(c_1)_p] at k=2p.                  (9)
```

Each nonzero output is finally projected by `P_k`. Equations (8)--(9) are the direct L2 covector:
there is no division by `|k|^2`, no inverse Laplacian, and no extra `1/L_c` factor. The projector
is self-adjoint and every admissible test field is transverse, so the projected coefficient has
the same pairing with every admissible `e`.

The exact interaction inventory is

```text
44*7478=329032 mixed pairs,
658*659/2=216811 unordered self pairs,
373 zero-output pair records.                              (10)
```

The possible nonzero support `supp(c_0)+supp(c_2)` contains
`supp(c_1)+supp(c_1)` exactly. After removing zero it has 39,855 representative modes, hence
`4*39855=159420` real transverse directions. The construction visits every pair in this complete
envelope. It separately sums all 373 zero-output records and proves that their vector total is
exactly zero before discarding `k=0`. It then Hermitian-completes the representative half-space and
checks every final coefficient is transverse.

After exact cancellations, the result has 76,722 signed nonzero modes and canonical digest

```text
091cc687022fdcb49773e4ed8427cf834006596596cb55382ab933dbb27a2f07. (11)
```

Thus the field is the complete real, mean-zero, Hermitian, divergence-free Riesz representation
of (7), not a sampled approximation.

## Independent implementation checks

The theorem does not infer correctness from digest agreement alone.

- On an independent small exact witness, the complete analytic covector equals
  `Lambda[D stretching_gradient(c_0)[c_2]+stretching_gradient(c_1)]` coefficient by coefficient.
  Its support is 106 and its digest is
  `9ba3f93d26993b48a2c1a9ea564a702f0ea21b7dda428268c1af3f5847e66897`.
- A 191-task second partition reproduces all 76,722 coefficients and (11) exactly; it differs from
  the primary 128-task partition.
- At 24 large-field directions drawn from six edge and interior modes, the optimized lookup, the
  stock convolution action, and the final L2 pairing agree exactly. Their action digest is
  `e35e7ce604b0d352005ba5f19e66cc322bd996e88cd400e8515d7433a2c88a41`.
- One of those directions is also checked against the literal uncached stock Hessian plus gradient
  call.

These comparisons are regression checks on (8)--(9). Completeness follows from the exhaustive pair
inventory and support argument, not from the 24 samples.

## Exact Hilbert dual constant and scale

Because (11) is a direct L2 covector, insert the B57 tail weight once:

```text
gtilde_2(k)=L_c^2/(L_c^2+|k|^2) g_2(k),
K_2^2=||gtilde_2||_2^2.                                    (12)
```

The executable reconstructs the full exact rational. Its numerator has 416,602 bits and SHA-256

```text
d5ab9d85aa983212f0ad99050a6f81790a3db921e227107324bf81c94fcf427d,
```

while its denominator has 416,482 bits and SHA-256

```text
065ed55d311463c3e1ade570157c53e5923636215cc8552cb385854e702763ac.
```

The canonical `numerator/denominator` SHA-256 is

```text
055c1a55fb3a8a4b23b35f8fbf05fb6d8ef80bdd53921701967afcbbc51f468c. (13)
```

Exact integer arithmetic verifies the strict bracket

```text
(1,204,482,949,799,544,752)^2 < K_2^2
                              <(1,204,482,949,799,544,753)^2. (14)
```

Therefore, for every admissible tail `e`,

```text
|g_2[e]|
 <=K_2 ||(I+Lambda/L_c^2)e||_2
 <1,204,482,949,799,544,753 Y.                             (15)
```

The executable also checks (15) exactly on all 24 large-field reference directions. The last step
uses the sealed weight-two Wiener tail comparison already used by B60 and B63.

## Refined stretching transfer

At a slab right endpoint `H`, write

```text
z_1(H)=M_(2,1)H,
Z_ge2(H)=sum_(n=2)^4 M_(2,n)H^n,
Z_ge3(H)=sum_(n=3)^4 M_(2,n)H^n,
Z(H)=z_1(H)+Z_ge2(H),
A_0=M_(2,0),                    ||e(H)||_(Wiener,2)<=Y(H). (16)
```

Extract `DS(c_0)[e]`, `H D^2S(c_0)[c_1,e]`, and `H^2g_2[e]` exactly. The omitted linear-tail
placements are the six `c_0,z_ge3,e` placements and the quadratic-center terms remaining after
the extracted `z_1,z_1,e` coefficient. The full remainder is

```text
R_2(H)=6A_0 Z_ge3(H)Y(H)
      +6z_1(H)Z_ge2(H)Y(H)+3Z_ge2(H)^2Y(H)
      +3(A_0+Z(H))Y(H)^2+Y(H)^3.                           (17)
```

The identity

```text
3[Z(H)^2-z_1(H)^2]Y(H)
 =6z_1(H)Z_ge2(H)Y(H)+3Z_ge2(H)^2Y(H)                     (18)
```

shows explicitly that no unextracted quadratic-center placement was dropped.

With the B60 and B63 ceilings

```text
Kbar_0=7,099,878,220,263,
Kbar_1=2,399,724,417,342,327,
Kbar_2=1,204,482,949,799,544,753,
```

and the physical scaling `T(L_cv)=L_c^3S(v)`, the targeted radius is

```text
epsilon_T^(2)(H)
 =L_c^3(Kbar_0+H Kbar_1+H^2Kbar_2)Y(H)
  +L_c^6 C_lat R_2(H).                                    (19)
```

There is no hidden `L_c` in (8): all physical scaling appears in (19). At the final accepted
endpoint `H=2.158282e-6`, exact reconstruction gives

```text
Y(H)                       =2.8745342030518897e-10,
z_1(H)                     =1.7900390010588199,
Z_ge2(H)                   =1.0663021063368591e-3,
Z_ge3(H)                   =9.978546952632446e-7,
R_2(H)                     =1.5609789377401141e-11,
linear quadratic radius    =1.7326688923706878e14,
nonlinear remainder radius =1.8511475451815885e17,
epsilon_T^(2)(H)           =1.8528802140739590e17.         (20)
```

All displayed decimals are derived summaries; every gate uses exact `Fraction` arithmetic.

Only B63's stretching-transfer entry is replaced. B62's cutoff-specific Hilbert flux transfers
remain unchanged through B63: their integer ceilings are 840,547 at the high cutoff and 5,271,167
at the low cutoff. The generic `E`, `X`, and `P` transfers and every central high-degree remainder
also remain unchanged.

## Old boundary improvement and accepted margins

On B63's rejected slab `[2.147184,2.147185]e-6`, the old affine stretching transfer is
`1.8204904481026779e20` and its exact `T` lower enclosure is negative, with displayed value
`-2.297016808389e13`. The quadratic transfer is `1.7768206716997053e17`, and fresh exact interval
reconstruction gives

```text
T_lower,new=1.8187133977292974e20                           (21)
```

for both charts. Hence the first B64 slab absorbs the exact B63 obstruction; it is not an endpoint
relabeling.

Fresh Horner interval arithmetic is then applied separately on every slab in (2), always using
that slab's right-endpoint tail. On the final accepted slab `[2.158281,2.158282]e-6`, the exact
lower margins have the following displayed scales:

| cutoff | `X` | `P` | `T` | `G` | `H_gamma` | P2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `17576` | `4.152691771399e19` | `2.996610221875e27` | `1.822778091294e20` | `1.357541284811e32` | `2.862182317425e57` | `9.831709788536e27` |
| `8788` | `4.152691771399e19` | `2.996610221875e27` | `1.822778091294e20` | `5.309873998311e35` | `1.590758329994e63` | `2.104697806568e26` |

The products are reconstructed as

```text
G_q=2TE-F_qX,       H_gamma,q=PG_q-X^2T,       P2_q=q^2X-P. (22)
```

Because `X`, `T`, and `H_gamma,q` have positive lower enclosures, (22) gives
`Gamma_q=P G_q/(X^2T)>1` without forming a quotient interval near a zero denominator.

## Exact rejected boundary

The identical construction is applied to the adjacent slab `[2.158282,2.158283]e-6`. At the high
cutoff, `X`, `P`, `T`, `G`, and P2 retain positive lower enclosures. Every required low-cutoff
lower enclosure also remains positive. Only the high-cutoff `H_gamma` loses a positive lower:

```text
H_gamma,high,lower=-1.1576455840670289e57,
H_gamma,high,upper= 3.3800856400449854e63.                  (23)
```

In particular, the high-cutoff `T` lower margin remains `1.8227784513372675e20`, and the
low-cutoff `H_gamma` lower margin remains `1.5907550471875983e63`. The interval in (23) straddles
zero. This is enclosure insufficiency, not an opposite-sign theorem; it does not prove that the
actual `H_gamma` is nonpositive.

The rejection is the first failure on this exact one-picosecond schedule.
B64 makes no sub-picosecond optimality claim and does not include the rejected endpoint in (3).

## Truth boundary

B64 proves no `Gamma=1` crossing, no recurrence, no open-ball theorem, no P1 estimate or critical
Morrey control, no arbitrary-data continuation, and no statement beyond the certified slab union.
The rejected extension is not an opposite-sign theorem. There is no singularity or blowup theorem,
no global regularity theorem, and no solution of the Clay problem.

The fail-closed executable certificate is
[test_b64_quadratic_stretching_two_cutoff_window.py](../tests/test_b64_quadratic_stretching_two_cutoff_window.py).
