# B69 mixed Hilbert tail and the two-cutoff window

## Exact statement

This certificate continues the sealed B68 common two-cutoff window by one
closed exact-rational slab:

```text
[3.637481262365085e-6,5.967410282212458e-6].
```

On this slab and at its terminal point box, both sealed cutoff charts have
strictly positive `X`, `P`, `T`, `G`, `H_gamma`, and `P2`. Together with B68,
the certified common window is therefore

```text
[2e-9,5.967410282212458e-6].                              (A)
```

The improvement has two parts. A mixed Wiener/adapted-Hilbert lemma removes
the lattice constant from the center-two-tail stretching transfer. Cubic
homogeneity applies the same lemma to the finite Taylor center and replaces
the old degree-five-and-higher stretching remainder. No new Taylor
coefficient or sampled support is used.

This remains a local, fixed-datum interval certificate for the sealed B57
Taylor center and tail. It is not a continuation theorem.

## Locked source

The executable hashes these exact source bytes and then reconstructs the
complete B68 certificate before it constructs B69:

| source | SHA-256 |
| --- | --- |
| `proofs/b68-analytic-quartic-stretching-two-cutoff-window.md` | `8c5281dd5ad0098a76328e5274dc9934bfe73154f859937504e725f10aafc079` |
| `tests/test_b68_analytic_quartic_stretching_two_cutoff_window.py` | `0eacbeb1052e818b33f60e720e3c337e6a1a777e5178119b18d130e5c7bed7bd` |

That reconstruction transitively seals every B57--B68 coefficient, moment,
two-cutoff chart, earlier primitive transfer, exact stretching covector
through cubic order, prior interval, and prior vertex certificate. A separate
cheap source-file lock permits local algebra tests without pretending that a
hash alone is a transitive reconstruction.

## Mixed Wiener/adapted-Hilbert lemma

Let `S` be the normalized cubic stretching functional and use B68's exact
direct-L2 six-placement contribution. For signed Fourier modes `p,q`, put
`k=p+q`; let `u=A_p`, `v=B_q`; and write `J_p u=i p cross u`. Before
projection the contribution is

```text
C(p,q)
 =(|k|_2^2-|q|_2^2)(v cross J_p u)
 +(|k|_2^2-|p|_2^2)(u cross J_q v)
 +(|p|_2^2-|q|_2^2)J_k(u cross v).                       (1)
```

The transverse orthogonal projector `P_k` is applied after the three vector
terms are summed. As in B68, the auxiliary convention `Ptilde_0=I` is used
only to majorize a temporary zero-output record. The signed zero-output
contributions cancel, and the exact zero mode is deleted after the signed
sum. Thus no undefined `P_0` is invoked and deletion cannot enlarge the norm.

Set

```text
a=|p|_2/L_c,     b=|q|_2/L_c,     r=|p+q|_2/L_c,

N=a|r^2-b^2|+b|r^2-a^2|+r|a^2-b^2|.                     (2)
```

Adapting both the `B` input and the dual output gives the exact multiplier
ratio

```text
N/[(1+r^2)(1+b^2)] <= (1+a)^2.                           (3)
```

Here is a complete proof of (3). The triangle inequalities give
`|r-b|<=a`, `|r-a|<=b`, and `|a-b|<=r`. Also
`x/(1+x^2)<=1/2` for every nonnegative `x`. Therefore the three summands of
the left side of (3) are bounded respectively by

```text
a^2 (r+b)/[(1+r^2)(1+b^2)] <= a^2,

[b^2/(1+b^2)] (r+a)/(1+r^2) <= a+1/2,

[r^2/(1+r^2)] (a+b)/(1+b^2) <= a+1/2.                   (4)
```

Their sum is `a^2+2a+1=(1+a)^2`. Complex cross products and the orthogonal
projection each have operator norm at most one. Hermitian signs are already
present in the signed Fourier sums, so there is no extra factor two.

For a fixed center mode `p`, the map `q -> p+q` is a bijection. Hence the
fixed-`p` shift is an `l2` isometry, and Cauchy--Schwarz closes the adapted
`B` input and adapted dual direction. Minkowski over every signed center mode
then gives, first for finite real divergence-free Fourier fields,

```text
|D^2S(A)[B,e]|
 <= L_c^3 M_2(A) ||B||_B ||e||_B,                        (5)

||v||_B = ||(I+Lambda/L_c^2)v||_2.
```

The sealed moment uses `(1+|p|_1/L_c)^2`, which majorizes `(1+a)^2`, and its
component box norm majorizes complex Euclidean magnitude. Truncation,
continuity of the bounded form in (5), and density of finite Fourier fields
in the adapted Hilbert space extend (5) to arbitrary adapted-Hilbert `B,e`.
This density step is essential: no Wiener norm is assigned to the tail.

## Exact center degree-five-and-higher remainder

Write the finite fourth-order center as

```text
p_4(s)=sum_(j=0)^4 s^j c_j,       M_j=M_(2,j).
```

Cubic homogeneity gives the exact polarization identity

```text
S(v)=(1/6)D^2S(v)[v,v],

S(p_4(s))
 =(1/6) sum_(0<=i,j,k<=4)
     s^(i+j+k) D^2S(c_i)[c_j,c_k].                       (6)
```

The sum in (6) is an ordered sum. It already contains every permutation and
repeated-index record, so the sole factor `1/6` is not followed by any
additional symmetry factor. The exact Taylor coefficients of degrees zero
through four remain untouched. For every ordered triple of total degree at
least five, apply (5) and the elementary finite-field inequality
`||c_k||_B<=M_k`. This proves the physical high remainder

```text
rho_T^B69(b)
 = (L_c^6/6)
   sum_(0<=i,j,k<=4, i+j+k>=5) M_i M_j M_k b^(i+j+k).    (7)
```

There are exactly 90 ordered triples in (7), out of the 125 triples in
`{0,...,4}^3`. All coefficients in (7) are nonnegative, so evaluation at a
slab's right endpoint encloses the whole slab. At the terminal endpoint the
digest of (7) is
`f6139dc4a031e93fd6f88b6128250b4eab156d851a9229719502176f38eb0cde`;
the ordered degree-five-through-twelve subtotal digest is
`e414ece82250eb697d64424fb9facaf4dea909f5b9fd2a698577318e859b03bf`.
The executable also reconstructs the older B59 stretching high remainder and
requires (7) to be strictly smaller.

## Mixed tail transfer and independent identity

For the sealed dynamic tail `e`, use its certified radius

```text
||e||_B <= Y=Y_4(b),
P(b)=sum_(j=0)^4 M_j b^j,
Q_gt3(b)=sum_(0<=i,j<=4, i+j>3) M_i M_j b^(i+j).          (8)
```

The exact cubic Taylor identity is

```text
S(p_4+e)-S(p_4)
 =DS(p_4)[e]+(1/2)D^2S(p_4)[e,e]+S(e).                  (9)
```

B68 already bounds the unextracted finite one-tail part of `DS(p_4)[e]` by
`(1/2)Q_gt3(b)Y`; that factor and the sealed exact `g_0,...,g_3` actions are
unchanged. Applying (5) to the middle term in (9) contributes the sole factor `1/2`
and gives `(1/2)P(b)Y^2`. The lattice convolution bound is still needed
for `S(e)`. Thus the complete physical transfer is

```text
epsilon_T^B69(b)
 =L_c^3 sum_(j=0)^3 b^j Kbar_j Y
  +L_c^6[(1/2)Q_gt3(b)Y+(1/2)P(b)Y^2+C_lat Y^3].        (10)
```

In particular, `C_lat remains only on the pure three-tail term`. It is not
silently removed from a center-free convolution. The executable computes
(10) directly and separately checks the exact identity

```text
epsilon_T^B69
 =epsilon_T^B68
  -L_c^6(3C_lat-1/2)P(b)Y^2.                            (11)
```

At the endpoint, the total-transfer digest is
`ac94d65963cf50e9281af3e3b4187cafceca09fa9ab396c938d5f2a5d6373a3a`.
The ordered digest of the four sealed linear actions, the one-tail term, the
center-two-tail term, and the pure three-tail term is
`4f4c614822f51606c3dc87ead672ce862ed6c582f11e9cedd06aab64fb6c938d`.
The `E`, `X`, `P`, and `F` transfer entries remain bit-for-bit B68; only `T`
changes.

## Interval, vertices, and exact endpoint

Exact Horner arithmetic evaluates each sealed physical primitive series on
the slab in (A). The executable replaces only the stretching high remainder
by (7) and the stretching transfer by (10), then reconstructs `G` and `P2`.
It requires strict lower bounds for `X`, `P`, `T`, `G`, and `P2` before using
the B65 vertex lemma. With `T_->0`, that lemma reduces the minimum of
`H_gamma=2EPT-PFX-X^2T` on the primitive box to its 32 vertices.

The exact frozen fingerprints are:

| object | cutoff | `H_gamma` minimum | ordered 32 corners | six margins |
| --- | --- | --- | --- | --- |
| slab | high | `aab2e2fa0efe450b7ea2d6debaad150c28e13eacc31ee76559523423a2426436` | `d468756adc1637e7754a970cecbc6c585e36e9cc41cd54e251ee1d80b38181bf` | `d476cfebac8caff34c9d2ef768b1d5a3294be53d1f4a798298500ddc862b5a24` |
| slab | low | `298ea94369eb0429b45c8122a41f8819e65cce90506528ff51f3872e601e455f` | `e96452333e7b7db40be53b2dfc2a3105f1f6054fe4f6eda09068fe9101482982` | `2010bba469c7707fecf8f7c5a5b4524278cd00717862399262a61c970f65a49f` |
| endpoint | high | `0be1125d9789f6f0c3cde6845fa2d941747981801517e311d9ef0a5ceee0d54f` | `349f56e373e238fd4a20feb00dd68bf1f017b228af3ab8ccec200028d497cd59` | `c674937e94c3e4a2efc6bf1246fc539d266912f9373c5b38f4472f21f7d060f0` |
| endpoint | low | `4d670b3b015a6329cdc3146cfb6e8c3e3471e209f72a57795aeef398a0eeeaf8` | `19f0982c8c84239069c1f260f724ca33cd2391efd1619790708094564450872f` | `f1f8526c1c22f9b0709b910ee644880074411bec50b30cd7daf1bc1eca86926d` |

Each six-margin digest orders `X`, `P`, `T`, `G`, `H_gamma`, and `P2`. Every
entry is an exact positive fraction. The minimizing vertex is index `1` in
all four boxes. The single slab begins exactly at B68's right endpoint, so
the join is gap-free rather than an overlapping floating-point comparison.

## Bootstrap truth boundary

The next point cannot be evaluated by constructing a valid B59 dynamic-tail
ledger. To classify the boundary without bypassing that validator, the B69
executable separately reconstructs only the raw rational bootstrap formula.
If the locked weight-three moments are `W_d` and residual moments are `R_d`,
it computes

```text
mu(b)=2 sum_d W_d b^d,
F(b)=sum_(d>=4) R_d b^(d+1)/(d+1),
D(b)=1-[mu(b)+1/4]b,
Y_raw(b)=F(b)/D(b).                                      (12)
```

The locked bootstrap threshold is exactly `1/16477210`, with digest
`d4aefda968a2f3b8de38649c8dd3b81ae07ae6255a000a1fedf821898b722d4c`.
At `b=5.967410282212458e-6`, `D(b)>0` and `Y_raw(b)` is strictly below the
threshold; their digests are respectively
`1e53a8d6042bc7ceb8866de2024c9e0c4fc81b8561e1738c46d8e312cf2c036d`
and `ec0cc2eeb2bcb93dc39cc725577e6ccfd72e541421710ab5711f654c4eac2395`.

At the first rejected point on the frozen `1e-21` bootstrap grid,
`b=5.967410282212459e-6`, the denominator remains positive but `Y_raw(b)` is
at least the threshold. Its denominator and tail digests are
`2c69d0c125e405ad1bc8eae746894dab572fbdce9c1c458e7a4060e440949723`
and `0441d4564b855763821ee3beb634a0fe29d395330c38b1c2eb23beb08053f24e`.
The ordinary B59 constructor therefore rejects this point exactly as
designed.

No primitive interval, no `X/P/T/G/P2` gate, and no `H_gamma` vertex value is
constructed at the rejected point. The failure says only that the sealed
nonlinear bootstrap is unavailable there. It proves neither an opposite sign
nor failure of a true solution. “First” and “last” refer only to consecutive
points of this frozen grid; no continuum-optimal endpoint is claimed.

## Scope

The quantified result is limited to the two sealed cutoff charts, the one
listed slab, its terminal point box, and the B57 adapted-Hilbert tail ball for
this one fixed Taylor datum. It proves no crossing, recurrence, open-ball, or
`P1` conclusion; no arbitrary-data continuation or blowup exclusion; and no
statement beyond the interval in (A). There is no global regularity theorem,
and there is no Clay Millennium problem solution.
