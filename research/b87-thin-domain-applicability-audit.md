# B87 thin-domain applicability audit

## Verdict

The exact invariant support does identify the B56 datum with smooth periodic data on a much smaller
rectangular fundamental cell. A global strong solution on that quotient cell would lift to the
original `2*pi` torus. However, no theorem or corollary stated in the checked Iftimie--Raugel
source currently certifies the datum:

- with either genuinely thin horizontal mean direction, the non-mean `H^{1/2}` norm is
  `2.48836783...e7`; every relevant theorem compares it with an unspecified constant that the
  proof requires to be sufficiently small;
- neither choice makes the mean velocity component in the thin direction vanish, so the extra
  mean-component condition does not disappear; and
- averaging in the original `z` direction gives a favorable four-mode non-mean part, but `z` is
  the long side, not one of the two thin sides, and the remaining mean conditions again require
  non-explicit constants of enormous size.

This is an applicability no-go, not a counterexample to a thin-domain theorem. It does not prove
that the datum is singular, that no other thin-domain estimate can apply, or that a direct explicit
reworking of the Iftimie--Raugel proof cannot close.

## Source and exact-data locks

The local primary source is the gzip-compressed single TeX file `nsfinal.tex`, despite its `.tar`
suffix:

```text
/tmp/iftimie-raugel-9908002.tar
compressed SHA-256   bc8da4035f9d7710f88806fd415d14f2c034f62e5cd9a2b90a58557a83613f4c
decompressed SHA-256 6363e29bbb3dc95548ded7c4e499847567fd6cbe96183adc00fb11e3c3b15d1b
```

The exact norm scout is

```text
/tmp/b87_thin_domain_norms.py
SHA-256 07f6d3ff2221664d3af5ff67b497daddcb1bc356f81c34fe5b3f255fb1a289b2
```

It reconstructs the sealed B56 field from
`tests/test_b56_attenuated_two_scale_launch.py`, SHA-256
`18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d`, and rejects any mode outside
the lattice before computing a norm. The run took 0.21 seconds wall time, used 62,864 KiB maximum
RSS, and reported zero swaps.

The `/tmp` scout and its hash are retained here as historical computation provenance. They are not
a repository-owned theorem executable, a maintained verification command, or part of the theorem
test chain. The exact identities and outward intervals needed for this audit are recorded below.

For all outward displays the scout uses the rational bounds

```text
103993/33102 < pi < 104348/33215
```

and rational `10^-24` square-root brackets. No floating comparison is used to decide a theorem
hypothesis.

## Exact fundamental cell

The horizontal frequency lattice is

```text
Lambda=B Z^2,

B=[[-46,  9],
   [  9, 46]],

B^T B=2197 I,             |det B|=2197.
```

The horizontal translation lattice is `2*pi B^(-T)Z^2`. Since `B` is symmetric and
`B^T B=2197I`, an orthogonal basis of the fundamental physical cell is

```text
ell_1=(2*pi/2197)(-46,9,0),
ell_2=(2*pi/2197)(  9,46,0),
ell_3=(0,0,2*pi).
```

Thus, after an orthogonal rotation, the quotient torus has periods

```text
(epsilon,epsilon,2*pi),

epsilon=2*pi/sqrt(2197)
       in [0.13404938931426466,0.13404938935307312],

V_cell=(2*pi)^3/2197
       in [0.11290405703482627,0.11290405713288640].
```

The Iftimie--Raugel Fourier convention at decompressed source lines 261--281 uses actual periods
`l_1,l_2,epsilon` and orthonormal Fourier coefficients. Repository raw coefficients therefore
acquire the exact volume factor `V_cell` in every squared `L2`-based norm.

The support invariance under heat, convolution, and Leray projection makes restriction to this cell
sound. Orthogonal rotation preserves the Navier--Stokes equation and divergence. Conversely, a
global strong solution on the cell lifts periodically to the original torus.

There are two symmetric geometric choices for the source's thin coordinate:

```text
thin b_1=(-46,9,0),       Omega=(0,epsilon)_(b_2) x (0,2*pi)_z,
thin b_2=(  9,46,0),       Omega=(0,epsilon)_(b_1) x (0,2*pi)_z.
```

For each fixed choice, `Omega` is a legitimate periodic rectangle and `epsilon<1`. But the source
constants depend on the fixed base domain. Because the other short direction is part of `Omega`,
the paper supplies no two-thin-directions uniform constant as the index varies.

## Exact mean/non-mean norm ledger

All norms below are the source's volume-integrated seminorms on the quotient cell. `M` averages in
the named direction, and `u_3` means the velocity component along that thin direction after the
orthogonal rotation.

For either horizontal thin direction, exactly four signed vertical shear modes lie in `Mu_0` and
the other 40 signed launch modes lie in `(I-M)u_0`. The common values are

| quantity | exact coefficient-space squared sum | outward physical norm |
| --- | --- | ---: |
| `||Mu_0||_2` | `170/81` | `[0.48678448213598674,0.48678448234737925]` |
| `|Mu_0|_1` | `194/81` | `[0.52001171716091710,0.52001171738673901]` |
| `|(I-M)u_0|_1` | `17755356293581988782550511501138591954102527355729200/427555687296074263476914554547283` | `[2.1653251784172792e9,2.1653251793575997e9]` |
| `|(I-M)u_0|_(1/2)` | exact finite radical sum in the scout | `[2.4883678300605208e7,2.4883678311411273e7]` |

The exact serialized ledgers differ only in the component split:

```text
thin b_1 digest 9971b5eab0eda413ef44ff1f5143c4a63507926c27a9ec0fe0623b21a97a5566
thin b_2 digest c3edb0ee589e07f1cc5528b8b6af36af75825d4e67e78e1c8735e77e5af65180
```

| component quantity | thin `b_1` outward norm | thin `b_2` outward norm |
| --- | ---: | ---: |
| `|M tilde(u_0)|_1` | `[0.09984828515143121,0.09984828519479164]` | `[0.51033567966287063,0.51033567988449058]` |
| `||M(u_03)||_2` | `[0.47772671526809640,0.47772671547555545]` | `[0.09346827037854059,0.09346827041913042]` |
| `|M(u_03)|_1` | `[0.51033567966287063,0.51033567988449058]` | `[0.09984828515143121,0.09984828519479164]` |

In particular, neither `M(u_03)` is zero. Theorem 2's additional product cannot be discarded in
either horizontal orientation.

For comparison, averaging in the original long `z` direction puts the 40 planar modes in the mean
and only the four shear modes in the non-mean part:

```text
vertical-mean ledger digest
98886b721ebea2da04ea0fd50313d2c0eda1e8ec7d6314827d0489ba144e18d4
```

| quantity | outward physical norm |
| --- | ---: |
| `||Mu_0||_2` | `[2.9175141265538696e5,2.9175141278208385e5]` |
| `|Mu_0|_1` | `[2.1653251784172792e9,2.1653251793575997e9]` |
| `|M tilde(u_0)|_1` | `[2.1653033936171465e9,2.1653033945574579e9]` |
| `||M(u_03)||_2` | `[5.1332110305131789e2,5.1332110327423425e2]` |
| `|M(u_03)|_1` | `[9.7129747188959438e6,9.7129747231139299e6]` |
| `|(I-M)u_0|_(1/2)` | `[0.49810656493078775,0.49810656514709706]` |
| `|(I-M)u_0|_1` | `[0.52001171716091710,0.52001171738673901]` |

Here the proposed thin thickness would be `2*pi`, whereas the actual thin sides both have length
`epsilon`. One can formally choose a large `epsilon_0` in theorem statements, or uniformly rescale
the entire solution, but then the base domain and all theorem constants change. This does not
turn the long direction into the paper's controlled small-thickness limit.

## Theorem-by-theorem applicability

The datum is smooth, real, divergence free, periodic, and has zero total mean. The forcing is
exactly zero. All regularity and forcing hypotheses therefore pass. The obstructions are the
quantitative size hypotheses.

### Preliminary small-data statement

Source lines 495--504 recall the standard sufficient condition

```text
||A^(1/4)u_0||_2 <= C epsilon^(1/2)
```

for zero forcing. The constant `C` is independent of `epsilon` but is not given. No exact
comparison is possible. The horizontal non-mean ledger already has `H^(1/2)` norm
`2.488...e7`, so thinness alone is not this criterion.

### Theorem 1 and the periodic improvement

Theorem 1 is at source lines 566--606. Its periodic improvement at lines 625--637 removes the
separate limitation on `||Mu_0||_2`, but for zero forcing retains

```text
|(I-M)u_0|_(1/2)^2
 exp[K_*^(-1) epsilon^(-1)||Mu_0||_2^2] <= K_*.             (T1)
```

For either horizontal direction, the factor before the exponential is at least
`6.1919744573e14`; since the exponential is at least one, a necessary condition is

```text
K_* >= 6.1919744573e14.
```

The exact exponential coefficient is approximately `1.767700198/K_*`. The scalar equality in
`(T1)` occurs diagnostically at `K_*=6.1919744604e14`.

For the long-`z` mean, the prefactor is about `0.2481101500`, but the exponential coefficient is
about `1.3547091583e10/K_*`; the corresponding scalar equality is approximately
`K_*=6.2577827337e8`.

The theorem never supplies `K_*`. Its proof repeatedly requires it to be sufficiently small
(for example source lines 1862, 2006, and 2020). Neither orientation is checkable, and the stated
conclusion is in any case a global solution unique among weak Leray solutions rather than the
explicit `C([0,infinity);V_p)` strong conclusion of Corollary 2.

### Theorem 2

Theorem 2 is at source lines 781--814. With zero forcing, the first conditions require

```text
|Mu_0|_1 <= k_1 epsilon^(-1/2),
|(I-M)u_0|_(1/2) <= k_2,
```

and its additional condition reduces to

```text
A_0 ||M(u_03)||_2 <= k_5,

A_0=|M tilde(u_0)|_1
    +epsilon^(-1/2)|(I-M)u_0|_(1/2)^2.                     (T2)
```

The outward ledgers imply these necessary lower sizes for the theorem constants:

| mean direction | required `k_1` | required `k_2` | required `k_5` |
| --- | ---: | ---: | ---: |
| thin `b_1` | `>=0.1903906205` | `>=2.4883678300e7` | `>=8.07934707e14` |
| thin `b_2` | `>=0.1903906205` | `>=2.4883678300e7` | `>=1.58074182e14` |
| long `z`, formally `epsilon=2*pi` | `>=5.427665317e9` | `>=0.4981065649` | `>=1.111495928e12` |

The proof explicitly chooses `k_1,k_2` small enough to establish the dissipative inequality
`C_1|w|_(1/2)+C_2 epsilon^(1/2)|v|_1<nu/2` at source lines 2541--2561, and chooses all constants
small enough again at lines 2714--2724. The source gives no numerical values for `C_1,C_2` or
`k_i`. The displayed requirements therefore cannot be verified. In particular, the smaller
thin component in the `b_2` orientation improves `k_5` by about a factor five but does not touch
the common `k_2` obstruction.

### Corollaries 1 and 2

Corollary 1 is at source lines 851--883. Optimizing its allowed `0<=beta<=1/2` for either
horizontal mean still requires

```text
k_0 >= 2.4883678300e7
```

from the non-mean `H^(1/2)` condition. Its `k_0` is non-explicit.

Corollary 2 at lines 888--903 is the clean stated global strong-solution result. Its replacement
condition uses the non-mean `H1` norm. The best horizontal choice `beta=1/2` still requires

```text
k_0 >= |(I-M)u_0|_1 epsilon^(1/2)
    >= 7.92785221e8.
```

Again, `k_0` is not provided. The corollary therefore does not certify this datum.

### Theorem 3

Theorem 3 at source lines 2808--2846 refines the mean thin-component estimate with an `L^q` norm,
but it retains the same non-mean condition
`|(I-M)u_0|_(1/2)<=k_2(q)`. Its proof says all six constants must be sufficiently small at source
lines 3039--3088. Without explicit constants it cannot overcome the common horizontal value
`2.488...e7` and supplies no applicability result here.

## Conclusion and exact nonclaims

The quotient-cell reduction is exact and potentially useful for deriving a new anisotropic
estimate. It is not, by itself, a thin-domain regularity theorem. The checked paper proves
conditional large-data results whose constants are independent of the one declared thickness but
depend on the fixed base geometry and are not numerically exposed. Our lattice is thin in two
directions simultaneously, and treating one short direction as part of the fixed base hides the
same index in those unknown constants.

Therefore:

- no stated Iftimie--Raugel theorem or corollary currently yields global strong regularity for the
  exact 44-mode datum;
- neither horizontal mean direction passes a checkable theorem gate;
- vertical averaging is not an application of the small-thickness mechanism and also fails every
  checkable quantitative gate; and
- a promotion would require a new proof that tracks explicit constants for this exact rectangular
  base, or a different theorem with explicit anisotropic thresholds.

This report makes no claim of maximality, no claim that global regularity is false for the datum,
no arbitrary-data continuation claim, no blowup claim, and no Clay Millennium claim.
