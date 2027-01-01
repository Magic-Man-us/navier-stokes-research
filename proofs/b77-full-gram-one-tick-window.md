# B77: a full-Gram one-tick window for the fixed datum

## Exact result and scope

Retain the sealed B76 datum, common dilation `L_c=4394`, normalized Taylor center,
mean-zero multiplier gap, B75 local tube, two cutoff charts, and every diagnostic
formula.  B77 changes one estimate only: it puts all four already available
degree-zero-through-three linear stretching covectors into one exact Gram matrix.

The resulting rational certificate proves the positive-width interval

```text
12,281,092,071,034,950/10^21
    <= s <=
12,281,092,071,034,951/10^21.                           (1)
```

This is one grid tick joined exactly to the B76 endpoint.  On that slab, both
cutoff charts pass the eight ordered gates `X,P,T,G,H_gamma,P2,D,-F`; equivalently,
all sixteen gate margins are positive.  The same exact primitive boxes give all sixty-four B65 corner values positive.  The result is deliberately not an endpoint-maximality theorem: B77 does not assess the following tick and makes no
continuum-optimality claim.

This remains a short-time theorem for one fixed datum and two fixed cutoff
charts.  It proves no crossing, recurrence, open-ball, P1, arbitrary-data
continuation, or blowup-exclusion result.  It proves no global regularity theorem
and no Clay Millennium problem solution.

## Frozen predecessor and transitive provenance

B77 locks these exact B76 bytes before reconstructing any certificate value:

| source | SHA-256 |
| --- | --- |
| `proofs/b76-mean-zero-multiplier-gap-window.md` | `c5ae9717fdc0f62b6f0d72d83d91a0d9ff92025e69670dbf01225aba8f643f19` |
| `tests/test_b76_mean_zero_multiplier_gap_window.py` | `23fb116ef5cf31be5df62718f994f5693752e5a17954dd0f7be5a2f40b7b9014` |

The executable then calls B76's complete certificate constructor.  Its deferred
transitive test also invokes B76's deferred B75 chain.  Consequently the datum,
Fourier normalization, coefficient recurrence, B76 high remainder, B75 local
tube, cutoff charts, and all earlier locks are inherited rather than silently
reinterpreted.

## Four compatible linear functionals

Let `S` be the cubic stretching functional and write the normalized finite center
through degree three as

```text
p_3(s)=c_0+s c_1+s^2c_2+s^3c_3.
```

The coefficient of each power through degree three in `DS(p_3(s))[e]` is

```text
ell_0(e)=DS(c_0)[e],
ell_1(e)=D^2S(c_0)[c_1,e],
ell_2(e)=D^2S(c_0)[c_2,e]+DS(c_1)[e],
ell_3(e)=D^2S(c_0)[c_3,e]+D^2S(c_1)[c_2,e].             (2)
```

There is no missing factorial in (2).  For a symmetric cubic trilinear form,
`DS(v)[e]=3T(v,v,e)` and `D^2S(v)[w,e]=6T(v,w,e)`, so direct expansion of the two
center slots gives exactly these coefficients.

On the real Hilbert space of mean-zero Hermitian divergence-free fields, retain
B74's adapted convention

```text
W=I+Lambda/L_c^2,        ||e||_B=||We||_2.              (3)
```

For `j=1,2,3`, let `g_j` be the direct `L2` covector of `ell_j` produced by B63,
B64, and B67.  B60 instead starts with the enstrophy-pairing gradient
`grad_E S(c_0)`; its direct `L2` covector is `Lambda grad_E S(c_0)`.  The four
compatible adapted representers are therefore

```text
u_0(k)=L_c^2 |k|^2/(L_c^2+|k|^2) grad_E S(c_0)(k),
u_j(k)=L_c^2/(L_c^2+|k|^2) g_j(k),       j=1,2,3.       (4)
```

Thus `ell_j(e)=<u_j,We>_2`.  In particular, with

```text
U(s)=u_0+s u_1+s^2u_2+s^3u_3,                          (5)
q(s)=||U(s)||_2^2,                                     (6)
```

Cauchy--Schwarz gives the exact adapted-Hilbert bound

```text
|sum_(j=0)^3 s^j ell_j(e)|
   =|<U(s),We>_2|
   <=sqrt(q(s)) ||e||_B.                               (7)
```

The `2` in (6) is the ordinary Fourier `L2` norm of the adapted representer,
not the `B` norm of `U`.  This distinction is essential.

## Exact four-vector Gram reconstruction

The executable rebuilds the raw covectors from the sealed B60, B63, B64, and B67
functions.  Their signed support sizes and canonical field digests are

| covector | support | SHA-256 |
| --- | ---: | --- |
| `g_0` enstrophy gradient before the `Lambda` conversion | 606 | `1adbab064ffac9242d8dc1347442af6e81db2b61cd2c053ff6cb7fcf60898277` |
| `g_1` | 9,634 | `a1ecf9e457bed3c74ead028eeb3ec457cf42e8a5a9c852c91e5f7b1dd4ceadd8` |
| `g_2` | 76,722 | `091cc687022fdcb49773e4ed8427cf834006596596cb55382ab933dbb27a2f07` |
| `g_3` | 430,358 | `6b17c51418c27df7842d512d2d374bb368260b9554152717e56ce6bc610c30bb` |

The B64 and B67 constructions also return an exact zero-output accumulator; both
accumulators vanish before the zero mode is removed.  For every retained
representative mode, the Gram calculation contributes
`2 Re(conj(u_i(k)) dot u_j(k))`.  This is exactly the sum over the signed
Hermitian pair, not an additional analytic factor.  Projection and divergence-free
conventions are inherited from the raw covectors; the positive diagonal entries
are independently identified with the sealed B60, B63, B64, and B67 squared
dual norms.

Set `G_ij=<u_i,u_j>_2`.  The ten upper-triangular entries, serialized in the order

```text
G00,G01,G02,G03,G11,G12,G13,G22,G23,G33,
```

have digest

```text
0afec5ddea7922ba87b6e88071f296c25fa47cf07e253d00c9c032cf6271af07. (8)
```

There are also six independent action identities.  For each `i<j`, apply the
sealed direct Hessian/action formula for `ell_j` to `W^-1u_i`; the result must
equal `G_ij`.  Their individual rational-value digests, in upper-triangular cross
order, are

```text
0ec3cc03ef09bbf44b2f387930acb383fc3c3fb41a4d81f63b918ba181123fba,
2005cbf0a3af4c8e3430dc6b8a82b068ba3d5bab17b51b854ff0ba9fa1d6a8bb,
64afb897ba67a02688ed37fa32d33adbf8d717e668ad1602aaa130460e311fbf,
b3976832067fab6672fff43b5fced61c5c40360241b07a04c6c4e511279bfa10,
38d0c88e73e258ab71bc62825387cd45c417cfd9ca64f9aaffc385bbcc49d6a1,
199002474c3e0d46ae4c753fa40508d933579f1dae24cc0278e57ad127fb49e5. (9)
```

The ordinary certificate reconstructs all ten entries directly.  Because the
six action contractions are much more expensive, their independent 60-placement,
32-worker replay is an explicit deferred test rather than a hidden cost in every focused invocation.
The ledger records that boundary instead of claiming that the deferred replay
ran during a nondeferred check.

## Sextic identity and exact slab supremum

Expanding (6) gives the degree-six polynomial

```text
q(s)=A_0+A_1s+A_2s^2+A_3s^3+A_4s^4+A_5s^5+A_6s^6,
A_0=G00,
A_1=2G01,
A_2=G11+2G02,
A_3=2(G03+G12),
A_4=G22+2G13,
A_5=2G23,
A_6=G33.                                                (10)
```

The seven ordered coefficients have digest

```text
e9eec1ed2f6ecf696075c5b033cdc9af3fc31ae6ba53e42d4978c008cbbf28cc. (11)
```

To avoid a floating-point or endpoint-only monotonicity inference, the
executable differentiates (10) exactly and converts the resulting polynomial to
six exact quintic Bernstein coefficients on precisely the slab (1).  If
`q'(s)=sum_(m=0)^5 d_m s^m`, `a` and `b` are the slab endpoints, and
`h=b-a`, it first forms

```text
r_j=h^j sum_(m=j)^5 binom(m,j)d_m a^(m-j)
```

and then the Bernstein coefficients

```text
B_i=sum_(j=0)^i [binom(i,j)/binom(5,j)] r_j.            (12)
```

All six exact coefficients in (12) are strictly negative.  Their ordered digest
is

```text
cb855f54260272b53cafdf488a2bbeeb28c834ae42649730d0d60b4fc42349a3. (13)
```

Hence `q` is decreasing throughout (1), so its slab supremum is `q(a)`.  The
canonical fraction digest of `q(a)` is

```text
ace10043dd19ced9a6a4b5bd9373018722a62c5bb71de83c51f3c231ad6369fa. (14)
```

Exact integer arithmetic verifies

```text
(7,096,044,103,136-1)^2 < q(a)
                         <= 7,096,044,103,136^2.        (15)
```

Thus `7,096,044,103,136` is a rigorous integer ceiling for `sqrt(q(s))` on the
whole one-tick slab.

## The sole transfer replacement

For terminal tube radius `R`, the B75/B76 degree-zero-through-three linear
stretching charge on `[a,b]` was

```text
L_c^3 R [K_01([a,b])+b^2K_2+b^3K_3],                  (16)
```

where `K_01` is the B74 two-vector Gram ceiling and `K_2,K_3` are separate
integer ceilings.  Equations (7) and (15) replace the entire bracket in (16) by

```text
L_c^3 R * 7,096,044,103,136.                           (17)
```

This is one replacement, not an extra subtraction from a different remainder.
The four covectors in (5) cover exactly the one-tail center degrees zero through
three.  B77 retains unchanged the B75/B76 terms

```text
L_c^6[(1/2)Q_>3(b)R+(1/2)P(b)R^2+C_lat R^3],           (18)
```

so `Q_>3`, the center-two-tail term, and the lattice three-tail term do not
double count (17).  The first three generic primitive transfers, both cutoff
flux transfers, and every non-stretching transfer are unchanged.  The B76
mean-zero center-high quintet is evaluated at the same right endpoint without
alteration; its five-fraction digest is

```text
3034293e6501d383d590945f98595b09a853c76397171781aea025f4b3c2ff76. (19)
```

## Rebuilt tube and exact one-slab replay

B77 independently rebuilds the B75 256-row rational local tube at the right
endpoint in (1).  Its exact terminal radius is

```text
R_*=2719750964398289561739421304321071
    /5000000000000000000000000000000000000000.          (20)
```

The fail-closed tube fingerprints are

```text
terminal radius: 49fdd747c90a0cf83a4f98b7eb3ca763585baed31c71bbeea9774117af2e842f
ordered rows:    e916dc951c083680307a9769064b5cf8b2a985171bf36a3c94aa85f612d01617
row margins:     6f939264ee8a7894069de300cb2082ef9f1f1a8e459018a6c6dfdd4146f9030d
slope margins:   670f9d5bd5c4d58d7f5cae741c28bb9f5d5d3126cf928e9db441ec3359eade6d
parameters:      4e2d24c3075e8f88de7c52940cbc5087b4cf40b5a0fdd712ef5ba90ac887ed84
branches:        fcde657510dc3f0b7c7e38e664b3d6a05f0e58e33a7d633d7c36d6d4496f2336. (21)
```

Every row retains a strict rational root bracket, the selected branch, a
positive residual margin, and a positive slope margin.  The one terminal radius
is used uniformly on the entire slab.

For each cutoff chart, the executable then rebuilds the five primitive interval
boxes from the exact center polynomial, unchanged B76 analytic-high quintet, and
the radius-dependent transfers with only (16) replaced by (17).  It evaluates
the eight margins

```text
X_-, P_-, T_-, G_-, min H_gamma, (P2)_-, D_-, -F_+,
```

and the 32 B65 vertices.  The ordered sixteen-margin and sixty-four-corner
digests are

```text
margins: 4fa51192ebe9cc66dfc90ae8fdb103a4a57f2d8e7c2a434ad1f1dc81140611c4
corners: 003ca434c6a2f58814a6ba76a1499ab1697b9fabd3d61e3a1b0e3676d5623872. (22)
```

Every value is strictly positive.  The minimum over the same 80 values has
fraction digest

```text
6cbe0d4767294d34bf7b08db46983ba85941b48e4cc265a9b7213a971cc4ab88. (23)
```

Because the slab starts at the sealed B76 endpoint and has positive width
`10^-21`, (1) is a gap-free local extension of the previously certified common
window.

## Executable truth boundary

`tests/test_b77_full_gram_one_tick_window.py` uses frozen Pydantic-v2 models with
forbidden extra fields.  Model validators reconstruct source locks, raw supports
and digests, all ten Gram entries, the sextic and Bernstein certificate, the
256-row tube, both chart slabs, all sixteen margins, all sixty-four corners, and
the exact minimum.  Forgery tests alter a source hash, Gram hash, ceiling, tube
hash, slab hash, maximality flag, nonclaim list, and an extra field; each altered
packet is rejected.

The six independent cross-action contractions and the full B76-to-B75 source
chain are named deferred tests.  A nondeferred run therefore proves the direct
Gram and one-tick certificate but does not claim those expensive replays were
executed.  A full run includes them.

B77 certifies exactly (1).  It does not infer failure, an opposite sign, or
maximality immediately to the right.  It does not change `Q_>3`, two-tail,
three-tail, flux, generic, B76 high, or local-tube mathematics, and it does not
turn this fixed-datum local theorem into a general Navier--Stokes result.
