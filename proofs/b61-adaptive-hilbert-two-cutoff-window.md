# Adaptive Hilbert two-cutoff window through `331e-9`

## Exact theorem

Fix the B57--B60 datum and normalization

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

B60 certifies both cutoff charts on `[2e-9,1e-7]`. The seven exact rational extension slabs

```text
[100,150]e-9, [150,200]e-9, [200,250]e-9, [250,300]e-9,
[300,325]e-9, [325,330]e-9, [330,331]e-9                 (2)
```

are contiguous and start at the B60 right endpoint. Their gap-free union with the B60 theorem is

```text
[2e-9,331e-9].                                             (3)
```

On every accepted slab and at both cutoffs, `X`, `P`, `T`, `G`, `H_gamma`, and P2 are strictly
positive. Hence `Gamma_q=P G_q/(X^2T)>1` throughout (3). This remains a fixed-center local result.

## Frozen B60 theorem packet

B61 refuses to construct a tail or interval if either committed B60 source changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b60-hilbert-stretching-transfer-window.md` | `ca02b1d62e14f53eada30a24c9715e33ebfdd69e8814b4015ce2fefb0a0cf83d` |
| `tests/test_b60_hilbert_stretching_transfer_window.py` | `5b28fd6d82a9fe758ed475484d89c28994deb606c0987536b93c7524f1f47e62` |

The B60 executable is then reconstructed through its fail-closed Pydantic model. That validates
the 606-mode launch gradient, exact `K_S^2`, strict integer ceiling, B59 theorem packet, and the
transitively sealed B57/B58 data before B61 uses any value.

## Local Hilbert transfer on every slab

For each accepted slab `I=[a,b]`, B61 independently recomputes the quartic state tail at its exact
right endpoint. With the sealed B57 weight-two Wiener row, set

```text
A_0=M_(2,0),
Z(b)=sum_(n=1)^4 M_(2,n)b^n,
Y(b)=Y_4(b),
R(b)=6A_0Z(b)Y(b)+3Z(b)^2Y(b)
     +3(A_0+Z(b))Y(b)^2+Y(b)^3.                           (4)
```

The exact B60 Hilbert estimate gives

```text
epsilon_T(b)
 =L_c^3 (7,099,878,220,263)Y(b)+L_c^6 C_lat R(b).         (5)
```

Only the stretching-transfer entry is replaced. The generic B59 actual-state transfers for
energy `E`, enstrophy `X`, palinstrophy `P`, and cutoff flux `F`, together with every central
degree-five-and-higher remainder, remain unchanged.

At the last accepted endpoint `b=331e-9`, exact reconstruction gives

```text
Y(b)               =2.1920173563548656e-14,
Z(b)               =0.2745503114117417...,
R(b)               =2.583893844008604e-10,
L_c^3 Kbar_S Y(b)  =1.320307365084574e10,
L_c^6 C_lat R(b)   =3.064210945261768e18,
epsilon_T(b)       =3.064210958464841e18.                 (6)
```

The corresponding global stretching-transfer radius would be `3.993382160957198e22`.

## Exact accepted margins

On each slab, exact Horner interval arithmetic evaluates the sealed quartic primitives, adds the
local high-degree and actual-state radii, and reconstructs

```text
G=2TE-FX,       H_gamma=PG-X^2T,       P2=q^2X-P.          (7)
```

The certificate checks all six required lower margins on every slab. On the final accepted slab
`[330,331]e-9`, they are

| cutoff | `X` | `P` | `T` | `G` | `H_gamma` | P2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `17576` | `4.152748493393e19` | `2.996673821949e27` | `2.878271062174e19` | `3.619464749544e32` | `1.024256171752e60` | `9.831821376895e27` |
| `8788` | `4.152748493393e19` | `2.996673821949e27` | `2.878271062174e19` | `8.153003603771e34` | `2.442585453420e62` | `2.104499516259e26` |

All signs and interval endpoints are exact `Fraction` decisions; decimals show scale only.

## Exact rejected boundary

The identical construction is applied to `[331,332]e-9`. At the high cutoff, the required
primitive margins remain positive:

```text
X  >4.152748462351e19,
P  >2.996673787111e27,
T  >2.882304659770e19,
P2 >9.831821315839e27.                                    (8)
```

On this slab, only the high-cutoff `G` and `H_gamma` enclosures fail to retain a positive lower
endpoint:

```text
G       in [-6.868983168810e32, 1.739850326706e35],
H_gamma in [-2.119052862788e60, 5.213266865512e62].        (9)
```

Both intervals straddle zero. This is enclosure insufficiency, not an opposite-sign theorem.
At the low cutoff, every required sign remains positive on the rejected slab, including

```text
G       >8.072715616630e34,
H_gamma >2.418523101334e62.                               (10)
```

The next slab is rejected only because the current high-cutoff product enclosures cease to decide
the signs of `G` and `H_gamma`.

## Truth boundary

B61 proves no `Gamma=1` crossing, no recurrence, no open-ball theorem, no P1 estimate or critical
Morrey control, no arbitrary-data continuation, and no statement beyond the certified slab union.
The rejected extension is not an opposite-sign theorem. There is no singularity or blowup
theorem, no global regularity theorem, and no solution of the Clay problem.

The fail-closed executable certificate is
[test_b61_adaptive_hilbert_two_cutoff_window.py](../tests/test_b61_adaptive_hilbert_two_cutoff_window.py).
