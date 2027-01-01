# No monomial weight gives the normal residual a universal derivative sign

## Scope

This note gives an exact statewise obstruction for the moving normal residual

```text
h_perp=P_(span{Y,Z})^perp grad_E^T log(S/D)
```

at the production threshold. The natural desingularized energy

```text
F=(1/2)S^2||h_perp||_E^2
```

has both exact derivative signs. More generally, five explicit positive-stretching rank-three
states prove that no fixed real exponents `(p,q)` make

```text
J_(p,q)=S^p D^q ||h_perp||_E^2
```

have a universally nonnegative or universally nonpositive threshold derivative.

This is a finite exact family of instantaneous states. It gives no one-trajectory persistence
theorem, continuation estimate, finite-time blowup construction, global regularity theorem, or
solution of the Clay Millennium problem.

## Weighted derivative and moving projector

Use coefficient-sum Parseval, `Lambda=-Delta`, and normalized real, mean-zero,
divergence-free fields satisfying

```text
(v,v)_E=1,
N(v)=P(v cross curl v),
S=(v,N(v))_E>0,
D=(v,Lambda v)_E>0.
```

At the production threshold the normalized shape velocity is

```text
V=3Z/2,
Y=N/(2S)-v/2,
Z=N/S-Lambda v/D.
```

Let `L(a,b)=aY+bZ`, `G=L*L`, `alpha=G^(-1)L*h`, and

```text
h_perp=h-L alpha,
h=grad_E^T log(S/D).
```

Direct differentiation of `G alpha=L*h` gives

```text
alpha_tau
 =G^(-1){L_tau^*h+L^*h_tau-G_tau alpha},

(h_perp)_tau
 =h_tau-L_tau alpha-L alpha_tau.                         (1)
```

The last term in (1) vanishes only after pairing with `h_perp`. Thus

```text
R=(1/2)d_tau||h_perp||_E^2
  =(h_perp,h_tau-L_tau alpha)_E.                         (2)
```

The executable proof constructs both fields in (1), applies the sphere tangent projection, and
checks exact field equality before checking the shortened scalar identity (2). The frame is never
frozen.

Define

```text
C_0=2R,
C_p=||h_perp||_E^2 S_tau/S,
C_q=||h_perp||_E^2 D_tau/D.                             (3)
```

Since `S,D>0`, ordinary differentiation gives

```text
d_tau J_(p,q)
 =S^p D^q [C_0+pC_p+qC_q].                              (4)
```

The positive prefactor means the affine bracket `C_0+pC_p+qC_q` controls the sign for every real
pair `(p,q)`. In particular,

```text
F_tau=(1/2)S^2(C_0+2C_p).                               (5)
```

## Exact Fourier reconstruction through the directional 3K domain

For a raw rational field `w`, put

```text
Q_w=(w,w)_E,
v=w/sqrt(Q_w).
```

The normalized coefficients can be algebraic when `Q_w` is not a square, but every scalar below
is reconstructed exactly with `Fraction` arithmetic. Writing `A_w=grad_E S(w)`, the rational
scaled fields are

```text
h_bar=sqrt(Q_w)h
     =Q_w A_w/S(w)-2Q_w Lambda w/D(w)-w,

Y_bar=sqrt(Q_w)Y
     =Q_w N(w)/(2S(w))-w/2,

Z_bar=sqrt(Q_w)Z
     =Q_w N(w)/S(w)-Q_w Lambda w/D(w).                   (6)
```

All Gram matrices, projection coefficients, rates, and weighted brackets follow rationally from
(6); no numerical square root enters the certificate.

If `K=-K` is the occupied support, `grad_E S` has dual support in `K union (K+K)`. This is not the
full domain for the derivative. For `M=supp(V)`, the Hessian action

```text
(H_S[V],xi)_E=D^2S[V,xi]
```

has dual support in `K+supp(V)`. At the threshold, `M` is contained in
`K union (K+K)`, so the derivative reaches through `3K`. The executable reconstruction uses

```text
K union M union (K+M),                                  (7)
```

evaluating two transverse integer vectors and both real phases at every positive representative.
It asserts that no derivative mode lies outside (7). It also retains every mode missing from the
smaller base domain and proves that its pairing with `h_perp` is exactly zero. This orthogonality
explains why a base-domain scalar replay can accidentally agree; it is not used to truncate the
field.

## The natural desingularized energy has both signs

The positive witness is the four-representative field `w_+` with conjugates at negative modes:

```text
(1,0,0) -> (       0,      -1+i,    -1+3i),
(0,1,0) -> (   -1-3i,          0,      3+i),
(1,1,0) -> (       0,          0,     -1-i),
(0,0,1) -> (   -3+3i,       3+3i,         0).             (8)
```

It has

```text
Q_w=144, S(w)=8, D(w)=152.
```

Its base domain has 17 positive representatives and 68 real directions. The complete
directional domain has 41 positive representatives and 164 directions. The exact derivative has
80 signed modes: 32 in the base domain and 48 restored modes. Their residual pairing is zero.
The full moving projector gives

```text
F_tau=124021795513/87723866400>0.                         (9)
```

The negative witness `w_-` is

```text
(1,0,0) -> (          0,       2-2i,      -1-3i),
(0,1,0) -> (       2+4i,           0,       4+2i),
(1,1,0) -> (      -5-2i,        5+2i,       3-2i),
(0,0,1) -> (       4+3i,         1+i,           0),
(0,2,1) -> (          10,       -4-3i,        8+6i).     (10)
```

Here

```text
Q_w=2704=52^2, S(w)=4, D(w)=11988.
```

The base and directional domains contain respectively `25/100` and `66/264`
representatives/directions. The exact derivative has 128 signed modes, split into 46 base modes
and 82 restored modes with zero residual pairing. Direct projector differentiation agrees as a
field and scalar. Exact arithmetic gives

```text
C_0
=-139346856249159510592887403067604231006636548576
 /15778903924631944373755373772525,

C_p
=33708911175557167802407358438297296
 /7634119210375628025,

C_q
=-29539076408838097505959388392
 /415990095881741039835,

F_tau
=-800498865674245757518778733880153631
 /21333078106102388793317265340453800
<0.                                                         (11)
```

Equations (9) and (11) prove that multiplying by `S^2` does not restore a derivative sign.

## Five exact half-plane witnesses

The following table lists the raw invariants and complete support counts. `base` is the number of
positive representatives in `K union (K+K)`, `directional` is the number in (7), and `restored`
is the number of signed derivative modes outside the base domain.

| witness | `Q_w` | `S(w)` | `D(w)` | base | directional | derivative | restored |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 1250 | 396 | 4694 | 22 | 56 | 110 | 68 |
| B | 4740 | 190 | 22540 | 33 | 93 | 182 | 120 |
| C | 304 | 48 | 476 | 22 | 54 | 108 | 64 |
| D | 11726 | 180 | 57066 | 33 | 96 | 188 | 126 |
| E | 526 | 310 | 922 | 22 | 54 | 108 | 64 |

All five have `S,D>0`, contain the coordinate-axis modes, and therefore have lattice rank three.
Every coefficient is transverse and conjugates make the fields Hermitian.

### Witness A

```text
(1,0,0) -> (       0,       4-3i,          3i),
(0,1,0) -> (    4-4i,           0,       3+4i),
(1,1,0) -> (    4+2i,       -4-2i,          -i),
(0,0,1) -> (   -1-3i,       -4+4i,           0),
(2,1,0) -> (    3+2i,       -6-4i,        1+4i).         (12)
```

For a nonnegative bracket, A requires

```text
p >=
645994683162157254147390011965156951
/323365484560617858055832581150157050
+(3736844280/1548723458897)q.                             (13)
```

### Witness B

```text
(1,0,0) -> (          0,       -1-4i,        1-4i),
(0,1,0) -> (         4i,            0,       -3+2i),
(1,1,0) -> (      -4-2i,        4+2i,        1-3i),
(0,0,1) -> (        -2-i,          1-i,            0),
(0,1,2) -> (      -10+5i,        6-2i,       -3+i),
(0,2,1) -> (     -10-10i,        2+3i,       -4-6i).     (14)
```

B requires

```text
p <=
17597705810955509365907167439433204142385
/8771992579362341827288570695521933449482
-(193526685/4154290377181)q.                              (15)
```

### Witness C

```text
(1,0,0) -> (       0,       2+2i,       1-3i),
(0,1,0) -> (   -1-3i,           0,         4-i),
(1,1,0) -> (     -2i,          2i,       4+3i),
(0,0,1) -> (    1-2i,          4i,           0),
(1,0,1) -> (     2-i,           0,        -2+i).         (16)
```

C requires

```text
p >=
2061026195292102968900474
/1009857414805578169355341
-(328320/342564467)q.                                     (17)
```

For A and B to hold simultaneously, exact comparison forces

```text
q<=926944970688385832465296823672586960530121398934222975786354212438614633940969
  /271366419853082656726418994970443097493658916863344739246219218939892197653125.
                                                               (18)
```

For C and B to hold, exact comparison instead forces

```text
q>=20427391710480004766000173026468650808980480158129952027228571073
  /535486823821604292367817693436341083313485508729349264355093650.
                                                               (19)
```

The right sides of (18) and (19) are approximately `3.41584` and `38.1473`; exact cross
multiplication proves the first is smaller. Hence no real `(p,q)` makes all three A--C brackets
nonnegative.

### Witness D

```text
(1,0,0) -> (          0,        2-2i,       -2+i),
(0,1,0) -> (      -4-4i,            0,       1+2i),
(1,1,0) -> (       4+3i,        -4-3i,       3-4i),
(0,0,1) -> (         -4,         -4-i,            0),
(0,1,2) -> (        -20,        -6+2i,        3-i),
(1,0,2) -> (      16+16i,            6,       -8-8i).    (20)
```

For a nonnegative bracket, D requires

```text
p <=
363490748370116449007905336704356051131679
/180743795313326903300978934199537414403704
-(22612770/239468405017)q.                                (21)
```

### Witness E

```text
(1,0,0) -> (       0,        3-4i,       -3i),
(0,1,0) -> (   -3-2i,            0,        -2),
(1,1,0) -> (   -3-3i,        3+3i,      3+2i),
(0,0,1) -> (     -2i,         -3-i,           0),
(0,1,1) -> (    4-4i,          -3i,          3i).        (22)
```

E requires

```text
p >=
50375044749914577217529551933
/36254645323574826514060776419
-(189557250/15184530023)q.                                (23)
```

For universal nonpositivity, every inequality (13), (15), (17), (21), and (23) reverses. The
reversed D and A constraints force

```text
q>=512645923960555708114188911715301425545194339243058537823005471203730946527153923
  /96210141341592853445927765342384811223790913457393894746343687671676333636830000,
                                                               (24)
```

while reversed D and E force

```text
q<=-350185488064366856316865288735578800046226221405984380932458854394072107549
  /6979517969174365059645916216880305736150720174299550602919115332365478240.
                                                               (25)
```

The exact bounds are approximately `5.32840` and `-50.1733`, respectively, and are incompatible.
Thus no real `(p,q)` makes D, A, and E all nonpositive.

Combining the two contradictions proves: for every fixed real exponent pair `(p,q)`, at least one
of A--E has positive derivative and at least one has negative derivative. No monomial in `S` and
`D` makes the moving normal-residual energy derivative one-sided on all positive-stretching
rank-three states.

## Critical dilation law

For a positive integer `n`, define

```text
(U_n f)_hat(nk)=n^(-1)f_hat(k).
```

Exact Fourier covariance gives

```text
S(U_n v)=S(v),
S_tau(U_n v)=S_tau(v),
D(U_n v)=n^2D(v),
D_tau(U_n v)=n^2D_tau(v),

||h_perp(U_n v)||_E^2=||h_perp(v)||_E^2,
R(U_n v)=R(v).                                           (26)
```

Consequently all three coefficients in (3), and hence the affine sign bracket in (4), are
invariant. The weighted quantity and derivative obey

```text
J_(p,q)(U_n v)=n^(2q)J_(p,q)(v),
(J_(p,q))_tau(U_n v)=n^(2q)(J_(p,q))_tau(v).              (27)
```

Their signs are invariant for every real `(p,q)`. Only `q=0` is critical in magnitude under this
integer dilation. Allowing a power of `D` therefore cannot repair the exact sign obstruction.

## Reproducibility and truth boundary

The executable certificate is
[test_weighted_normal_residual_monomial_obstruction.py](../tests/test_weighted_normal_residual_monomial_obstruction.py).
It reconstructs all seven fields from the literal coefficients above, adds conjugate modes,
checks transversality and rank, rebuilds the moving projection and its direct derivative, evaluates
the full direction-dependent domain through `3K`, and proves every displayed fraction by exact
rational arithmetic.

The result excludes a complete two-parameter family of statewise Lyapunov candidates. It does not
control one trajectory for a macroscopic interval, establish decay of another functional, or
provide a continuation mechanism. It proves neither blowup nor global regularity and does not
solve the Clay Millennium problem.
