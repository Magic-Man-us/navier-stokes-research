# B116: exact first-Picard defect support

Date: 2026-08-29

## Statement

Let `a=H+D1` be the exact B96 first-Picard center on

```text
0<=t<=T,    T=1/2500000.
```

For the correction `w=u-a`, B96 writes the prescribed forcing as

```text
g=Q(a,a)-Q(H,H)
 =Q(H,D1)+Q(D1,H)+Q(D1,D1).                          (1)
```

The permanent executable reconstructs (1) before taking supports and proves

```text
supp g(t) subset {k: |k_3|<=4}                       (2)
```

for every `t>=0`.  B114 defines `Q_M` to project onto vertical grades
`|k_3|>M`.  Consequently

```text
Q_M g(t)=0    for every integer M>=4 and every t>=0. (3)
```

In particular, the B111 source term `F_M=sup_t ||Q_M g(t)||_2` vanishes at
every B115 cutoff `M>=448292`.  The symbolic support contains 728 spatial
modes at each of grades `-4` and `+4`, so `Q_3 g` is not identically zero and
`M=4` is the smallest support-only cutoff delivered by this calculation.

## Frozen provenance

The proof-bearing test locks this proof and the following exact upstream
bytes:

| artifact | SHA-256 |
| --- | --- |
| `proofs/b96-first-picard-entry-frontier.md` | `c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `research/b96-final-certificate-review.md` | `d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a` |
| `proofs/b106-intermediate-handoff-frontier.md` | `22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea` |
| `tests/test_b106_intermediate_handoff_frontier.py` | `994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6` |
| `research/b106-final-certificate-review.md` | `b4b31467db9a0e913e28d8ecccac2d237fb8d9cd1db88ec2fe2004651210ae07` |
| `proofs/b114-anisotropic-vertical-portal.md` | `d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf` |
| `tests/test_b114_anisotropic_vertical_portal.py` | `2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6` |
| `research/b114-anisotropic-vertical-portal-review.md` | `8fa933079ac10cd7f340c39366c9a33012d07eed5f86ef9d19dc10defc6f74c4` |

It independently regenerates B96's 44 launch modes and 630 nonzero D1 rate
groups.  Their locked digests are

```text
launch  090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
groups  fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed.
```

## Exact time-symbolic representation

Every time coefficient is expanded in the canonical independent basis

```text
t^d exp(-r t),    d>=0, r a positive integer.          (4)
```

For a launch coefficient `U_k`, the heat row is

```text
U_k exp(-|k|^2 t).
```

For a D1 rate group `G_(k,lambda)`, put `mu=|k|^2`.  The exact B96 Duhamel
formula becomes

```text
G/(mu-lambda) exp(-lambda t)
-G/(mu-lambda) exp(-mu t),       mu!=lambda,

G t exp(-mu t),                  mu=lambda.            (5)
```

The executable aggregates equal `(mode,rate,degree)` rows as exact Gaussian
rationals before deleting zero rows.  It finds exactly 160 resonant raw groups
and retains all of them at polynomial degree one.  Thus no sampled-time or
floating-point cancellation enters the support calculation.

The spatial bilinear operation is reconstructed from the permanent exact
Fourier primitives

```text
B(x,y)_k=P_k sum_(p+q=k) x_p cross curl(y_q).           (6)
```

The executable builds the left and right sides of (1) independently and
requires their difference to have zero symbolic rows.  It also proves exact
Hermitian symmetry, mean zero, and transversality of `g`.

## Complete symbolic ledgers

The row digest serializes every sorted
`(mode,rate,degree,Gaussian-rational vector)` row.  The support digest
serializes the sorted distinct spatial modes.  The permanent results are:

| field | symbolic rows | spatial modes | grades | support digest | row digest |
| --- | ---: | ---: | --- | --- | --- |
| `H` | 44 | 44 | `-2:1,-1:1,0:40,1:1,2:1` | `a60f8e693bf1532e671de66dbffeebb9e551a759e828e7e1888b35842b911109` | `e58e6df72b46765d6b68aad3933d59d0071ea11f95ab8e550ac78fb3ced73bc0` |
| `D1` | 1,092 | 622 | `-2:40,-1:40,0:462,1:40,2:40` | `01dcbdc6122de9a4234033bb61be89ed13636f7136b7e9a48efc014981a98b88` | `9751bdb5a8b9d94cff23776b492464d9fc3e6b802ee92a5c1e0e7c9761f5af4e` |
| `a=H+D1` | 1,128 | 658 | `-2:41,-1:41,0:494,1:41,2:41` | `81457186c74cf927d150a41db8fa6ee09f415952eeac07ecd2abf499eef735cb` | `8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d` |
| cross term | 22,348 | 7,478 | `-4:40,-3:40,-2:739,-1:739,0:4362,1:739,2:739,3:40,4:40` | `fcb5f77d7940cfe90c95f54867371daaab98cb348497d53b00a3c26023f3346c` | `fc6e9aa5a647e0c593bc71bfd3f02bf8ed62d8542b848859e9c55865d83113b8` |
| `Q(D1,D1)` | 227,010 | 48,114 | `-4:706,-3:722,-2:7211,-1:7217,0:16402,1:7217,2:7211,3:722,4:706` | `6042108d2f9271d85e1415da7dbfefa191cd161e11289e436d689170befd0df5` | `6bcbadaa28bab0022268c2baa20dd7a47040af6b36fa6fdb39f0f5d0b009089f` |
| `g` | 246,460 | 48,828 | `-4:728,-3:738,-2:7217,-1:7217,0:17028,1:7217,2:7217,3:738,4:728` | `556caa8d0c7daa6fcddfdc7b506b04390cafced1ad0f69841b8de2bd7bf00903` | `c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b` |

The table records the exact union of modes with nonzero analytic coefficient
functions.  It does not assert that every one of those modes is nonzero at
every individual time.  At `t=0`, exact aggregation gives

```text
D1(0)=0,    g(0)=0,    a(0)=U0.                        (7)
```

Thus the correction has no initial mismatch: `w(0)=0`.

## Horizontal split

B114 divides the correction into `|k_h|<77910` and `|k_h|>=77910`.  The
complete center lies strictly below that boundary:

```text
max_(k in supp a) |k_h|^2=2431226564
                          <77910^2=6069968100.          (8)
```

Its 658 spatial modes realize 495 distinct horizontal shifts, 494 nonzero.
Their complete and nonzero-shift digests are

```text
e0e69b7d026bf78970e98e4fbd5df7de773413bda0cbe8d2596508aef23e52bd
cf5cee535130bf067c58cffc8ef688545edf47df7a3b77fd69ad5652a3759cd4.
```

The prescribed defect is not wholly low-horizontal:

| part | symbolic rows | spatial modes | grades | support digest | row digest |
| --- | ---: | ---: | --- | --- | --- |
| `P_low g` | 245,652 | 48,508 | `-4:728,-3:738,-2:7137,-1:7137,0:17028,1:7137,2:7137,3:738,4:728` | `d6eeef9f6df5c3d1af14ccad2524f5a799a47aaadfc104ceda3b8171f1f157dd` | `30a5c4557911133add7164daf1232eb197d905ed0d2f77196175febff338e361` |
| `P_high g` | 808 | 320 | `-2:80,-1:80,1:80,2:80` | `2c52c9f78740daa6342e86d94e8fdc3d89d8b9a340dfc1512b77b58893dc1cf9` | `87ddf821ed663729d02cce0d2d2252f3a7d1baa4b75a699ae79de5106f43861b` |

All 808 high-horizontal rows have time-polynomial degree one.  This is a
nonzero analytic source ledger, not a pointwise positive lower bound; it is
zero at `t=0`.

Center multiplication can cross the horizontal boundary only through pairs

```text
n_h=ell_h+s_h,
```

where `s_h` is one of the 494 nonzero center shifts and `ell_h,n_h` lie on
opposite sides of the strict cutoff.  One such interaction changes vertical
grade by at most two.  This localizes the possible portal but neither bounds
nor closes it.

## No quantization or time-enclosure source

B96's modes, rates, and Gaussian-rational coefficients are exact.  B96/B106
use directed Decimal exponentials only to prove scalar center caps; those
outward caps are not substituted as Fourier coefficients of `a`.  Therefore
the exact correction equation has no quantization or time-enclosure forcing.
An approximate implemented center would be a different object and would need
its own explicit residual certificate.

The nonlinear term `Q(w,w)` is state-dependent, not a prescribed additive
source.  No finite-support conclusion for it follows without a prior support
or norm statement for the unknown correction.

## Truth boundary

B116 proves only exact support facts for the prescribed first-Picard defect
and the zero initial mismatch.  It does not bound `E_448292`, either
high-horizontal portal, the B109 memory operator, `Q(w,w)`, the B106 endpoint
box, B95 entry, continuation, a trajectory, blowup, arbitrary-data or global
regularity, or the Clay Millennium problem.
