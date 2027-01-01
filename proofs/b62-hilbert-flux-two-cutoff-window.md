# Hilbert flux two-cutoff window through `527.775e-9`

## Exact theorem

Fix the B57--B61 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

B61 certifies both cutoff charts on `[2e-9,331e-9]`. B62 constructs exact cutoff-specific Hilbert
flux transfers and closes the eight contiguous extension slabs

```text
[331000,473734]e-12, [473734,518403]e-12,
[518403,526209]e-12, [526209,527515]e-12,
[527515,527732]e-12, [527732,527768]e-12,
[527768,527774]e-12, [527774,527775]e-12.                 (2)
```

Their gap-free union with B61 is

```text
[2e-9,527.775e-9].                                           (3)
```

On every accepted slab and at both cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 are strictly
positive. Consequently `Gamma_q=P G_q/(X^2T)>1` throughout (3). This is a fixed-datum local
certificate.

## Frozen B61 theorem packet

B62 refuses to construct a gradient, tail, or interval if either committed B61 source changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b61-adaptive-hilbert-two-cutoff-window.md` | `b8adf55ed02008bcf716f7cbae4cf918e1e5503542790a2fb2a73990caeada43` |
| `tests/test_b61_adaptive_hilbert_two_cutoff_window.py` | `e6f384181e4173b086f08483107176494e4463977fa3b83835824a35dabf90e0` |

The B61 Pydantic certificate is reconstructed before B62 uses any transitive B57--B60 value.

## Exact cutoff-flux Riesz gradients

The sharp projector uses the equality convention

```text
P_q v(k)=v(k) when |k|^2<=q^2, and P_q v(k)=0 otherwise.     (4)
```

Set

```text
Phi_q(v)=<P_qv,P_qN(v)>_L2.                                 (5)
```

Since `P_q` is an orthogonal projector, its exact derivative at the normalized center `c_0` is

```text
D Phi_q(c_0)[h]
 =<P_qh,P_qN(c_0)>+<P_qc_0,P_q DN(c_0)[h]>.                 (6)
```

The executable enumerates all 1,852 real Hermitian divergence-free tangent directions on the
complete support `supp(c_0) union (supp(c_0)+supp(c_0))`. It reconstructs the `L2` Riesz gradient
`g_q`, checks (6) on every direction, and checks the independent outside-support witness at mode
`(1,2,4)`, where both the derivative and gradient pairing vanish.

After inserting the tail weight, define

```text
gtilde_q(k)=L_c^2/(L_c^2+|k|^2) g_q(k),
K_F,q^2=||gtilde_q||_2^2.                                  (7)
```

The full exact rational values frozen and reconstructed by the executable are

```text
K_F,17576^2=
5871200129370040043106017410729480876984405583108841935309258333944880376419119063404914445290521899315642567967635205339325981779068805375917143389256551679528413822874609890356015657853499167896821776306223782816337135596416729377342820065479444964814435673570515962860389769683497991870381038653406350664
/
8310048584684104240394654366603198387334549471295169975485120175827529022123673018823385286868584584861774474295477587641914350089815490877499316748675036598673768250762996799530620591772109374059360681190076034809616118323064655809312491130291926125541012363205797270614042420919726947014892515,

K_F,8788^2=
1178368395343540641391435153384388559117510887354153657480708252376883178669416253531636802332869745494315096788454057855797527018593328207262729638373644023966790200238233754869273550972542395952117749560044964311502318893844846052408659104732419015352786530705387252444836969954111134785264075590031179807156
/
42409929004645157146642159213047382556850712050866131446894234586937409344593541036273842710718967015249789936579306070246553140069909201233862909930074230307680345580930370766524072543984850240902113173589877841142083203507837681226819281525052958482712586648084808099519465514696370071697806625.
                                                                    (8)
```

The exact support and ceiling ledger is

| cutoff | support | gradient SHA-256 | strict ceiling |
| --- | ---: | --- | ---: |
| `17576` | `204` | `e9aca3b4d8f82efdf8b6fe656c4ca469192cca7c05b3de1c19a019077b917df4` | `840547` |
| `8788` | `224` | `cc83c93d4f5d9fe27f3b3011c38834301cdc2a1bdb62338f57eda91ad4040f49` | `5271167` |

Thus `(Kbar_F,q-1)^2<K_F,q^2<=Kbar_F,q^2` for both rows. No gradient mode lies on
`|k|^2=q^2`; both equality-shell counts are exactly zero. A separate synthetic equality-shell
field verifies the sharp equality convention (4), so that zero count does not silently replace
`<=` by `<`.

## Cutoff-specific physical flux transfer

For any slab right endpoint `b`, use the B61 quantities

```text
A_0=M_(2,0),
Z(b)=sum_(n=1)^4 M_(2,n)b^n,
Y(b)=Y_4(b),
R(b)=6A_0Z(b)Y(b)+3Z(b)^2Y(b)
     +3(A_0+Z(b))Y(b)^2+Y(b)^3.                            (9)
```

The `6,3,3,1` terms account for every trilinear placement remaining after removing
`D Phi_q(c_0)[e]`. Since physical flux has scale `L_c^4` while the normalized derivative contributes
one inverse dilation, the complete cutoff-specific radius is

```text
epsilon_F,q(b)
 =L_c^3 Kbar_F,q Y(b)+L_c^4 C_lat R(b).                   (10)
```

At `b=4e-7`, exact Fraction comparisons give, for each cutoff,

```text
10000 epsilon_F,q(b) < epsilon_F,generic(b)
                     < 11000 epsilon_F,q(b),              (11)
```

and `epsilon_F,17576(b)<epsilon_F,8788(b)`. These are exact inequalities, not rounded numerical
root claims.

Only the flux-transfer entry is replaced cutoff by cutoff. B61's targeted stretching radius is
retained exactly, as are the generic B59 transfers for energy `E`, enstrophy `X`, and palinstrophy
`P`, plus every central high-degree remainder.

## Accepted margins and exact rejected boundary

Fresh exact Horner interval arithmetic is applied independently on every slab in (2). On the last
accepted slab `[527.774,527.775]e-9`, the common lower stretching margin is
`1.215929608331e13`; the high- and low-cutoff `G`, `H_gamma`, and P2 lower margins are respectively
of orders `(1.378031643773e35,4.127745108452e62,9.831809396698e27)` and
`(2.676179472035e35,8.017861824368e62,2.104521235041e26)`. These decimals show scale only; every
decision uses exact `Fraction` endpoints.

The identical construction is applied to `[527.775,527.776]e-9`. At both cutoffs, `X`, `P`, `G`,
`H_gamma`, and P2 retain positive lower enclosures, while only `T` loses a positive lower enclosure:

```text
T_lower=-4.732235703438e14 < 0 < T_upper.                  (12)
```

This is enclosure insufficiency, not an opposite-sign theorem. It does not prove that actual
stretching is nonpositive anywhere, and the endpoint is not promoted into the certified union.

## Truth boundary

B62 proves no `Gamma=1` crossing, no recurrence, no open-ball theorem, no P1 estimate or critical
Morrey control, no arbitrary-data continuation, and no statement beyond the certified slab union.
The rejected extension is not an opposite-sign theorem. There is no singularity or blowup theorem,
no global regularity theorem, and no solution of the Clay problem.

The fail-closed executable certificate is
[test_b62_hilbert_flux_two_cutoff_window.py](../tests/test_b62_hilbert_flux_two_cutoff_window.py).
