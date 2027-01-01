# B68 analytic quartic stretching and the two-cutoff window

## Exact statement

This certificate continues the sealed B67 common two-cutoff window. It keeps
the exact B60--B67 stretching-gradient coefficients through cubic order and
replaces the unextracted finite-center one-tail part of the B67 remainder by a
direct Hilbert estimate. The schedule, its exact right endpoint, every
primitive interval, all 32 vertex values, and all strict sign margins are
reconstructed by
`tests/test_b68_analytic_quartic_stretching_two_cutoff_window.py`.

On every certified slab and at the terminal point box, both cutoffs have
strictly positive `X`, `P`, `T`, `G`, `H_gamma`, and `P2`. This is an exact
rational interval statement about the sealed B57 Taylor center and tail. It is
not a trajectory-crossing or continuation theorem.

## Locked source

The executable hashes and reconstructs the complete B67 certificate before it
constructs this one:

| source | SHA-256 |
| --- | --- |
| `proofs/b67-cubic-stretching-two-cutoff-window.md` | `8c8b48831c5f637bb61d0cc9b54716d32c1ad6bf14c193bc2657b0714f1ba862` |
| `tests/test_b67_cubic_stretching_two_cutoff_window.py` | `1ded1d4883bee82423070f863da9bdae186c40701b3c0b76b8e15add56dfdae4` |

That reconstruction transitively seals the B57 moments, the two cutoff
charts, the exact `g_0,...,g_3` covectors and ceilings, and every earlier
primitive transfer. B68 changes only the stretching transfer.

## Frozen schedule and endpoint

The exact extension begins at B67's right endpoint `3.637404e-6`. The 21
closed slabs are

```text
1e-12 * [3637404,3637465]
1e-12 * [3637465,3637478]
1e-12 * [3637478,3637480]
1e-12 * [3637480,3637481]

1e-18 * [3637481000000,3637481209581]
1e-18 * [3637481209581,3637481251482]
1e-18 * [3637481251482,3637481259860]
1e-18 * [3637481259860,3637481261535]
1e-18 * [3637481261535,3637481261870]
1e-18 * [3637481261870,3637481261937]
1e-18 * [3637481261937,3637481261950]
1e-18 * [3637481261950,3637481261953]

1e-21 * [3637481261953000,3637481262282696]
1e-21 * [3637481262282696,3637481262348613]
1e-21 * [3637481262348613,3637481262361792]
1e-21 * [3637481262361792,3637481262364426]
1e-21 * [3637481262364426,3637481262364953]
1e-21 * [3637481262364953,3637481262365058]
1e-21 * [3637481262365058,3637481262365079]
1e-21 * [3637481262365079,3637481262365084]
1e-21 * [3637481262365084,3637481262365085].
```

Their endpoints agree as exact fractions. Together with B67 they certify the
common window

```text
[2e-9,3.637481262365085e-6].                              (A)
```

At the terminal point, the common exact positive `T` lower margin has digest
`b05dfe05cd912eb535d781a332ee488d32e93148cbd77eb9fc8b85b2c0c13ca5`.
For the high cutoff, the exact positive `H_gamma` vertex minimum, its ordered
32-corner list, and the six-margin tuple have digests

```text
b40ccd510d71613c252f960616b79966afc84e51ae1919d07949d46cd8bb534e
74f7e26a27633d3929c6f62ad0f7386be752ec9853211e584ce182d2e8a6ac32
99f851d726ff672d6bf38c145f17864bcb16f68358eec3768a7762d6bcde174b.
```

The corresponding low-cutoff digests are

```text
fc3b8ee238b9f8ec46efbe258ca69fa901139a00b8d9d93f9354e11c6e598d5c
178d882c5c6540b7acb2967dc6fd5b5b888b54901ab15118a5adef6f2f7d47df
78c7b2d52122bd83e1a3b8c941adab5efd448ef194a36348502346e0f7890582.
```

These are digests of exact fractions, not rounded sign evidence. In both
charts the minimizing vertex has index `1`.

## Direct Hilbert pair estimate

Let `S` be the normalized cubic stretching functional. For signed Fourier
modes `p,q`, set `k=p+q`, let `u,v` be their complex vector coefficients, and
write `J_p u=i p cross u`. The sealed direct-L2 Hessian calculation gives the
unprojected six-placement contribution

```text
C(p,q)
 =(|k|_2^2-|q|_2^2)(v cross J_p u)
 +(|k|_2^2-|p|_2^2)(u cross J_q v)
 +(|p|_2^2-|q|_2^2)J_k(u cross v),                       (1)
```

followed by the transverse orthogonal projector `P_k`. The estimate uses the
explicit auxiliary convention `Ptilde_0=I` at `k=0`; this only overestimates
that record. The exact signed zero-mode contributions are summed first and
cancel, after which the actual zero coefficient is deleted. Thus no undefined
`P_0` is invoked and deleting the exact zero cannot increase the adapted norm.
There is no inverse-Laplacian Riesz factor.

The normalization must use unsquared magnitudes:

```text
a=|p|_2/L_c,     b=|q|_2/L_c,     r=|p+q|_2/L_c.          (2)
```

The adapted dual weight is `(1+r^2)^(-1)`. Since `r` obeys the triangle
inequalities, (1), the cross-product bound, and orthogonal projection give

```text
|(1+r^2)^(-1) P_k C(p,q)|_2
 <= L_c^3 N(a,b,r)/(1+r^2) |u|_2 |v|_2,

N=a|r^2-b^2|+b|r^2-a^2|+r|a^2-b^2|.                     (3)
```

Here is the complete case split used in (3). If `r>=b`, then
`|r^2-b^2|/(1+r^2)<=1`; if `r<b`, it is at most `b^2`. Because
`4a<=(1+a)^2`, either case makes the first term at most
`W/4`, where `W=(1+a)^2(1+b)^2`. Interchanging `a,b` gives `W/4` for the
second term. Finally `r/(1+r^2)<=1/2`, because `(r-1)^2>=0`, so the third
term is at most `(a^2+b^2)/2`. Since
`(1+a)(1+b)>=a+b>=sqrt(a^2+b^2)`, this is at most `W/2`. Thus

```text
N/(1+r^2) <= W.                                           (4)
```

The sealed weight-two Wiener moment uses
`(1+|p|_1/L_c)^2`, which majorizes `(1+a)^2`, and its component box norm
majorizes the complex Euclidean norm. Sum (4) over every signed pair before
using the triangle inequality in output `l2`. This proves, for every pair of
finite fields `A,B` and every real divergence-free direction `e`,

```text
|D^2S(A)[B,e]|
 <=L_c^3 M_2(A) M_2(B)
       ||(I+Lambda/L_c^2)e||_2.                           (5)
```

This aggregation includes both Hermitian signs and every equality-shell mode.
The projector is used only as an `l2` contraction. No sampled support or full
`g_4` field is needed.

## Quartic coefficient and the diagonal factor

Write the finite center and its exact weight-two moments as

```text
p_4(s)=sum_(j=0)^4 s^j c_j,       M_j=M_(2,j).
```

Because `S` is cubic, `DS(v)[e]=D^2S(v)[v,e]/2`. This diagonal factor `1/2`
is essential: the ordered sum over `(i,j)` contains both mixed orders, while
the `i=j` record occurs once after the half factor. The first unextracted
coefficient is

```text
g_4[e]=D^2S(c_0)[c_4,e]+D^2S(c_1)[c_3,e]+DS(c_2)[e].      (6)
```

Define two distinct quantities:

```text
Q4_plain=sum_(i+j=4) M_i M_j
         =2M_0M_4+2M_1M_3+M_2^2,

Q4_tri=6M_0M_4+6M_1M_3+3M_2^2=3 Q4_plain.               (7)
```

In particular, `Q4_tri=3 Q4_plain` exactly.

The executable independently reconstructs (7) from the locked B57 table and
rejects confusing the plain and trilinear conventions. Applying (5) with the
half factor gives the certified constant

```text
Kbar_4=(1/2)L_c^3 Q4_plain=(1/6)L_c^3 Q4_tri.             (8)
```

Equivalently, `Kbar_4=(1/6) L_c^3 Q4_tri`.

The comparison threshold removed from the B67 lattice radius is
`L_c^3 C_lat Q4_tri`. Since the exact locked value is `C_lat=1,647,721`,
`C_lat>9` and (8) is strictly below the threshold by the exact ratio
`9,886,326`. The exact `Q4_plain`,
`Q4_tri`, `Kbar_4`, and threshold fractions and their SHA-256 digests are
fields of the fail-closed certificate.

## Independent `R4` and `epsilon4` identity

At a right endpoint `b`, put

```text
z_j=M_j b^j,        Z=z_1+z_2+z_3+z_4,
Z_ge3=z_3+z_4,      Y=Y_4(b),      A_0=M_0.
```

After extracting the quartic linear coefficient alone, a direct expansion
gives

```text
R4=6z_1z_4Y+6z_2Z_ge3Y+3Z_ge3^2Y
   +3(A_0+Z)Y^2+Y^3.                                    (9)
```

The executable computes (9) directly and separately verifies

```text
R4=R3-Q4_tri b^4Y,

epsilon4=epsilon3-L_c^6(C_lat-1/6)Q4_tri b^4Y.           (10)
```

This is a scaling guard: the normalized `Kbar_4` action is `b^4 Kbar_4 Y`.
The physical identity `T(L_c v)=L_c^3S(v)` contributes the required outer
factor, so the transfer term is `L_c^3 b^4 Kbar_4Y`, equivalently
`(1/6)L_c^6 Q4_tri b^4Y`. There is exactly one physical factor of `L_c^3`.

## Stronger finite-center one-tail transfer

The theorem uses (5) on every still-unextracted finite-center pair, not only
degree four. Define

```text
P(b)=sum_(i=0)^4 M_i b^i,
Q_gt3(b)=sum_(0<=i,j<=4, i+j>3) M_i M_j b^(i+j).          (11)
```

The degree-four part of `Q_gt3` is `Q4_plain b^4`, so its coefficient
`(1/2)Q4_plain` is exactly `(1/6)Q4_tri`; this independently recovers (8).
Keeping the sealed exact `g_0,...,g_3` radii, the complete physical
stretching transfer is

```text
epsilon_T^B68(b)
 =L_c^3 sum_(j=0)^3 b^j Kbar_j Y
  +L_c^6[(1/2)Q_gt3(b)Y+C_lat(3P(b)Y^2+Y^3)].            (12)
```

Both inputs to (5) in the first term of brackets are finite Taylor
coefficients with locked Wiener moments. That is why the analytic constant is
valid there. The tail is not silently promoted from adapted `l2` to Wiener
`l1`: `C_lat remains on the two-tail and three-tail terms` in (12).

The B67 identity

```text
R3=3Q_gt3(b)Y+3P(b)Y^2+Y^3
```

then yields the second independent transfer check

```text
epsilon_T^B68
 =epsilon_T^B67-3L_c^6(C_lat-1/6)Q_gt3(b)Y.              (13)
```

It follows exactly that (12) is smaller than both B67 and the quartic-only
transfer (10) at every positive endpoint. The energy, enstrophy, palinstrophy,
and cutoff-flux transfer entries are bit-for-bit the B67 entries.

## Interval and vertex certificate

For each frozen slab `[a,b]`, exact Horner arithmetic evaluates the sealed
physical primitive series and adds the unchanged high-order polynomial
remainders. Only the stretching transfer is replaced by (12). The executable
then reconstructs `G` and `P2`. It requires strict positive lower endpoints
for `X`, `P`, `T`, `G`, and `P2` before invoking the B65 vertex lemma.

With `T_->0`, the exact B65 argument reduces the minimum of
`H_gamma=2EPT-PFX-X^2T` on the primitive box to its 32 vertices. B68 freezes
all 32 exact corner fractions, their ordered digest, the minimizing corner,
the minimum digest, and the six exact positive margins for both cutoffs on
every slab and on the terminal point box. Adjacent slabs must join exactly to
B67 and to each other.

## Truth boundary

The quantifiers are limited to the two sealed cutoff charts, the listed closed
slabs, the terminal point box, and the B57 tail ball. An interval enclosure
that ceases to prove `T_->0` is a failure of this certificate method, not proof
that the true stretching primitive has the opposite sign. No vertex claim is
made after that prerequisite fails.

The first adjacent `1e-21` slab is

```text
[3.637481262365085e-6,3.637481262365086e-6].
```

Its `X`, `P`, `G`, and `P2` lower bounds remain positive in both charts, but
its `T` interval straddles zero. The common `T` lower digest is
`20df0bacd7878c11952b6d0f1cf51c42d841e98e2639f7df0f8fedf06b6e1370`.
At the right point, the common `T` lower endpoint is negative with digest
`61132fd4457c4072dfb04a076a37e7a97921fedd7390bad64e63d2937e7f3716`.
`H_gamma` is unassessed on both objects because the vertex lemma's positive-T
premise is absent; the negative lower endpoint is not an opposite-sign
enclosure.

The executable independently reconstructs every B59 high-order polynomial
remainder. On every accepted slab the `E`, `X`, `P`, and `F` transfer entries
are bit-for-bit the B67 values; only `T` changes. The endpoint in (A) is the
last positive point on the explicitly searched `1e-21` grid, and the next grid
point fails the positive-lower-bound gate. This is maximality only for that
frozen grid and enclosure method. It is not a continuum-optimality claim, and
no finer-grid result is asserted.

No exact full `g_4` covector or adapted norm is claimed or needed. There is no
crossing, recurrence, open-ball, or `P1` conclusion; no arbitrary-data
continuation or blowup exclusion and no global regularity theorem. There is no Clay Millennium problem solution.
