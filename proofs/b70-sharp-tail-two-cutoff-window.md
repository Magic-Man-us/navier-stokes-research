# Sharp low-branch tail and the two-cutoff window

## Result and source boundary

This packet keeps the exact B57 quartic center and every B69 diagnostic
enclosure, but replaces B57's deliberately coarse state-tail closure by a
sharp finite-center coefficient, a factor-one ordered residual, and a
low-branch Riccati first-exit argument. The B69 proof and executable bytes are
locked at

```text
af7136b879d71147bdf06ef692c42fb6629902243a9b8203f494871f73fa7107
c736e247a83de503b7f4ffe179d53294fac5bd72e37a837e1d092304e821bfed.
```

For the one sealed Taylor datum and the two sealed cutoffs, all six required
enclosures `X,P,T,G,H_gamma,P2` are strictly positive on the gap-free common
window

```text
[2e-9, 8.387602469384266e-6].                         (A)
```

The theorem is an enclosure theorem for this fixed datum. The terminal number
is the last accepted point on the frozen `1e-21` grid, not a continuum-optimal
time.

## Normalized equation and factor-one residual

Put `L_c=4394`, let `P_k` be the transverse orthogonal Fourier projector, and
use the normalized bilinear term

```text
Q(a,b)=L_c^-1 P(a cross curl b).                         (1)
```

Here `curl` in (1) uses the integer Fourier multiplier, so the displayed
`L_c^-1` is essential. At a nonzero output mode the projector is an `l2`
contraction. At output mode zero we use the harmless convention `P_0=I` for
the estimate. Thus the zero mode is covered by the same contractive bound; it
is not deleted from the majorant and no undefined projector is invoked.

Write `rho_p=|p|_1/L_c` and `rho_q=|q|_1/L_c`. The triangle inequality gives

```text
(1+|p+q|_2^2/L_c^2)|q|_2/L_c
 <=(1+rho_p+rho_q)^2(1+rho_q)
 <=(1+rho_p)^2(1+rho_q)^3.                               (2)
```

Consequently, for the stored weighted Wiener majorants,

```text
||B Q(a,b)||_2 <= M_2(a) M_3(b).                         (3)
```

The Taylor sum is ordered: the pair `(i,j)` and, when different, `(j,i)` are
already separate entries. There is no symmetry multiplier. Exact recurrence
cancels degrees zero through three, and (3) yields

```text
rho_d=1_(d=4)M_(4,4)+sum_(i+j=d)M_(2,i)M_(3,j),          (4)
                                                        4<=d<=8.
```

Thus (4) has factor one, not B57's old safety factor three. The `L_c^-1` from
(1) has already been consumed by `|q|/L_c` in (2); dividing (4) by `L_c` a
second time would be wrong.

## Rounding-corrected sharp finite-center coefficient

Each stored moment is an upward sum rounded mode-by-mode on scale `10^40`.
If coefficient `c_n` has locked support count `S_n`, define the rigorous lower
bound

```text
L_(j,n)=max{0,M_(j,n)-S_n/10^40}.                         (5)
```

For `w=1+rho`, the exact commutator multiplier is bounded by

```text
f(rho)=2w^3-(11/2)w^2+9w-11/2
      =2rho^3+(1/2)rho^2+4rho.                           (6)
```

Positive coefficients in the first line of (6) use upper moments and negative
coefficients use the lower bounds (5). Therefore the executable defines

```text
kappa_n=2M_(3,n)-(11/2)L_(2,n)+9M_(1,n)-(11/2)L_(0,n),   (7)
mu(s)=sum_(n=0)^4 kappa_n s^n.
```

This direction of rounding is forced: using the stored upward value in either
negative term would not be an upper bound. The locked support tuple is
`(44,658,7478,58142,341258)`. The canonical digests of the 25 lower moments,
the five `kappa_n`, and the five factor-one residual moments are respectively

```text
9db0fd7388754f256bfc62e92c79f2aa1d4ff198aae9e979ff5d42b3ba5695c9
2d60476752a2ceeb63fa9bafa47dd9d1de166535f27eae51d6107517236b06c5
a88f123dfaee300e555955ed2fc1d5ddca51fd8e6048a6179eb80dd2642f0432.
```

## Integrated low-branch Riccati closure

Let

```text
Y=||(I+Lambda/L_c^2)e||_2,
Z=||(Lambda/L_c^2)^(1/2)(I+Lambda/L_c^2)e||_2,
C_N=8,238,605/2.                                         (8)
```

The finite-center error inequality before B57's coarse absorption is

```text
(1/2)(Y^2)' + Z^2
 <=mu(s)Y^2+C_N Y^2 sqrt(Y^2+Z^2)+d(s)Y.                 (9)
```

Since `sqrt(Y^2+Z^2)<=Y+Z^2/(2Y)` for `Y>0`, the low branch
`C_NY<2` gives

```text
(1/2)(Y^2)' +(1-C_NY/2)Z^2
 <=mu(s)Y^2+C_NY^3+d(s)Y.                               (10)
```

Define the exact integrated quantities

```text
I_mu(H)=integral_0^H mu(s)ds
       =sum_(n=0)^4 kappa_n H^(n+1)/(n+1),
F(H)=integral_0^H d(s)ds
    =sum_(d=4)^8 rho_d H^(d+1)/(d+1),                    (11)
p_H(R)=F(H)-[1-I_mu(H)]R+C_N H R^2.                      (12)
```

For every horizon used in the certificate, the executable brackets the lower
positive root of (12) by 256 exact rational bisections. It selects the upper
bracket endpoint `R`, and checks exactly

```text
R<2/C_N,             p_H(R)<0,
1-C_N R/2>0.                                             (13)
```

Suppose a first exit from `Y<R` occurred by time `H`. Integrating (10), using
`Y<=R` before the exit, would give

```text
R <= I_mu(H)R+C_N H R^2+F(H),
```

or `p_H(R)>=0`, contradicting (13). This proves the uniform low-branch radius.

For the division-free approximation, put
`Y_epsilon=(Y^2+epsilon^2)^(1/2)-epsilon`. The regularized energy inequality
has the same right side plus a term tending uniformly to zero. Strictness of
`p_H(R)<0` leaves room to choose `epsilon` small, so the same first-exit
argument bounds `Y_epsilon`. The finite-dimensional/Galerkin estimates and
the positive dissipation coefficient in (13) give the usual weak compactness;
lower semicontinuity and strong convergence on finite modes recover `Y<=R`
for the sealed strong solution. No tail Wiener norm is assigned in this
passage.

The digest of all 20 exact radius ledgers is
`3908d6ae5aaaf980e260d36852ca6575e8544880fd54d965d24e8927c20dfd54`.

## Gap-free two-cutoff schedule

The following table records the exact decimal rendering of the rational slab
partition. Every right endpoint is evaluated with its own sharp radius; both
cutoffs pass all six required gates on every row.

| slab | left | right |
| ---: | ---: | ---: |
| 1 | 5.967410282212458e-6 | 8.004006004e-6 |
| 2 | 8.004006004e-6 | 8.333866894e-6 |
| 3 | 8.333866894e-6 | 8.380205911e-6 |
| 4 | 8.380205911e-6 | 8.386586813e-6 |
| 5 | 8.386586813e-6 | 8.387463051e-6 |
| 6 | 8.387463051e-6 | 8.387583332e-6 |
| 7 | 8.387583332e-6 | 8.387599842e-6 |
| 8 | 8.387599842e-6 | 8.387602108e-6 |
| 9 | 8.387602108e-6 | 8.387602419e-6 |
| 10 | 8.387602419e-6 | 8.387602462e-6 |
| 11 | 8.387602462e-6 | 8.387602468e-6 |
| 12 | 8.387602468e-6 | 8.387602469e-6 |
| 13 | 8.387602469e-6 | 8.387602469331521e-6 |
| 14 | 8.387602469331521e-6 | 8.387602469377026e-6 |
| 15 | 8.387602469377026e-6 | 8.387602469383272e-6 |
| 16 | 8.387602469383272e-6 | 8.387602469384129e-6 |
| 17 | 8.387602469384129e-6 | 8.387602469384247e-6 |
| 18 | 8.387602469384247e-6 | 8.387602469384263e-6 |
| 19 | 8.387602469384263e-6 | 8.387602469384265e-6 |
| 20 | 8.387602469384265e-6 | 8.387602469384266e-6 |

The executable uses exact `Fraction` endpoints rather than the displayed
decimals, proves every adjacent endpoint identical, and joins slab 1 exactly
to the B69 endpoint. It retains B69's cutoff-specific affine flux transfer,
mixed-Hilbert stretching transfer, center-high remainder, exact primitive
polynomials, and 32-vertex `H_gamma` lemma; only the state-tail radius is
replaced. The terminal point box is independently reconstructed and all its
required margins are positive.

The aggregate accepted-schedule radius, six-margin, and 32-corner fingerprints
are, respectively,

```text
3908d6ae5aaaf980e260d36852ca6575e8544880fd54d965d24e8927c20dfd54
10e18e980cf80d0a854208ff13c42b4e605332fb342fe29df966d1e8a15db793
3384d73bf31c5bffdfecce41ca79bcff146748f2a56fc0d1a5fd8718362de3c1.
```

At the endpoint the exact radius is
`1.0007788159524414...e-7`, `I_mu=0.2495159566423763...`, and the retained
dissipation coefficient is `0.7938744660750034...`; these decimals only
display exact fractions. Its full radius-ledger digest is
`b2b9fa60f0783320c192509386b09baf6bea59a874263a53a4a8149bbbf34125`.
The combined two-chart margin and corner digests are

```text
33f956e969ad6c2f497e55052f3e5d9f9898b043eab5ae400239469ba4ba00dd
a2a58f2f4703ac3f7b827427809348d910a7461e7ee937c6eeb7d701df248333.
```

## Frozen-grid truth boundary

At the next frozen-grid point

```text
8.387602469384267e-6,
```

the low chart retains positive `X,P,T,G,H_gamma,P2`. The high chart retains
positive `X,P,T,G,P2`, but the high-cutoff H_gamma lower enclosure is negative. The
combined margin and corner digests are

```text
8f4e58a35998feaf2ae1b4001a9a13fa2fadd930168826eed66d5c0ffbe82e08
d3da0c866e11875465d8f996daf073ef5cf6d61132226c991746e36db5313df4.
```

This classifies the actual first failed enclosure on the frozen grid. An
enclosure failure is not an opposite-sign theorem for the exact solution. The
word “first” is grid-relative; no continuum maximality is claimed.

## Scope

The certificate proves a longer fixed-datum, two-cutoff local sign window and
a sharper state-tail closure. It proves no crossing, recurrence, open-ball, or
`P1` conclusion and no arbitrary-data continuation or blowup exclusion. It
does not solve the global continuation problem; no global regularity theorem
is proved, and there is no Clay Millennium problem solution.
