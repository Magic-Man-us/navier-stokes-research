# B250 draft: exact injectivity of the B249 trial

## Status

B250 proves that the 153 columns of the exact-dyadic B249 trial are linearly
independent over `C` in two independent ways.  First it extracts one 153 by
153 minor, clears its dyadic column denominators, and exhibits a nonzero
determinant in a finite field.  Second it accumulates four basis Grams exactly
and proves the quantitative coercivity bound

\[
 \lambda_{\min}(U^*D_QU)>21{,}808{,}271.
\]

This is an exact algebraic theorem about the archived finite trial.  It does
not certify the finite-head action, the B249 sampled lower matrix, or the full
adjoint kernel.

## 1. Frozen minor

Let `U` be the B249 trial.  For archive row `r` and column `c`, write

\[
 U_{r,c}=2^{\varepsilon_{r,c}}z_{r,c},
 \qquad
 z_{r,c}=q_{r,c,0}+i q_{r,c,1}\in\mathbb Z[i],
 \tag{1}
\]

where

\[
 \varepsilon_{r,c}=e_{\lfloor r/4096\rfloor,c}.
\]

Freeze the following 153 zero-based archive rows, in increasing order:

```text
3223, 3394, 4046, 4305, 5675, 5753, 6224, 6565, 10082, 10459,
11926, 12475, 13898, 14734, 18643, 18969, 19873, 20942, 23096,
25576, 26564, 27739, 30502, 32366, 34498, 34586, 36935, 37011,
38416, 38791, 39992, 41474, 41690, 42001, 42706, 43049, 46112,
46349, 48305, 49187, 50607, 53145, 53225, 54312, 55670, 56559,
57068, 57156, 57913, 58664, 59785, 60195, 60220, 60347, 60350,
61935, 64979, 65150, 67248, 68630, 69280, 70257, 71058, 73329,
75032, 78809, 82291, 82794, 82927, 84267, 85061, 87673, 89773,
91490, 92647, 93222, 93602, 94035, 94164, 94857, 97064, 97750,
98117, 98522, 101506, 101828, 103043, 105931, 106171, 106381,
109307, 109682, 111095, 114197, 115307, 127508, 131428, 132209,
135299, 135350, 137059, 138357, 139499, 142959, 145882, 148811,
150970, 156068, 156735, 158676, 161467, 170765, 175685, 175704,
180539, 180898, 182569, 186761, 189525, 189739, 190791, 193655,
195969, 196527, 196831, 206469, 206922, 211998, 220730, 220733,
221829, 224222, 224740, 227604, 229403, 230958, 231781, 240911,
243167, 248960, 250822, 253642, 255464, 256488, 257176, 259811,
261553, 263819, 264030, 264491, 265213, 266282, 268058
```

The normative identity of this selection is the SHA-256 of

```text
B250-selected-row-indices-v1\0
|| ASCII(B249 archive SHA-256) || \0
|| raw little-endian int64 row-index bytes,
```

namely

```text
3f38534a6200f77a300021cdc22b030316133104725fd97e6c51312f741b3d26.
```

The row-index, selected-mode, selected-numerator, and selected-exponent raw
hashes are respectively

```text
02d5ec8ef7bf2c5824536ab03ce27d707c2c330fb52c56b723c67019451eb379
096ac54bb9997895bd8356604caceae6455183c7fab411d1b1ab4fc5d04efbd0
00c9c34f87e37b0f9ea5c4006670ab14b14b7a64209c72586866e2874eff52a2
0cd6f74a2e02ce24c638da145d75cabf2fd40874a81567133e4e328bf116ed01.
```

These hashes are reconstructed directly from the sealed B249 archive.  The
randomized search that first found the rows is not part of the proof.

## 2. Exact denominator clearing

For every column define

\[
 E_c=\max\left(0,-\min_{r\in R}\varepsilon_{r,c}\right),
 \qquad
 A_{r,c}=2^{\varepsilon_{r,c}+E_c}z_{r,c}.
 \tag{2}
\]

The reconstructed shifts satisfy

```text
22 <= E_c <= 62,
sum_c E_c = 5985,
0 <= epsilon_(r,c) + E_c <= 59.
```

Thus `A` is a Gaussian-integer matrix and

\[
 A=U_R\operatorname{diag}(2^{E_1},\ldots,2^{E_{153}}),
 \qquad
 \det U_R=2^{-5985}\det A.
 \tag{3}
\]

The clearing-shift and cleared-exponent raw hashes are

```text
70c17f190dda44f74522b112a9f76cb9cd89211ad644d8df2a61b11acea46df0
5ce600c0e9b31797e9739a3af93489d95adc36a1ff6ce8680d9b25147b973ecd.
```

## 3. Finite-field determinant

Take `p=65519`.  Exhaustive trial division through
`floor(sqrt(p))=255` proves that `p` is prime, and `p=3 mod 4`.  Therefore

\[
 \mathbb F_p[t]/(t^2+1)
 \tag{4}
\]

is a field: `-1` is not a square modulo `p`.

Exact Gaussian elimination on the reduction of (2) in (4) gives

\[
 \det(A\bmod p)=34161+421t.
 \tag{5}
\]

Its norm residue is

\[
 34161^2+421^2=61215\pmod p,
\]

so (5) is nonzero.  The reduction map from `Z[i]` to (4) sends zero to zero;
hence `det A` is nonzero in `Z[i]`.  Equation (3) then gives

\[
 \det U_R\ne0.
\]

Consequently

\[
 U:\mathbb C^{153}\longrightarrow\mathbb C^{271616}
\]

is injective and has complex column rank 153.  Because all entries are in
`Q(i)`, the same column rank holds over `Q(i)`, and the rational realification
has rank 306.

One prime is logically sufficient.  Repeating the same exact elimination at
two other primes congruent to 3 modulo 4 gives

```text
p = 65479: det = 2872 + 32696 t, norm = 16292
p = 99991: det =  398 + 32920 t, norm = 82355.
```

These extra residues detect implementation or input corruption; they do not
strengthen the mathematical implication of (5).

## 4. Exact weighted Grams

For one 4,096-row archive block write

\[
 U_{a,c}=2^{e_{b,c}}(x_{a,c}+iy_{a,c}).
\]

For a nonnegative integer row weight `w`, the unscaled block Gram is the exact
Gaussian-integer matrix

\[
 S^{(w)}_{b,cd}=\sum_{a\in b}w_a\left[
 x_{a,c}x_{a,d}+y_{a,c}y_{a,d}
 +i(x_{a,c}y_{a,d}-y_{a,c}x_{a,d})\right].
 \tag{6}
\]

The normative replay evaluates (6) with signed-int64 matrix products.  The
archive bounds are

```text
|q| <= 32766
n^2 <= 17424
m^2 <= 262144
2 D_Q = 2 n^2 + 2 m^2 - 5 <= 559131
rows per block <= 4096.
```

The worst whole-block complex-entry bound is

\[
 2(4096)(32766)^2(559131)
 =4{,}917{,}567{,}943{,}581{,}990{,}912<2^{63}-1.
 \tag{7}
\]

Cauchy--Schwarz applies to every partial dot product, while each scalar
product is below `2^50`; hence all signed-int64 products and partial sums are
exact and cannot overflow.  The largest observed exact block energy is only

```text
23,496,786,035,540,292 < 2^55.
```

After every block, its upper triangle is promoted to Python integers before
the dyadic shift is applied.  All four matrices use the common representation

\[
 G=2^{-125}N,
 \qquad N\in\mathbb Z[i]^{153\times153}.
 \tag{8}
\]

The matrices are

\[
 G_0=U^*U,\quad
 G_n=(nU)^*(nU),\quad
 G_m=(mU)^*(mU),\quad
 G_D=U^*D_QU.
\]

At the common scale the exact identity

\[
 G_D=G_n+G_m-\frac52G_0
 \tag{9}
\]

is integral because every numerator of `G_0` is even.  A separate direct
accumulation using the integer weight `2D_Q` and one extra factor `2^-1`
agrees entry for entry with (9).

The canonical encoding consists of the magic bytes
`B250-exact-weighted-Gram-v1\0`, a NUL-terminated matrix name, the big-endian
header `>hHHI` containing exponent `-125`, dimension `153`, signed-integer
width `32`, and upper-entry count `11781`, followed by row-major upper-triangle
real and imaginary numerators as signed 32-byte big-endian integers.  The
largest observed numerator uses 174 bits.  The exact hashes are

```text
G_0  769b9265eaccffc9aab80dd5cbfd4b3eafc0ea911fe35d22b8633c59c7710d09
G_n  72170439b19630e5587495ef57b2deca19b0d24101e0501d906f7cb4ff0be52d
G_m  cce7db0c65395cef4b78b447748c452a7b444f0d49e4a8b599a2a9a20d522c1a
G_D  f4d9e41ebfd42a2157d78f7f8bafbe8200232efe9c131923a0271c9aed2e4e8c
all  22bd48c7c3ef3c2b60fdaaf00500d80675e0da4c869e233efd19c625110a4d33.
```

Exact integer square-root ceilings applied to the Frobenius bounds give

```text
||U||             <=  11548624847419943215306114 / 2^64
||n U||           <= 245068159919026054927061423 / 2^64
||m U||           <= 354489514289563105080003604 / 2^64
||D_Q^(1/2) U||   <= 428367838872297201049456266 / 2^64.
```

No floating-point number is used in these upper bounds.

## 5. Exact coercivity by dyadic congruence

The repository stores a 153 by 153 Gaussian-integer matrix `P_Z` and defines

\[
 P=2^{-32}P_{\mathbb Z[i]}.
\]

The little-endian int64 real/imaginary array has raw SHA-256

```text
d7a9938d3375198af57a8e7a99152527aca4fb979212a433e384eedae6a2a5f2
```

and its 374,672-byte NPY container has SHA-256

```text
97f7b50bed70ba01a19cafc408021b18482d1b14f65db4957a599e6ba11ac972.
```

The eigensolver that located `P` is not part of the replay or proof.  Define
exactly

\[
 B=P^*G_DP=2^{-189}B_{\mathbb Z[i]},
 \qquad
 S=P^*P=2^{-64}S_{\mathbb Z[i]}.
 \tag{10}
\]

For a Hermitian Gaussian-integer matrix, replace every off-diagonal magnitude
by the exact upper bound `|Re|+|Im|`.  Gershgorin then gives

\[
 \lambda_{\min}(B)\ge L2^{-189},
\]

where

```text
L = 17111592783167941954347941144978797875555805246539583500703585424
```

is strictly positive.  The same exact row-sum calculation gives

\[
 \|P\|_2^2\le U_P2^{-64},
\]

with

```text
U_P = 18446744540326797869.
```

Positivity of `B` forces `P` to be invertible: a nonzero vector in the kernel
of `P` would have zero `B` quadratic form.  For arbitrary `y`, write `y=Px`.
Then

\[
 y^*G_Dy=x^*Bx
 \ge L2^{-189}\|x\|^2
 \ge \frac{L}{U_P}2^{-125}\|y\|^2.
 \tag{11}
\]

Exact integer comparison yields

\[
 \boxed{\lambda_{\min}(G_D)
 \ge \frac{L}{U_P2^{125}}
 >21{,}808{,}271.}
 \tag{12}
\]

Thus `G_D` is positive definite and the B249 trial is injective.  This proof
is quantitative and independent of the modular-minor proof above.

## Scope boundary

B250 proves exact injectivity, four exact basis Grams, exact norm upper bounds,
and a quantitative coercivity floor for this one archived finite trial.  It
does not direct the finite-head action Gram or source cross, certify the solve
or final 8 by 8 lower matrix, or decide the full adjoint kernel, source
compatibility, a stationary root, a trajectory, Navier--Stokes regularity, or
the Clay problem.
