# Hilbert launch-gradient stretching transfer through `s=10^-7`

## Exact theorem

Fix the B57--B59 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

The B59 theorem certifies both cutoff charts on `[2e-9,55e-9]`. A new Hilbert-dual estimate
certifies the single extension slab

```text
[55e-9,1e-7].                                                 (2)
```

The two closed intervals meet at `55e-9`, so their union is the gap-free common window
`[2e-9,1e-7]`. On that union and at both cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 are
strictly positive. Hence `Gamma_q=P G_q/(X^2T)>1` throughout the union. This is a fixed-center
local theorem, not a crossing or neighborhood theorem.

## Frozen sources and launch field

B60 locks the exact B59 proof and executable bytes:

| source | SHA-256 |
| --- | --- |
| `proofs/b59-adaptive-two-cutoff-window.md` | `250dcbcb2fae58052316db13d4234c6fb805375c1148bf8d7cb5d08d6991d2ac` |
| `tests/test_b59_adaptive_two_cutoff_window.py` | `9d523d0e3be40b1ff113b34364d97e816ce61c5779a03bab9d52d2acde2faf9b` |

Loading B59 also validates its sealed B57 diagnostic and B58 proof/executable inputs. Thus the
B57 Taylor fields, Wiener and residual moments, cutoffs, lattice constant, and B59 window are
transitively locked before B60 constructs an interval.

The normalized launch coefficient is reconstructed as `c_0=U_0/L_c`. It has 44 modes and
canonical digest

```text
2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608. (3)
```

## Exact 606-mode stretching gradient

Write

```text
S(v)=<v,B(v,v)>_enstrophy.
```

The existing exact Riesz reconstruction produces the 606-mode stretching gradient `grad S(c_0)`.
Its canonical digest is

```text
1adbab064ffac9242d8dc1347442af6e81db2b61cd2c053ff6cb7fcf60898277. (4)
```

For every mean-zero Hermitian divergence-free error `e`,

```text
DS(c_0)[e]=<grad S(c_0),e>_enstrophy.                       (5)
```

Set

```text
K_S^2=sum_k (|k|^2/(1+|k|^2/L_c^2))^2 |grad S(c_0)_k|^2.  (6)
```

The executable freezes the full exact rational value of (6), reconstructs it from (4), and checks
the strict integer-ceiling bracket

```text
(7,099,878,220,262)^2 < K_S^2 <= (7,099,878,220,263)^2,
K_S=7.099878220262149...e12.                               (7)
```

Applying Cauchy--Schwarz after inserting `(I+Lambda/L_c^2)` gives the Hilbert dual estimate

```text
|DS(c_0)[e]|
 <=K_S ||(I+Lambda/L_c^2)e||_2
 <=7,099,878,220,263 Y.                                   (8)
```

The last inequality follows from the sealed weight-two Wiener tail: componentwise Euclidean norm
is bounded by the box norm and
`1+|k|_2^2/L_c^2 <=(1+|k|_1/L_c)^2`.

The normalization matters. The quartic diagnostic uses `tau(v)=S(v)/L_c`, while the physical
primitive has scale `L_c^4`. Therefore

```text
T(L_c v)=L_c^4 tau(v)=L_c^3 S(v).                          (9)
```

In particular, `T(L_c v)=L_c^3 S(v)` exactly.

Thus the anchored linear physical transfer is `L_c^3 Kbar_S Y`, not a generic cubic expansion
with the full lattice constant.

## Remaining expansion and endpoint tail

At `S=1e-7`, define from the sealed B57 ledger

```text
A_0=M_(2,0),
Z=sum_(n=1)^4 M_(2,n)S^n,
Y=Y_4(S),
R=6A_0ZY+3Z^2Y+3(A_0+Z)Y^2+Y^3.                          (10)
```

The four terms in `R` bound, respectively, the six `c_0Ze`, three `ZZe`, three
`(c_0+Z)ee`, and one `eee` trilinear placements left after removing `DS(c_0)[e]`. The generic
trilinear theorem therefore gives the complete targeted physical radius

```text
epsilon_T^Hilbert=L_c^3 Kbar_S Y+L_c^6 C_lat R.            (11)
```

Exact reconstruction at `S` gives

```text
A_0 =7155.651089645287...,
Z   =0.08294042956843008...,
Y   =5.447348814158992e-17,
R   =1.9397885410555513e-13,

L_c^3 Kbar_S Y =3.281075644163146e7,
L_c^6 C_lat R  =2.300373636780097e15,
epsilon_T^Hilbert=2.300373669590853e15.                   (12)
```

The old global stretching-transfer radius at the same endpoint is
`9.923361500409717e19`. Only its `T` entry is replaced. The sealed generic transfer radii for
`E`, `X`, `P`, and cutoff flux `F` are retained byte-for-byte from the B59 formulas. The central
degree-five-and-higher primitive remainders are also unchanged.

## Two exact extension charts

Fresh Horner interval arithmetic evaluates the sealed quartic primitive polynomials on (2), adds
the unchanged high-degree remainders, adds the four retained generic transfer radii and the new
radius (11), then reconstructs

```text
G=2TE-FX,       H_gamma=PG-X^2T,       P2=q^2X-P.          (13)
```

The exact lower margins on the extension slab are:

| cutoff | `X` | `P` | `T` | `G` | `H_gamma` | P2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `17576` | `4.152755664098e19` | `2.996681870192e27` | `5.306017834722e18` | `1.416284510896e34` | `4.242489272160e61` | `9.831833946754e27` |
| `8788` | `4.152755664098e19` | `2.996681870192e27` | `5.306017834722e18` | `2.769086717079e34` | `8.296407117385e61` | `2.104459079043e26` |

All decisions use exact `Fraction` comparisons. The displayed decimals show scale only. The
cutoff-flux upper bounds are also negative, `-3.409505889025e14` and `-6.667152473918e14`, but
that sign is not needed as a separate theorem hypothesis after the exact products in (13) close.

## Truth boundary

B60 proves no `Gamma=1` crossing, no recurrence, no open-ball theorem, no P1 estimate or critical
Morrey control, no arbitrary-data continuation, and no statement beyond the certified slab union.
It proves no singularity or blowup theorem, no global regularity theorem, and no solution of the
Clay problem.

The fail-closed executable certificate is
[test_b60_hilbert_stretching_transfer_window.py](../tests/test_b60_hilbert_stretching_transfer_window.py).
