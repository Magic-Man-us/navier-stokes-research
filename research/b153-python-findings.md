# B153 Python findings: exact launch loss and heat-corrector boundary

Date: 2026-08-30
Status: proven
Scope: exact executable findings at the B152-to-B153 boundary; no complete
time-resolved tube or Navier--Stokes regularity conclusion

## TDD record

The initial importable module exposed the intended public builder but raised
`NotImplementedError`. The focused command

```text
uv run pytest -q tests/test_b153_jet_closed_heat_corrector_boundary.py
```

reached that builder and produced one expected RED failure in 0.19 seconds.
No implementation arithmetic was present at that point.

## Exact 66-mode omitted forcing

The sealed B56 launch and complete B144 ordered convolution reconstruct 622
nonzero rows in `Q(U0,U0)`. Eight lie in `F66`; 614 are omitted. The exact
locks are:

| object | exact result |
| --- | --- |
| `F66` count | `66` |
| `F66` support digest | `247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4` |
| omitted field digest | `05e9cb8800ba025b2114eae349372d78de54a91122409db9043397ad24495353` |
| omitted support digest | `ae19ce7ce435ab8c808cc3a0faab66f0cbf09854064e07e67df861388ecb5e38` |
| omitted rate digest | `1559bc7d0f7f4143579038366dfac9060bfb49d02c5d04826e18a7a16bf0c9b9` |
| omitted rate range | `15223013..2431226564` |
| `G_H(U0)^2` digest | `6f9ab899a63ac8cc72636ea950e82acf9e6bb20514ef5391b09cea9f0c0f667e` |
| `L_H(U0)^2` digest | `0a406a74e9c1cd458bd711be3f5e305cb23172c6f44a4f3563ad45d3a396857e` |

Exact cross-multiplication proves

```text
6679367744153563000000 < G_H(U0)^2 < 6679367744153565000000

675228896278032300000000000000
< L_H(U0)^2
< 675228896278032500000000000000.
```

The exact frozen-horizon product, ratio, and margin digests are respectively

```text
fee6e0c02ae698859649b2fa5d917e6bae527124caffbf73fcbcdfd7556aaab5
21869e1c1859466605707b801b066f13fc280b8857d59a8d3a4d23d83934f6a4
a4e841eb9ae84456bfb0d350673b92d055c750513a5de6c46ad02dafa5e7a5fb
```

and prove `T4*G_H(U0)^2 > 3500*868277^2`.

This does not lower-bound the time integral of the forcing. The launch value
is a measure-zero point and may decay. The exact conclusion is instead the
time-order mismatch: the real tail has `eta(0)=eta'(0)=0` and begins at
`O(t^2)`, while the direct Young comparison begins at `O(t)`. The certificate
therefore gives this diagnostic no tube truth effect.

## Exact jet-closed supports

The nested and chain-augmented supports reconstruct as follows:

| support | count | digest |
| --- | ---: | --- |
| `F1` | 658 | `81457186c74cf927d150a41db8fa6ee09f415952eeac07ecd2abf499eef735cb` |
| `F2` | 7,478 | `fcb5f77d7940cfe90c95f54867371daaab98cb348497d53b00a3c26023f3346c` |
| `F3` | 58,142 | `87005d160c7d7cccae3bf5044a30a8614ec0b18281a48bfabf14fd19777a12cd` |
| `F1+` | 680 | `34f1596bd70c1fb6ce734268acdbab6a2fb6bdaba0611875264c10bccff076ce` |
| `F2+` | 7,490 | `c8588d0dda668553a36e4d79559f228edd79bd42d49781281d5729f863e64264` |
| `F3+` | 58,146 | `0516c7dbde9b5d0c9d6ec6b322ecfabeb4d1e8cd79ddb78f9f1c9b7617955668` |

The chain overlaps are `0`, `10`, and `18`. The pure and augmented first-tail
counts are `6820/6810` for `J2` and `50664/50656` for `J3`. The replay does not
claim an `F3` first-tail count because that requires a new complete `J4`
census.

## Delayed launch onset and the center seam

The executable formulas reconstruct the depth pattern

```text
m       0  1  2  3
forcing 0  1  2  3
h       1  2  3  4
eta     2  4  6  8
Young   1  3  5  7.
```

At each depth the pointwise Young-square comparison loses one time power.
Because the projector contains `J0,...,Jm`, the launch derivatives of
`Q(P_m u,P_m u)` agree with those of `Q(u,u)` through the first omitted order.
That is a launch identity only. Equality on a positive interval and a
directed Taylor remainder through `T4` both remain false.

## BV amplitude theorem

For a Leray--Hopf strong-energy representative, subtracting the absolutely
continuous finite-mode energy identity from the total energy inequality gives
a measure inequality for the BV tail energy. The singular part is
nonpositive. Applying the BV chain rule to
`sqrt(eta+epsilon^2)` and taking `epsilon` down to zero yields

```text
Dr <= [C_P(z)_+ r + F_P(z)] dt.
```

Here the `C_P` supremum is only over real Hermitian transverse unit vectors in
the tail space. The Duhamel inequality retains `r=O(t^(m+1))` when
`F_P(z(t))<=K_m(t)t^m` and `K_m` is locally bounded. B153 proves the theorem,
not the required directed `C_P` and `F_P` tube bounds.

## Exact 6,810-row heat corrector

For `P=P_(F1+)`, the first omitted jet has:

| object | exact result |
| --- | --- |
| row count | `6810` |
| field digest | `073bb6831b113c36a1158fc48a6ff2857e82282dc9010ae438adfde0bc52afef` |
| support digest | `460d009766c60d6e5e82d6b8dd999384e5200f4b25bebef8178ac8529e80b977` |
| mode-rate digest | `c1821e43f5dc741106edab732cd05c7c7758e8ed6afc3c2bb3b19765ccf90d97` |
| heat-rate range | `248261..5019881364` |
| distinct rates | `1803` |
| `L2` square digest | `8e59c336712d892b66d7eec381e9b711d2e45fe5c6ed37dd2e42fa405464a457` |
| `H^-1` square digest | `3713206ca5e83b3d5817ac76a42506d8ce99d39ff74e679feeff9af792126585` |

Every row is attached to its exact coefficient and heat rate through the field
and rate digests. The symbolic response

```text
Y1_k=S1_k*(|k|^2*t-1+exp(-|k|^2*t))/|k|^4
```

solves the declared inhomogeneous heat equation exactly. With `h=Y1+rho`, the
certificate owns all nine finite/corrector/remainder bilinear blocks and the
launch conditions `rho(0)=rho'(0)=rho''(0)=0`.

The formula is not a smallness result. Quantitative feasibility of this
corrector, its interval remainder tube, and its directed exponential
enclosures are explicitly false. A separate certificate may test or obstruct
that representation without changing the exact B153 identity.

## Executable boundary

The frozen B153 mathematical digest is

```text
134e2ebbe437b7aabe204c9c69ab1b6323704cd77fec16d506d7cf03e2d0549e
```

The certificate leaves false every time-resolved Young rejection, directed
center or corrector tube, complete interval budget, action gate, endpoint,
lifespan, uniqueness, continuation, global or arbitrary-data regularity, and
Clay claim. These false flags are part of the mathematical digest and have
direct mutation coverage.
