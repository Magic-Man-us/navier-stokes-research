# B76: a mean-zero multiplier gap extends the local two-cutoff window

## Exact result and scope

Retain the sealed B75 fixed datum, common dilation `L_c=4394`, two cutoff charts, Taylor center
through `c_4`, exact Gram enclosure, local scalar tube, and diagnostic interval formulas.  B76
specializes the B69 mixed finite-center/adapted-Hilbert estimate to the fact that the zero Fourier
mode is absent from the sealed center.  This gives the exact multiplier

```text
delta = 1/[4(L_c+1)^2] = 1/77,264,100,
kappa = 1-delta = 77,264,099/77,264,100.                 (1)
```

Only the finite-center degree-five-and-higher stretching remainder is multiplied by `kappa`.
Every B75
state-transfer, flux-transfer, joint-Gram, `K_2`, `K_3`, center-two-tail, and lattice-three-tail
formula is deliberately unchanged.

The resulting certificate extends the common two-chart interval to

```text
1/500,000,000 <= s <= 12,281,092,071,034,950/10^21.      (2)
```

On an 11-slab gap-free extension joined exactly to B75, both charts pass the eight ordered gates
`X,P,T,G,H_gamma,P2,D,-F` and all 32 B65 corner inequalities.  All computations use one exact
terminal radius supplied by a 256-row rational local tube.

This is a local theorem for one fixed datum and two fixed charts.  The multiplier gap is
specialized to the sealed mean-zero finite center.  It is not an arbitrary-center estimate, and
the B75 transfer enclosure is unchanged.  The adjacent statements below assess only the `T` lower
enclosure.  No opposite-sign or continuum-optimal endpoint theorem is claimed.  No crossing,
recurrence, open-ball, or P1 conclusion is proved.  No arbitrary-data continuation or blowup
exclusion is proved.  No global regularity theorem is claimed, and no Clay Millennium problem
solution is claimed.

## Locked predecessor

B76 is defined against these exact B75 bytes:

| source | SHA-256 |
| --- | --- |
| `proofs/b75-local-tube-window.md` | `8b486b7055c72a066a5d8529bf9c68219e7806bc77e39b53736359ce72b194de` |
| `tests/test_b75_local_tube_window.py` | `0f03e1fd4fb88f7e71df2102c46a5d6860b2a31bc5b6115d92c30a2c2298997b` |

The executable first verifies these hashes and then calls B75's source-lock validator.  Its
deferred test invokes B75's full transitive certificate.  Thus the datum, Fourier normalization,
Taylor coefficients, Gram data, cutoff charts, local-tube proof, and all earlier source locks are
inherited rather than silently reconstructed under new conventions.

For an independently visible mean-zero check, the executable rebuilds `c_0,c_1,c_2,c_3` and
finds supports

```text
44, 658, 7,478, 58,142
```

with respective canonical signed-field digests

```text
2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608,
d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df,
1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555,
585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a.
                                                                    (3)
```

Their zero Fourier modes are absent.  The sealed `c_4` support and digest are

```text
341,258,
20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64. (4)
```

The `c_4` lock is inherited transitively from B67.  Structurally, every Taylor coefficient has
zero mean: periodic incompressible Navier--Stokes conserves the spatial mean, and differentiating
the coefficient recurrence does not create a zero mode.  Equations (3)--(4) lock this statement
to the finite center actually used here.

## Mean-zero mixed multiplier lemma

Write the normalized mode lengths for one finite-center mode `p`, one adapted-Hilbert tail mode
`q`, and output mode `k=p+q` as

```text
a=|p|_2/L_c,  b=|q|_2/L_c,  r=|k|_2/L_c.                (5)
```

After the B69 direct covector calculation, the scalar multiplier that remains after the input and
output adapted-Hilbert weights is

```text
N/[(1+r^2)(1+b^2)],
N=a|r^2-b^2|+b|r^2-a^2|+r|a^2-b^2|.                    (6)
```

For the first summand, the triangle inequality gives `|r-b|<=a`, hence

```text
a|r^2-b^2| <= a^2(r+b).                                 (7)
```

Put `s=r+b`.  Since

```text
(1+r^2)(1+b^2) >= 1+(r+b)^2/2 = 1+s^2/2,
3s^2-8s+6 = 3(s-4/3)^2+2/3 > 0,                         (8)
```

we have, for every `s>=0`,

```text
s/(1+s^2/2) < 3/4.                                      (9)
```

Therefore the contribution of (7) to (6) is at most `3a^2/4`.  The other two summands retain the
B69 bounds

```text
[b^2/(1+b^2)] [(r+a)/(1+r^2)] <= a+1/2,
[r^2/(1+r^2)] [(a+b)/(1+b^2)] <= a+1/2.                 (10)
```

Combining (7)--(10) proves

```text
N/[(1+r^2)(1+b^2)] <= 3a^2/4+2a+1.                     (11)
```

Now set `x=|p|_1/L_c`.  Then `a<=x`.  Because the center is mean-zero, every retained center mode
has `p` a nonzero integer vector and consequently `x>=1/L_c`.  Thus

```text
3a^2/4+2a+1
 <=3x^2/4+2x+1
 =(1+x)^2-x^2/4
 <=[1-1/(4(L_c+1)^2)](1+x)^2
 =kappa(1+x)^2.                                         (12)
```

The last implication is equivalent to `x/(1+x)>=1/(L_c+1)`.  This is the only step that uses
mean zero.  If `p=0`, it is unavailable; B76 expressly excludes a zero center mode and makes no
claim for a general finite center.  Such a center must use B69's constant-one estimate.

The estimate permits `q=0` or `k=0`.  When `q=0`, the corresponding curl factor is zero and the
formula remains defined.  At `k=0`, the norm estimate uses the same contractive auxiliary
zero-output projection convention as B69, after which the exact signed zero-output records cancel
and the zero coefficient is deleted.  The complex cross-product map and the Leray projection both
have operator norm one.  Hermitian reverse modes already occur in the signed convolution sum, so
there is no extra factor of two.

Let

```text
M_2(A)=sum_p (1+|p|_1/L_c)^2 |A_p|.                     (13)
```

For each fixed `p`, translation `q -> p+q` is a bijection of the Fourier lattice and hence an
`l2` isometry.  Cauchy--Schwarz therefore closes the adapted input and dual output after (12), and
Minkowski sums over the finite signed center support.  The component box magnitude used in the
sealed moment majorizes the complex Euclidean magnitude.  The specialized B69 lemma is

```text
|D^2 S(A)[B,e]|
 <= kappa L_c^3 M_2(A) ||B||_B ||e||_B,                 (14)
```

for this finite mean-zero center `A`.  The finite moments used by the executable are upward-rounded
positive Wiener sums.  Multiplication of such an upper bound by the positive rational `kappa`
preserves the inequality; no subtraction or downward rounding is introduced.  The physical
`L_c` powers and the factor `1/6` below are inherited from the locked B69 cubic polarization and
the scaling `S(L_c v)=L_c^3 S(v)`.

## The sole changed high remainder

For the degree-four finite center `p_4(s)=sum_(i=0)^4 c_i s^i`, let `M_i=M_2(c_i)`.  B69's
finite-center degree-five-and-higher stretching remainder is

```text
rho_T^B69(b)
 = (L_c^6/6)
   sum_(0<=i,j,k<=4, i+j+k>=5) M_i M_j M_k b^(i+j+k).   (15)
```

This is an ordered sum of exactly 90 ordered triples.  For every triple, the first coefficient
`c_i` is mean-zero, so (14) gives the same uniform `kappa` term by term.  The factor `1/6`
already belongs to the locked cubic polarization and is unchanged.

B76 replaces only this component by

```text
rho_T^B76(b)=kappa rho_T^B69(b).                         (16)
```

The other four entries of B70's analytic high-error quintet are byte-for-byte unchanged.  At the
B76 endpoint, the old value, new value, improvement, old five-entry row, and new five-entry row
have fraction digests

```text
old T high: 79dc5ece5fd8b76a4038c60a85f70d5c114fe4c006eb2e2da731b64f90dd90bf
new T high: feb1a1c8bb93ad6c6de8b6fd2277e3d232a4bff3e6e659c8fc7731f57e2e9ab0
improvement:8325b77913ce32d8a4a904b3b085d2f91f0330bf183daea0550ac6b0eb235919
old row:     1f20d530596faa0167f82f1504a48378b10b9b7401a56e885368212ba95e1ffa
new row:     905fdcdf68c055c35bfb5923f70434ec9e7e65258c7a717bbd7930ce9045660c. (17)
```

The improvement is exactly the old `T` high remainder divided by `77,264,100`.

For emphasis, B76 does not multiply any radius-dependent transfer by `kappa`.  Rebuilding the
unchanged B75 transfer formulas at the new endpoint and terminal radius gives chart digests

```text
high: 24f49d62b012b9ca9ca6abdc22e5fc69582cf25def6856d6e7917aeb304b819b
low:  08a2514d17e0fc31e74549d16759ba87cd4fbac80ddbd93dfdcb695d068e64ad. (18)
```

This conservative separation prevents the mean-zero center lemma from being applied to terms for
which its hypotheses were not proved.

## Exact 256-row tube

At the endpoint in (2), B76 rebuilds B75's exact local supersolution with 256 rows and radius
quantization `Q=10^40`.  It retains B75's complete-square field, exact integer bisection, strict
lower-neighbor/root bracket, branch lock, positive residual margin, positive slope margin,
first-exit argument, epsilon removal, and posterior integrated-dissipation compactness proof.
The new endpoint tube has terminal radius

```text
R_* = 217580077151863075181595819407433
      /400000000000000000000000000000000000000.          (19)
```

Its exact fingerprints are

```text
terminal radius: 345b506f97226c9123bd965387777d5191a9030bf9bec8576e2249b0c353337a
ordered rows:    7a61e28a7ffb4d5a5bf1be50c2fd96dedf91e05f69b44b86bcba4b5cd40e216c
row margins:     4f27372300f791b66df1675a1e2ae047fc3f1fbf6a71a40d243c652ecc020465
slope margins:   0083be7a8cdb8760499653c7604a4f0306f9268a56cdce398dee020f765f48e1
parameters:      9602400592e24251e614ae8b9f623bffa77c2c9f94b22fcfbe0d35e2c86c93ed. (20)
```

Every row has a nonpositive lower-neighbor residual and a strictly positive selected residual;
all root brackets and scalar-field branches are locked, and every exact slope margin is positive.
The first-exit proof gives `Y(s)<=R_*` over the whole interval, so this one radius may be used on
every diagnostic slab below.  B76 does not infer this tube from decimal integration.

## Gap-free two-chart schedule

In units of `10^-21`, the B76 extension is

```text
[12281092031359765,12281092063099913],
[12281092063099913,12281092069447943],
[12281092069447943,12281092070717549],
[12281092070717549,12281092070971470],
[12281092070971470,12281092071022254],
[12281092071022254,12281092071032411],
[12281092071032411,12281092071034443],
[12281092071034443,12281092071034849],
[12281092071034849,12281092071034930],
[12281092071034930,12281092071034946],
[12281092071034946,12281092071034950].                   (21)
```

The first left endpoint is exactly B75's endpoint; consecutive slabs share exact endpoints; and
the final right endpoint is (2).  For each of the 11 domains and each chart, the executable forms
the five primitive intervals from the exact center polynomial, the B76 high quintet, and the
unchanged B75 transfers using the single radius (19).  It verifies the ordered margins

```text
X=enstrophy_lower,
P=palinstrophy_lower,
T=stretching_primitive_lower,
G=signal_lower,
H_gamma=minimum of the 32 B65 vertex values,
P2=two-cutoff palinstrophy lower,
D=2 energy_lower P_lower-X_upper^2,
-F=negative flux upper,                                       (22)
```

where the executable's exact tuple order is `X,P,T,G,H_gamma,P2,D,-F`.  All eight are positive,
and all 32 B65 corner values are positive, for both charts on every slab.  Thus there are 22 slab
ledgers and 704 checked corner values.  Canonical ordered-fraction digests are

```text
schedule margins: 8b3e69a022d7ee4baa2af265ca2e1bd69e3a3f585683135b9d5ca68e5ed40992
schedule corners: 2a88045d310702ad55852d5d2b8d2092fa12452b56693ff1c3f792ebcbc9bc60
endpoint margins: 60c2afb51d53ee53ed4682e4fa568e82691e5adf72bc8caf0be58b47edec8acc
endpoint corners: 944a6f53ca86ff4bde574b27fc6813484c5d182b2bc199a1bc83cfa57af256e6. (23)
```

The endpoint digests are separate exact point-box checks in both charts.

## Narrow adjacent boundary

Let

```text
H_*   =12,281,092,071,034,950/10^21,
H_adj =12,281,092,071,034,951/10^21,
H_next=12,281,092,071,034,952/10^21.                    (24)
```

The adjacent and next-point comparisons do not reuse (19): the executable independently rebuilds
the complete 256-row tube at the horizon being assessed.  At `H_adj`, the terminal-radius and row
digests are

```text
49fdd747c90a0cf83a4f98b7eb3ca763585baed31c71bbeea9774117af2e842f,
e916dc951c083680307a9769064b5cf8b2a985171bf36a3c94aa85f612d01617. (25)
```

There are three deliberately narrow facts:

1. On the positive-width adjacent slab `[H_*,H_adj]`, the `T` lower enclosure is equal in the two
   charts and negative.  Its single common-fraction digest is
   `214d74c8a704be09b9fa22a6f8c037e10bc2da356f698c32745302789c33ccee`.
2. At the point box `[H_adj,H_adj]`, using the same independently rebuilt adjacent tube, the `T`
   lower enclosure is equal in the two charts and positive.  Its digest is
   `d80f841e921876d0353b95490e3c5747cb329612d8e15816da61ba71af6f8be0`.
3. At the next point box `[H_next,H_next]`, after rebuilding that point's own tube, the `T` lower
   enclosure is equal in the two charts and negative.  Its digest is
   `b661cc022ed1401d386f699d88e7cac16a515110bfddef382a619b235f7cab9c`.

The positive point enclosure at `H_adj` does not close a positive-width interval ending there.
Accordingly B76 ends at `H_*`; it does not call `H_adj` a rejected point and does not assert that
`H_*` is a maximal passing point.  At `H_adj` and `H_next`, every gate other than the stated `T`
lower enclosure and every corner value is unassessed.  A negative lower enclosure does not prove
the exact diagnostic has the opposite sign.  These facts establish only the boundary of this
frozen grid, tube, transfer, and interval-enclosure construction.

## Executable validation and truth boundary

The companion executable is
[test_b76_mean_zero_multiplier_gap_window.py](../tests/test_b76_mean_zero_multiplier_gap_window.py).
It:

- locks the two B75 source hashes and invokes B75's source validator;
- reconstructs the nonzero-mode center prefix and the exact multiplier ledger;
- verifies the constant `3/4`, the positive quadratic minimum `2/3`, `delta`, and `kappa`;
- reconstructs the old and new high rows while proving all B75 transfers unchanged;
- rebuilds every exact row of the endpoint and boundary tubes;
- reconstructs the 11 slabs, both charts, eight margins, and 32 corners per chart/slab;
- independently rebuilds the adjacent slab, adjacent point, and next-point `T` enclosures; and
- rejects source, multiplier, high-row, tube, schedule, boundary, scope, and extra-field forgeries
  through frozen, extra-forbidden Pydantic v2 certificate models.

The nondeferred tests establish the B76-local locks and certificate.  The explicitly deferred test
replays B75's full transitive source certificate; a run that omits it is not a full transitive
replay.  Neither the executable nor this proof changes the fixed datum, claims a Wiener norm for
the tail, applies the multiplier gap to a zero-mode center, or enlarges the theorem beyond (2).
In particular, it contains no global regularity theorem and no Clay Millennium problem solution.
