# Vertex `H_gamma` two-cutoff window through `2.158305e-6`

## Exact theorem

Fix the B57--B64 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

B64 certifies both cutoff charts on `[2e-9,2.158282e-6]`. B65 retains its exact primitive
enclosures and replaces only the dependency-losing interval evaluation of

```text
H_gamma(E,X,P,T,F)=2EPT-PFX-X^2T.                            (2)
```

The four exact contiguous extension slabs are

```text
[2158282,2158298]e-12, [2158298,2158303]e-12,
[2158303,2158304]e-12, [2158304,2158305]e-12.               (3)
```

Their first endpoint equals the B64 endpoint. On every slab in (3), and at both cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 have strictly positive lower enclosures. The gap-free common window is therefore

```text
[2e-9,2.158305e-6].                                         (4)
```

Since `X`, `T`, and `H_gamma=P G-X^2T` are positive, `Gamma_q=P G_q/(X^2T)>1` throughout (4).
This is a fixed-datum local certificate, not a crossing, recurrence, neighborhood, or
continuation theorem.

## Frozen B64 source

B65 refuses to construct a certificate if either sealed B64 artifact changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b64-quadratic-stretching-two-cutoff-window.md` | `430798fe306e78ca59e0294bfcf6afffbfa124fbe744710a46473292e72e3265` |
| `tests/test_b64_quadratic_stretching_two_cutoff_window.py` | `d8e5c21d0bc4a04747c6e36a9bf8188ba8242a2661b8e0f3b18218226054180a` |

The executable reconstructs the complete B64 Pydantic certificate before using its primitive
boxes. B64's transitive B57--B63 source locks and exact quadratic stretching transfer therefore
remain active.

## The positive-stretching vertex lemma

Let

```text
B=[E_-,E_+]x[X_-,X_+]x[P_-,P_+]x[T_-,T_+]x[F_-,F_+],
T_->0.                                                       (5)
```

For fixed `E,P,T,F`,

```text
d^2 H_gamma/dX^2=-2T<0.                                     (6)
```

Thus the minimum in `X` occurs at `X_-` or `X_+`. After choosing that endpoint, (2) is affine
separately in each of `E`, `P`, `T`, and `F`. Minimizing one coordinate at a time sends each to
an endpoint. Consequently

```text
min_B H_gamma = min {H_gamma(v): v is one of the 32 vertices of B}. (7)
```

This argument needs the positive stretching floor already certified by B64. It is not an
independence claim about the five actual observables. It computes the exact minimum over their
outer product box, so a positive result is a valid lower enclosure even though the box contains
combinations that no solution state need attain.

## Exact vertex reconstruction

The executable orders coordinates as `(E,X,P,T,F)` and vertices lexicographically over
`{0,1}^5`, with `0` selecting the lower endpoint. It reconstructs every one of the 32 exact
`Fraction` values on every chart and slab. The digest is SHA-256 of the ordered semicolon-joined
`numerator/denominator` list; the minimum digest is SHA-256 of its exact
`numerator/denominator`.

| slab (`e-12`) | cutoff | minimizing vertex | minimum | minimum digest | 32-corner digest |
| --- | --- | --- | ---: | --- | --- |
| `[2158282,2158298]` | high | `(0,1,0,0,1)` | `1.6405849312602851e58` | `f3e2af6956c3c80a85ec66a2b9b1c034408965f6a4027a62be467d113214240c` | `ff84d7e749180f07745cc44b7c5ce78def9ffb95696bce5fc389cf8385da698d` |
| `[2158282,2158298]` | low | `(0,0,0,0,1)` | `1.5907726103104014e63` | `14d0e1cb594c79559c7a62d9c0c1a612e16830f249f2cd95c607dc79f1dd24ed` | `6bcbfe7f623ff21d409e869b3f78c5360b0ab311f7f275aab902eb10a3db403b` |
| `[2158298,2158303]` | high | `(0,1,0,0,1)` | `4.9202650734809160e57` | `9035d3ac8360451a16a1170e7d30c61f7e4168d24bde17487e7bdd7cf752052b` | `8d9ee43db381a0a101a6ef7788fbd6187384d1ac0cf8c0f7b91c827bad09e802` |
| `[2158298,2158303]` | low | `(0,0,0,0,1)` | `1.5907729173408724e63` | `4f6a13b287f577d684210822d1b98f359fe2d2e90963a461901e66d6b849dcdc` | `a22a09bc8dec74ebb239400dda442b9f5ac0c820fc7acd6d4308bb82d3b28afc` |
| `[2158303,2158304]` | high | `(0,1,0,0,1)` | `4.0326030722637676e57` | `aecbb1a4ffb493fe0d6145867ef05beb3186260fb67f282bde07d31666aa6699` | `185541317b7943bafb64aa68023706315c9a8fb5dae6ec3d3762301f422bc2ae` |
| `[2158303,2158304]` | low | `(0,0,0,0,1)` | `1.5907757148849228e63` | `39977ca0e37c34aa68b9dac551973b1738011f50cb0a19248596137de1fff071` | `0391b999afa6b5a4d21c1f3c7cf76a1dda580f9f4a9c08eb92bfa22f291486f3` |
| `[2158304,2158305]` | high | `(0,1,0,0,1)` | `1.2731187169003182e55` | `c71a8c3be1eee7b931b0e1c35fd4de28f8e8c3e7f52ac2c0fcc932dc7679a5f3` | `f2588c152c951052536190266cd7d6990d153c74565de9a3e72bc04a32c352d4` |
| `[2158304,2158305]` | low | `(0,0,0,0,1)` | `1.5907724320344004e63` | `52f92a7a92098e652850c0059ea18e6784eb7c1bc290fa23390b6063d865462f` | `31a46afd8906eafa2cafa824b510e040c9eef26a5a96864ebae5d6a28bdf3fc3` |

All displayed decimals are summaries. Every comparison and every digest uses exact `Fraction`
arithmetic.

## Retained B64 gates

For each slab, B65 reconstructs the B64 primitive intervals with the slab's right-endpoint tail,
its quadratic stretching transfer, cutoff-specific Hilbert flux transfer, and unchanged generic
`E`, `X`, and `P` transfers. It then retains the exact B64 evaluations

```text
G_q=2TE-F_qX,                  P2_q=q^2X-P.                 (8)
```

The final accepted slab has the following lower margins:

| cutoff | `X` | `P` | `T` | `G` | vertex `H_gamma` | P2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `17576` | `4.152691770685e19` | `2.996610221076e27` | `1.822786372000e20` | `1.049016937271e32` | `1.273118716900e55` | `9.831709787130e27` |
| `8788` | `4.152691770685e19` | `2.996610221076e27` | `1.822786372000e20` | `5.309622044270e35` | `1.590772432034e63` | `2.104697809053e26` |

No quotient interval is formed near a zero denominator.

## Exact adjacent rejection

The same construction is applied to the adjacent slab `[2.158305,2.158306]e-6`. At both
cutoffs, `X`, `P`, `T`, `G`, and P2 retain positive lower enclosures. The low-cutoff vertex
minimum remains positive:

```text
H_gamma,low,box-min = 1.5907691491723991e63,
digest = 0d514715533d3569e511a78d3cf7c64c43747785c2c14daa74f2778b7fc968c5. (9)
```

Only the high-cutoff `H_gamma` box lower enclosure fails. The high-cutoff box minimum is negative:

```text
H_gamma,high,box-min = -4.0071521764940098e57,
digest = de4c01500bb33d88abc6943b14bb2bbbc4295a68fa461e586b6dc544cd29080e. (10)
```

At least one other high-cutoff vertex is positive. Equation (10) is therefore box-enclosure insufficiency, not an actual-state sign theorem. The independently varied primitive vertex need
not be attained by the Navier--Stokes trajectory. B65 excludes the rejected slab and makes no
actual-trajectory sign claim at its right endpoint.

The degenerate primitive box at the right endpoint is also reconstructed exactly. Its high-cutoff
minimum and ordered-corner digest are

```text
H_gamma,high,point-box-min = -3.2241025752138036e57,
minimum digest = 5931cbca79f2cedc70cbcd6cf065f94027405e4536a84fcee2e9fa8703e06bb0,
corner digest  = a57a345cd6574cfc380cc7bfbadfdb930a233909a1d33046fb6c2e108bdc54e0. (11)
```

For the B64/B65 enclosure method, a slab ending at `H` takes the coordinatewise polynomial range
over that slab and adds the same symmetric right-endpoint high and transfer radii. It therefore
contains the degenerate `H` primitive box coordinate by coordinate. Hence any same-method slab ending at this endpoint also has a nonpositive vertex lower enclosure. This is an
independent-box certificate barrier only, not actual-state negativity or horizon optimality.

## Dominant flux-radius decomposition

At the rejected right endpoint, `H=2.158306e-6`, the high-cutoff physical flux error is reconstructed
as

```text
L_c^3 Kbar_F Y              = 2.0499082786433585e7,
L_c^4 C_lat R_0             = 1.3579909176037228e16,
central high-degree radius  = 1.3360914220449299e12,
total flux radius           = 1.3581245287958356e16.       (12)
```

The nonlinear remainder satisfies

```text
R_0                         = 2.2109197449529987e-5,
6 A_0 Z Y                   = 2.2106430726365102e-5,
R_0-6 A_0 Z Y               = 2.7667231648863599e-9.       (13)
```

With the exact box bound `sup|PX|=1.2443998606177729e47`, the corresponding flux contribution to
the `H_gamma` radius is `1.6900499743351164e63`. This flux-radius decomposition identifies the
dominant term in the current enclosure. It does not prove that improving only that term is
necessary, sufficient, or horizon-optimal.

## Fail-closed certificate

The Pydantic certificate reconstructs and checks:

- both B64 source hashes and the complete transitive B64 certificate;
- the vertex lemma statement and positive `T` floor on every slab;
- all primitive intervals, all 32 ordered corner values, minima, minimizers, and digests;
- the four-slab schedule, gap-free B64 join, common window, and both chart cutoffs;
- the retained `X`, `P`, `T`, `G`, and P2 signs;
- the adjacent high-box-only rejection and exact flux-radius components;
- the theorem's nonclaims.

Synchronized source, primitive, vertex, schedule, rejection, and scope forgeries are rejected.

## Truth boundary

B65 proves no actual negative `H_gamma`, no `Gamma=1` crossing, no recurrence, no open-ball theorem,
no P1 estimate or critical Morrey control, no arbitrary-data continuation, and no statement beyond
the certified slab union. It makes no optimal-horizon or sub-picosecond optimality claim. There is
no singularity or blowup theorem, no global regularity theorem, and no solution of the Clay problem.
