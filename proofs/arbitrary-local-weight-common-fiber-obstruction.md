# No positive `C^1` weight of `(S,D)` gives the normal residual a universal derivative sign

## Exact theorem and scope

Let `U` be an open subset of `(0,infinity)^2` containing both invariant points displayed in
(6) and (13), and let `Phi:U->(0,infinity)` be `C^1`. Here "local weight" means that the scalar
depends locally only on the current values `(S,D)`, not that its domain may omit one of the two
certified points.

Let

```text
e(v)=||h_perp(v)||_E^2
```

be the moving normal-residual energy at the production threshold. Define

```text
J_Phi(v)=Phi(S(v),D(v)) e(v).
```

Six explicit finite Fourier fields prove both of the following statements.

1. At one exact common `(S,D)` point, at least one of three states has
   `(J_Phi)_tau<0`.
2. At a second exact common `(S,D)` point, at least one of three states has
   `(J_Phi)_tau>0`.

Thus no positive `C^1` weight on such a domain, depending only on `(S,D)`, makes the threshold
derivative of the moving normal-residual energy universally nonnegative or universally
nonpositive.

This is a statewise obstruction. It does not address weights depending on other state variables
or history. It gives no one-trajectory persistence, macroscopic sign persistence, continuation
estimate, finite-time blowup construction, or global regularity theorem, and it does not solve the
Clay Millennium problem.

## The common-jet law

Use coefficient-sum Parseval, `Lambda=-Delta`, and normalized real, mean-zero,
divergence-free fields with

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

If `L(a,b)=aY+bZ`, `G=L*L`, and `alpha=G^(-1)L*h`, then

```text
h_perp=h-L alpha,
h=grad_E^T log(S/D).
```

The projector moves with the state. Direct differentiation of `G alpha=L*h` gives

```text
alpha_tau=G^(-1){L_tau^*h+L^*h_tau-G_tau alpha},

(h_perp)_tau=h_tau-L_tau alpha-L alpha_tau.             (1)
```

The last term in (1) vanishes after pairing with `h_perp`, but it is retained in the exact field
reconstruction. Put

```text
r_0=e_tau/e,
r_S=S_tau/S,
r_D=D_tau/D,

a=S partial_S log(Phi),
b=D partial_D log(Phi).                                 (2)
```

Ordinary differentiation gives the reduced exact law

```text
(Phi e)_tau/(Phi e)=r_0+a r_S+b r_D.                    (3)
```

In the earlier coefficient notation `C_0=e_tau`, `C_p=e S_tau/S`, and
`C_q=e D_tau/D`. Consequently

```text
r_0=C_0/e,
r_S=C_p/e,
r_D=C_q/e.                                              (4)
```

The division by the positive, state-dependent `e` in (4) is essential. The Farkas multipliers
below cancel the reduced rates `r_S,r_D`, not the unscaled `C_p,C_q`.

For several states at exactly the same normalized `(S,D)`, every fixed `Phi` supplies the same
finite real jet `(a,b)`. This common-jet fact is what turns the statewise data into an obstruction
for an arbitrary positive local `C^1` function.

## Exact Fourier reconstruction and complete derivative domain

For each raw rational field `w`, add conjugates at negative modes and put

```text
Q_w=(w,w)_E,
v=w/sqrt(Q_w).
```

All scalar calculations remain rational after the standard homogeneous rescaling. No floating
square root enters the certificate.

If `K=-K` is the occupied support and `M=supp(V)`, the base gradient domain is
`K union (K+K)`. The Hessian action in the directional derivative extends to `K+M`; at threshold,
`M` is contained in the base domain, so this reaches through `3K`. The executable certificate
uses the full direction-dependent domain

```text
K union M union (K+M).                                  (5)
```

At every positive representative it evaluates two transverse integer vectors and both real
phases. For each of the six states, the exact counts are

```text
occupied positive representatives:       6
base representatives / real directions: 29 / 116
directional representatives / directions: 77 / 308
signed derivative support:              154
base / restored signed derivative modes: 58 / 96
modes outside the directional domain:     0
restored-mode residual pairing:            0.
```

The Gram determinant and `e` are strictly positive for every state. Direct moving-projector
differentiation agrees both as a complete field and after scalar pairing.

Each field below contains `(1,0,0)`, `(0,1,0)`, and `(0,0,1)`, so its lattice rank is three.
Every displayed coefficient is transverse; conjugates make the field Hermitian.

## Common fiber excluding universal nonnegativity

The first three raw fields have the exact common invariants

```text
Q_w=13600,
S(w)=6052,
D(w)=63200.
```

After normalization,

```text
S(v)=89/(4000 sqrt(34)),
D(v)=79/17.                                             (6)
```

The positive representatives of `w_1` are

```text
(0,0,1) -> (       -1-i,       -1+2i,            0),
(0,1,0) -> (        -3i,            0,         4-2i),
(1,0,0) -> (          0,         2-2i,       -14+6i),
(1,1,0) -> (         6i,          -6i,         3+23i),
(2,1,0) -> (       -3+i,         6-2i,        -23+3i),
(2,1,1) -> (       2+2i,         9+6i,       -13-10i).  (7)
```

For `w_2` they are

```text
(0,0,1) -> (        -6i,           -i,            0),
(0,1,0) -> (       -4+5i,           0,         3+12i),
(1,0,0) -> (           0,       5-10i,           -2),
(1,1,0) -> (      -11+8i,       11-8i,       -12+6i),
(2,1,0) -> (        6+8i,     -12-16i,         6-8i),
(2,1,1) -> (         -10,       13-6i,         7+6i).   (8)
```

For `w_3` they are

```text
(0,0,1) -> (        1+4i,           -i,            0),
(0,1,0) -> (        5+3i,            0,       -14+7i),
(1,0,0) -> (           0,         19-i,       11-12i),
(1,1,0) -> (        3+5i,        -3-5i,        -11-i),
(2,1,0) -> (        11+i,       -22-2i,          1+i),
(2,1,1) -> (         -6i,        -7-4i,        7+16i).  (9)
```

Their exact reduced rate triples `(r_0,r_S,r_D)` are

```text
w_1:
r_0=485089752758450221675149203886322259141631483460672845
    /1140770087074368703571230149076981466861293434055078,
r_S=-2279482988814/10648540903,
r_D=-833988/2777245;

w_2:
r_0=-207744665627890537035756220080827577311505804637859067
    /36952904787261679508217143419065719187649629946633,
r_S=29889693741678/10648540903,
r_D=3199197/555449;

w_3:
r_0=-60797195803629944193436123935329092238319353481955967253
    /5361553568891789182188072467514103541770204527865054,
r_S=60255400385520/10648540903,
r_D=12049458/2777245.                                  (10)
```

Use the positive integer multipliers

```text
lambda^-=(33538326186808901482,
          1265874795627238386,
          640829432921631107).                          (11)
```

Exact rational arithmetic gives

```text
sum_i lambda^-_i r_S(w_i)=0,
sum_i lambda^-_i r_D(w_i)=0,

sum_i lambda^-_i r_0(w_i)
=-1636739643172098098259870371980281481997069239195114141333064092240324013904259216807187468134357778263870858187875826750017791581531275734162524523
 /13442874577105901678699854608522501475344025788820019081425609279237661718236306821896745744508172481324576930328714748833549306
<0.                                                         (12)
```

For any common jet `(a,b)`, multiplying the three brackets in (3) by (11) cancels both jet
terms and leaves (12). If all three brackets were nonnegative, their positively weighted sum
would be nonnegative, a contradiction. Therefore at least one state in this common fiber has
`(J_Phi)_tau<0` for every such weight `Phi`.

## Common fiber excluding universal nonpositivity

The second three raw fields have

```text
Q_w=13600,
S(w)=7176,
D(w)=63200,
```

and hence the exact common normalized point

```text
S(v)=897/(34000 sqrt(34)),
D(v)=79/17.                                             (13)
```

The positive representatives of `u_1` are

```text
(0,0,1) -> (           1,       -2-2i,            0),
(0,1,0) -> (        -1-i,            0,        -4-4i),
(1,0,0) -> (           0,           4i,         3+8i),
(1,1,0) -> (       10-4i,       -10+4i,      -18+12i),
(2,1,0) -> (        5+7i,      -10-14i,       -7-13i),
(2,1,1) -> (          -4,         17-i,         -9+i).  (14)
```

For `u_2` they are

```text
(0,0,1) -> (          i,            1,            0),
(0,1,0) -> (         -i,            0,        -1-2i),
(1,0,0) -> (          0,         5+2i,        13-2i),
(1,1,0) -> (      -7+2i,         7-2i,       20-12i),
(2,1,0) -> (         -6,           12,       17+11i),
(2,1,1) -> (        10i,        -3-4i,        3-16i).  (15)
```

For `u_3` they are

```text
(0,0,1) -> (        8+7i,         2+6i,            0),
(0,1,0) -> (         1+i,            0,           4i),
(1,0,0) -> (           0,         6-2i,        11-4i),
(1,1,0) -> (        -12i,          12i,        4+16i),
(2,1,0) -> (          6i,         -12i,       -4-20i),
(2,1,1) -> (           8,       -8-10i,        -8+10i). (16)
```

Their exact reduced rate triples are

```text
u_1:
r_0=-228776407276786924354356668151268170265487277138761434
    /30359711011407388300492854812885828404467910620477,
r_S=240186506822069/63627675111,
r_D=10642833/9330295;

u_2:
r_0=221529001672732953912838302669885812229524267644052
    /482729184549089349851689640492666134377618446175,
r_S=-14134624831279/63627675111,
r_D=-133739/287086;

u_3:
r_0=-958041046971293449524009056014876564819684294923484
    /230119783652743500413141408482327797261755696415,
r_S=398906407627778/190883025333,
r_D=12226247/1866059.                                   (17)
```

Use the positive integer multipliers

```text
lambda^+=(5940121349321696440,
          275454665038717247478,
          18551053361294880027).                        (18)
```

They satisfy

```text
sum_i lambda^+_i r_S(u_i)=0,
sum_i lambda^+_i r_D(u_i)=0,

sum_i lambda^+_i r_0(u_i)
=13015093628471101490764543668101768171377031420821698066896645094804225454194185786424249817598958837621019690100843595351485924322701723156
 /2948221029726515726943966467124551141448415724663688443911812023506016612225169219074669270663970681513320284432009175
>0.                                                         (19)
```

If all three brackets in (3) were nonpositive, their positively weighted sum would be
nonpositive. Equations (18)--(19) contradict that after the common jet cancels. Hence at least one
state in this fiber has `(J_Phi)_tau>0` for every such weight `Phi`.

Together, (12) and (19) prove the theorem stated above.

## Search provenance, not part of the proof

The exact theorem needs only the six literal fields and the rational replay. The witnesses were
located by the following deterministic search.

The six positive representatives were fixed at shells `1,2,5,6`:

```text
(1,0,0), (0,1,0), (0,0,1), (1,1,0), (2,1,0), (2,1,1).
```

Starting from shell coefficient energies `(600,400,600,400)`, the search used

```text
(E_1,E_2,E_5,E_6)
=(600,400,600,400)
 +t(15,-10,1,0)
 +u(24,-15,0,1).                                      (20)
```

Both variation vectors in (20) annihilate the shell weights `(1,2,5,6)` and their squares, so
`Q_w=13600` and `D(w)=63200` are preserved exactly. Gaussian-integer transverse coordinates were
generated with deterministic seeds and grouped by exact positive integer `S(w)`.

An initial `169 x 500=84500`-state sweep produced `40532` positive-stretching states, `15414`
exact `S` fibers, and one fiber whose reduced coefficient cone contained the origin. Exactification
gave the negative margin (12).

The widening used `169 x 2000=338000` deterministic states. It produced `162292` states with
`S>0`, `24568` exact `S` fibers, and five coefficient-cone candidates. All five were exactified;
all five had positive Farkas-weighted `r_0`. The first is the three-state certificate (13)--(19).

Earlier hostile stages searched whole-mode phase orbits, independent transverse-polarization
phases, shell-preserving coefficient permutations, and three-shell energy transfers. Floating
linear-programming candidates were always replayed with rational arithmetic; false candidates
caused by ill-conditioning were rejected.

These counts are exhaustive only for the displayed deterministic search domains. The theorem does
not rely on randomness, numerical optimization, the absence of other witnesses, or any claim that
the searched domains exhaust Fourier state space.

## Reproducibility and truth boundary

The executable certificate is
[test_arbitrary_local_weight_common_fiber_obstruction.py](../tests/test_arbitrary_local_weight_common_fiber_obstruction.py).
It reconstructs the six fields from the literal coefficients, adds conjugate modes, checks
transversality and rank, verifies the two common normalized invariant fibers, rebuilds the full
moving projector over (5), and proves the reduced rate triples, primitive positive multipliers,
and signed margins by exact `Fraction` arithmetic.

The obstruction covers every positive `C^1` scalar function of `(S,D)` on an open domain
containing the two certified points, far beyond fixed monomials. It does not cover weights with
additional state dependence, nonlocal trajectory functionals, or history. It proves no one-
trajectory persistence, continuation criterion, blowup, or regularity result and does not solve
the Clay Millennium problem.
