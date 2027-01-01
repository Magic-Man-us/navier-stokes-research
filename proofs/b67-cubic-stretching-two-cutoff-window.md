# Cubic stretching two-cutoff window through `3.637404e-6`

## Exact local theorem

Fix the B57--B66 datum, viscosity, sharp cutoffs, and normalized clock

```text
u(0)=u_*+(1/9)D_2u_*,       L_c=4394,
q_low=8788,                  q_high=17576,       s=L_c^2t.       (1)
```

B66 certifies both cutoff charts through `s=3.604849e-6`. B67 retains its
energy, enstrophy, palinstrophy, and cutoff-flux enclosures. It replaces only
the stretching transfer by extracting the cubic Taylor covector. The seven
contiguous extension slabs, in picoseconds of normalized time, are

```text
[3604849,3630872], [3630872,3636097], [3636097,3637143],
[3637143,3637352], [3637352,3637394], [3637394,3637402],
[3637402,3637404], all times 1e-12.                         (2)
```

On every slab in (2), for both cutoffs, the exact lower enclosures of `X`,
`P`, `T`, `G`, `H_gamma`, and P2 are positive. The first endpoint in (2) is
the B66 endpoint, so the resulting common window is

```text
[2e-9,3.637404e-6].                                        (3)
```

Here `H_gamma=P G-X^2T`. Positivity of `X`, `T`, and `H_gamma` implies
`Gamma_q=P G/(X^2T)>1` on (3). This is a fixed-datum, finite-time, two-cutoff
local theorem.

## Sealed source and coefficient prefix

The executable refuses to construct B67 if either committed B66 source file
changes:

| source | SHA-256 |
| --- | --- |
| `proofs/b66-affine-flux-two-cutoff-window.md` | `2742fa6a270dedaf17cfeefeed29b2aa5ed6259cf497bea4762f8e7b167cf168` |
| `tests/test_b66_affine_flux_two_cutoff_window.py` | `bcf55044f8c18d388b59a49d8c2b050960b498b2cf856164c9fe1967f7fe1c72` |

It reconstructs the complete B66 Pydantic certificate before use, retaining
all transitive locks. The first four normalized Taylor coefficients are
independently rebuilt and compared with hard B67-local support and digest
literals:

| coefficient | signed support | field digest |
| --- | ---: | --- |
| `c_0` | `44` | `2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608` |
| `c_1` | `658` | `d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df` |
| `c_2` | `7,478` | `1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555` |
| `c_3` | `58,142` | `585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a` |

The historical scratch B66 result digest is recorded for provenance only. It
is expressly not a theorem dependency; the committed B66 bytes above are the
source.

## Cubic stretching covector

Let `S(v)` be the cubic stretching primitive used throughout B60--B66 and

```text
p_4(s)=c_0+s c_1+s^2 c_2+s^3 c_3+s^4 c_4.                 (4)
```

Since `DS(v)[e]` is quadratic in `v`, the coefficient of `s^3` is

```text
g_3[e]=D^2S(c_0)[c_3,e]+D^2S(c_1)[c_2,e].                 (5)
```

The two mixed products in the quadratic expansion each occur twice, while the
repository definition of `D^2S` already contains both orders. Consequently
(5) has unit coefficients and no factor of two. A seven-node exact polynomial
interpolation independently recovers the same coefficient on a small witness;
the nonzero value is `-533492/5`.

For a pair of Fourier modes `p,q`, put `k=p+q`, `u=a_p`, `v=b_q`,
`J_pu=i p cross u`, and `J_qv=i q cross v`. Collecting all six trilinear
placements gives the unprojected direct-L2 pair contribution

```text
C(p,q)
 =(|k|^2-|q|^2)(v cross J_pu)
 +(|k|^2-|p|^2)(u cross J_qv)
 +(|p|^2-|q|^2)J_k(u cross v),                            (6)
```

followed by the transverse Fourier projector `P_k`. There is no division by `|k|^2`
other than the denominator internal to `P_k`; in particular this is
not an inverse-Laplacian Riesz conversion.

Equation (6) is applied to every ordered pair in
`supp(c_0) x supp(c_3)` and `supp(c_1) x supp(c_2)`. The exact inventory is

```text
44*58142 = 2,558,248 pairs,
658*7478 = 4,920,524 pairs,
total    = 7,478,772 pairs.                                (7)
```

There are 702 zero-output pair records. Their vector sum is checked to vanish
before zero is discarded. The `c_1+c_2` support envelope is contained in the
`c_0+c_3` envelope. After deleting zero, that envelope contains 437,880 signed
modes, 218,940 representative modes, and 875,760 real transverse directions.
Every pair in (7) is visited. Hermitian completion followed by exact
cancellation leaves 430,358 signed nonzero modes with digest

```text
6b17c51418c27df7842d512d2d374bb368260b9554152717e56ce6bc610c30bb. (8)
```

Every final coefficient is checked to be transverse, Hermitian, and inside
the complete envelope. Thus (8) is the full real direct-L2 covector, not a
sampled reconstruction.

## Adapted Hilbert constant and independent checks

The B57 state-tail estimate controls the adapted Hilbert radius. Insert its
weight once into the direct-L2 covector:

```text
gtilde_3(k)=L_c^2/(L_c^2+|k|^2) g_3(k),
K_3^2=||gtilde_3||_2^2.                                   (9)
```

The complete rational `K_3^2` is rebuilt. Its numerator has 2,427,048 bits
and digest

```text
f794c23f151f5d9e985cd149b43b1a073097a47cdad407426348b841eaebbfe3,
```

its denominator has 2,426,909 bits and digest

```text
7cb241d87ff73ea8780df73865a3770a8cca640314e5838c17f79e9e74d2d7ff,
```

and the canonical rational digest is

```text
9446e9dc0920df90514df0915f9d1cef6a4e5cf87a2fd63b73b94fe56f99f1fd.
```

Exact integer comparisons prove

```text
(793,324,980,405,253,813,936)^2 < K_3^2
                                  < (793,324,980,405,253,813,937)^2. (10)
```

The independent checks are as follows.

- A small exact field produces the complete 74-mode witness digest
  `ea2cde9dfa4c20ac786e89f4dcd824b144ffd354f0e0c1f9858fd8b392994974`.
  It agrees coefficientwise with the stock gradient derivative and also with
  the interpolation coefficient in (5).
- At 24 real directions from six large-field modes, the optimized pair lookup,
  a stock six-placement convolution, and pairing with (8) agree exactly. The
  ordered action digest is
  `7d5a96c96bdf14917e7b2aed998e16c71aedc5943faa2dad931937d7806bab70`.
- The stock fixed fields have supports 341,258 and 323,976. Four real
  directions at the outside mode `(1,2,4)` have zero lookup, stock action, and
  covector pairing.
- A primary 128-task construction and a differently partitioned 191-task
  replay produce byte-identical fields and norm rationals. The respective
  exact build wall times were 78.8340 and 81.0805 seconds; peak process-tree
  RSS was 17,812,084 and 17,739,260 KiB.

Completeness follows from the pair and envelope census, not from these sampled
actions or the digest alone.

## Cubic physical stretching transfer

At the right endpoint `b` of a slab, let

```text
A_0=M_(2,0),                 z_j=M_(2,j)b^j,
Z=z_1+z_2+z_3+z_4,          Z_ge_j=sum_(n=j)^4 z_n,
Y=Y_4(b).                                                   (11)
```

After extracting `g_0+s g_1+s^2 g_2+s^3 g_3`, the remaining normalized
cubic terms obey

```text
R_3(b)=6 A_0 Z_ge4 Y + 6 z_1 Z_ge3 Y + 3 Z_ge2^2 Y
      +3(A_0+Z)Y^2+Y^3.                                   (12)
```

The first term contains the unextracted `c_0,c_4` placements, the second the
`c_1,c_3` and `c_1,c_4` placements, and the third all remaining center-center-
tail placements of order at least four. The `3,1` final coefficients enumerate
the two-tail and three-tail placements. The physical transfer is

```text
epsilon_T(b)
 =L_c^3(Kbar_0+b Kbar_1+b^2 Kbar_2+b^3 Kbar_3)Y
  +L_c^6 C_lat R_3(b).                                    (13)
```

The executable proves the new radius is strictly smaller than the B66
stretching radius on every accepted right endpoint and at the right endpoint
`b=3.604850e-6` of B66's formerly rejected adjacent slab. At that latter
endpoint the exact improvement is

```text
L_c^6 C_lat(6 A_0 z_3Y+6 z_1z_2Y)-L_c^3b^3 Kbar_3Y > 0.    (14)
```

Its rational digest is
`d402c8357b013353435bd4104fa2717f0c41e0358bdd19cf579838bb9fe11bb5`.
The removed nonlinear radius exceeds the added cubic Hilbert radius by more
than `1e11`; the decimal scout ratio is about `9.50369e11`. The exact sign and
digest, not that rounded ratio, are certificate gates. All other primitive
transfer radii are bit-for-bit B66 values.

At the terminal accepted endpoint, the four one-tail subterms in (12) have
the following exact-rational digests and shares of their sum:

| term | digest | share |
| --- | --- | ---: |
| `6 A_0 z_4Y` | `9b17f009400a75edbce304ce13782d5eb1072de89cace24f9fe6c6bf62050396` | `80.3474680703%` |
| `6 z_1 z_3Y` | `448c8930ce2471f28977b4e5f6b456f2757876cfbc20e2071c6b7c06f761ed61` | `14.8726058786%` |
| `6 z_1 z_4Y` | `c5033903ad28ce1294ba3cd4bb4754d7242e8194048a6ecc7b82e4778fbf8357` | `0.0338741873%` |
| `3 Z_ge2^2Y` | `dfd0ce0548e6c77026ab06c96d1bb79ef8e129c97a8bc7e4e181c64b6274f169` | `4.7460518639%` |

Their exact sum has digest
`49979ef5dac7d840c4dab6580a896c717f3a08c04275372ded872496a753622e`.
This ranking is evidence for the next refinement; it changes no B67 theorem
boundary.

## Seven-slab exact reconstruction

For each slab in (2), the executable rebuilds the quartic central primitive
box, right-endpoint high-degree errors, all physical transfer radii, and the
B65 32-corner value of `H_gamma`. It checks `T_->0` before calling the vertex
lemma. Every accepted box has positive lower `X`, `P`, `T`, `G`, P2, and
positive vertex minimum. The ordered exact fingerprints are:

| slab (`e-12`) | high minimum digest / corner digest | low minimum digest / corner digest |
| --- | --- | --- |
| `[3604849,3630872]` | `29cd5994...aaa1f` / `04d62c88...b61c` | `099a2e1a...55be` / `86d728d0...abe2` |
| `[3630872,3636097]` | `0a0a8c39...77ec` / `0fcc169d...f64` | `b1e342b1...3f3d` / `0de16e7c...a9d` |
| `[3636097,3637143]` | `b8228501...952` / `2deb2f45...524f` | `6f832a4a...52b4` / `b1330bf4...430f` |
| `[3637143,3637352]` | `ac055862...6e94` / `46ab99a8...07a8` | `995b667e...0140` / `628f2c02...69e9` |
| `[3637352,3637394]` | `647fbef9...7694` / `747ca672...c413` | `083e5810...7594` / `0ff758f6...bcf2` |
| `[3637394,3637402]` | `bb4edae4...0d2e` / `3d454a5e...1b02` | `1ef411f5...980` / `b9a38928...6208` |
| `[3637402,3637404]` | `7744701f...23e` / `ead20754...cef0` | `b5ce7690...dc7` / `a04ce6a2...1450` |

The test freezes the full 64-hex digests, every exact corner value, minimizing
index, and minimizing vertex. The last accepted common stretching lower bound
is positive with digest
`937e46ed85d64d57d4005e7400554a9b4e9a4a5d6ba8b225ea35c83df9c932e0`.

## Adjacent prerequisite barrier

The same primitive construction is applied to `[3637404,3637405]e-12` and
to the degenerate box at `s=3.637405e-6`. At both cutoffs, `X`, `P`, `G`, and
P2 keep positive lower bounds, but `T` straddles zero. The rejected-slab and
point-box lower-`T` digests are respectively

```text
6cd38d81f93596eefc30b70eeb195ba05d3f35688e8c21602008851a9d3eff99,
c547c09e3f98e44364f4c0aaaf173230b1ec50c62c52c01e22c5982bbcd118ac. (15)
```

The B65 concavity/vertex lemma requires positive stretching. Accordingly,
H_gamma is unassessed on both rejected primitive boxes: neither model contains
a vertex ledger. Any raw rejected-H fields are quarantined and are not theorem
evidence. The point box is checked to lie inside the adjacent slab box, but
this is only a failure of the present stretching enclosure. It is not an
actual-trajectory sign statement, a no-repartition theorem, or an optimal
horizon claim.

## Support-only B68 inventory

The fifth hard-locked coefficient has 341,258 modes and digest
`20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64`.
The three order-four support components have the following exact inventories:

| component | pair count | zero records | signed envelope | representative envelope |
| --- | ---: | ---: | ---: | ---: |
| `c_0,c_4` | `15,015,352` | `44` | `1,864,210` | `932,105` |
| `c_1,c_3` | `38,257,436` | `658` | `1,840,408` | `920,204` |
| `c_2,c_2` | `27,963,981` | `3,739` | `1,774,590` | `887,295` |

Their union has 81,236,769 pair records, 4,441 zero-output records,
1,864,210 signed modes, and 932,105 representative modes; the latter two
component envelopes lie inside the first. This is a support-only B68
inventory. It gives no memory-safety proof: even an envelope-only estimate is
about 72.32 GiB before larger exact `Fraction` objects and merge overhead.
A chunked, memory-aware, low-worker prepass would be required. There is no g4 covector or horizon claim,
and a proposed 2,048-task partition remains a
hypothesis rather than a safety certificate.

## Fail-closed boundary and nonclaims

The executable uses frozen Pydantic v2 models with `extra="forbid"`. It
reconstructs source locks, literal coefficient fingerprints, the complete
covector and norm, stock actions, transfers, each accepted primitive/corner
ledger, the endpoint models, decomposition, resource provenance, and B68
support inventory. Synchronized mutations of those structures and of the
schedule and scope are rejected. Fraction mutations use typed certificate
fields rather than serialized string values.

The scout provenance digests, primary/replay field digest
`3b1f6d9e508e054f8c4003ce1911895605f14194fc500bc691362d66ee18ff7b`,
and primary/replay norm digest
`3801fb7cbffaad480d2b9f2080943ab0c7e5bca96ab1ebb47a81e608aa71b763`
are recorded. Those records audit the discovery run; the executable exact
reconstruction is the certificate.

B67 makes no sign claim outside the certified slab union, no Gamma crossing
or recurrence theorem, no open-ball theorem, no P1 or critical-Morrey bound,
no arbitrary-data continuation, no sub-picosecond optimality statement, no
blowup theorem, no global regularity theorem, and no Clay solution. It is only
the finite local two-cutoff certificate stated in (1)--(3).
