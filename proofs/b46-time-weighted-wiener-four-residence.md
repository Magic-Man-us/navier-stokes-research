# A time-weighted `W_4` residence certificate for the B46 launch

## Result and exact boundary

Retain the B46 horizontal field, support graph, and notation, but multiply its vertical passive
scalar by

```text
L=2197,                 q=4L,
rho=61,                 lambda=20.                       (1)
```

Put `s=L^2 t`. The exact rational residence promoted here is

```text
S_*=10^(-27).                                                (2)
```

For the actual smooth 2D3C Navier--Stokes trajectory and every `0<s<=S_*`,

```text
T(s)>0,
G(s)=2T(s)E_q(s)-F_q(s)X(s)>0,
H_gamma(s)=P(s)G(s)-X(s)^2T(s)>0,
M_P2(s)=q^2X(s)-P(s)>0.                                  (3)
```

Since `X>0`, (3) gives `B_q=G/X>0`. Since `T>0`, its third inequality gives

```text
Gamma=P G/(X^2T)>1.                                      (4)
```

The physical residence is `tau_*=S_*/L^2`, and its exact parabolic size is

```text
q^2 tau_*=16S_*=1.6*10^(-26).                           (5)
```

B49 promoted `16*121/(5*10^32)`. Thus the exact improvement in parabolic residence is

```text
(16*10^(-27))/(16*121/(5*10^32))=500000/121.            (6)
```

This is a certificate for one fixed smooth 2D3C orbit. It is no centered-P1 theorem, no
parabolic-Morrey theorem, no continuation criterion, and no weak-solution theorem. It provides no
datum-independent residence estimate and does not solve the Clay problem.

## The exact linear reduction

Write the velocity as `u=(v_1,v_2,b)`. Every horizontal mode lies on
`|p|^2=10L^2`. The planar one-shell Euler nonlinearity vanishes, so

```text
v(s)=rho exp(-10s)v_0,
b_s=-Hb+A(s)b,
H=-Delta/L^2,
A(s)=-v(s) dot grad/L^2,
A^(r)(s)=(-10)^rA(s).                                   (7)
```

The operator `H` is self-adjoint and `A` is skew-adjoint because `v` is real and divergence free.
The physical stretching `T` carries four powers of `L` relative to these normalized operators.
Consequently

```text
L^(-4)T=<Hb,Ab>
        =1/2[<Hb,Ab>-<b,AHb>]
        =1/2<b,(HA-AH)b>.

L^(-4)T=(1/2)<b,[H,A]b>.                                (8)
```

This commutator identity, rather than a separate norm bound on `Hb` and `Ab`, is the reason four
weighted Wiener moments suffice. The scalar equation in (7) is linear with a prescribed smooth
coefficient, so no unresolved three-dimensional regularity result is used.

## Uniform propagation of `W_4`

For a planar Fourier mode set

```text
w(k)=1+|k|_1/L,
W_m(f)=sum_k w(k)^m |f_hat(k)|.                          (9)
```

The Gaussian rational coefficient norm is `|Re|+|Im|`. For the ten signed B46 base modes the
transport constant is

```text
C_m=2[
  3 alpha 5^m+3 5^m
 +(41/13) epsilon (57/13)^m
 +(477/169) epsilon (887/169)^m
 +(5277/2197) epsilon (11993/2197)^m].                  (10)
```

In particular,

```text
C_4=
316632449059533612876603798300
--------------------------------,
42199240299245633501974921

W_4(b_0)/|lambda|=172*10^4+24*12^4=2217664.             (11)
```

The coefficientwise upper-Dini calculation gives

```text
dW_4(b)/ds <=(rho^2 C_4^2/2)W_4(b).                    (12)
```

On the exact moment window

```text
S_mom=1/(4rho^2C_4^2),                                  (13)
```

the exponent is at most `1/8`. The elementary estimate `exp(x)<1/(1-x)` therefore yields

```text
W_4(b(s))<2W_4(b_0)=4435328 |lambda|.                   (14)
```

For rigor with the immediately infinite transported support, apply (12) first to
Fourier--Galerkin truncations. Its constant is independent of the truncation radius. Compactness
for the linear parabolic scalar equation identifies the limit, and Fatou lower semicontinuity
passes (14) to the actual solution. No finite-support assumption is made after launch.

## Finite-shift words and the commutator gain

A positive finite-shift word `(delta,c,d)` means that, from any source mode `ell`, its output is
`ell+delta` and its absolute coefficient is at most

```text
c w(ell)^d |b_hat(ell)|.                                (15)
```

Start with `I=(0,1,0)`. For a signed base mode `p`, with stream coefficient `a_p` and
`r_p=|p|_infinity/L`, the heat and transport updates are

```text
H:(delta,c,d)
  ->(delta,c w(delta)^2,d+2),

A_p:(delta,c,d)
  ->(delta+p,c rho |a_p| r_p w(delta),d+1).             (16)
```

Indeed, the two required inequalities are

```text
|ell+delta|_2^2/L^2 <=w(ell)^2w(delta)^2,

|p^perp dot (ell+delta)|/L^2
 <=r_p w(ell)w(delta).                                  (17)
```

Let `J_j` be the positive word collection for `partial_s^j b`. Exact differentiation of (7),
followed only by the triangle inequality, gives

```text
J_0=I,

J_(j+1)=H J_j
        +sum_(r=0)^j binom(j,r)10^r A J_(j-r).          (18)
```

The word counts for `j=0,1,2,3` are `1,11,131,1561`, as in B49. The new ingredient is to apply
the heat commutator before estimating. Since the base shell has `|p|^2/L^2=10`,

```text
|h(ell+delta+p)-h(ell+delta)|
 <=10+2r_p w(delta)w(ell),
h(k)=|k|_2^2/L^2.                                       (19)
```

Thus `[H,A_p]` sends a word `(delta,c,d)` to the two positive words

```text
(delta+p,10 c rho |a_p| r_p w(delta),d+1),

(delta+p, 2 c rho |a_p| r_p^2 w(delta)^2,d+2).          (20)
```

This is valid for every source `ell`, not just for the finite launch support.

If two words have output shifts `delta_1,delta_2`, equality of their output modes forces their
sources to differ by `Delta=delta_1-delta_2`. When `d_1+d_2<=8`, at most one degree exceeds four,
and

```text
|<Word_1 b,Word_2 b>|
 <=c_1c_2 w(Delta)^max(d_1-4,d_2-4,0) W_4(b)^2.         (21)
```

To prove (21), use `w(ell)<=w(Delta)w(m)` and its symmetric counterpart, move any excess over
degree four to `w(Delta)`, and enlarge the matched sum to the positive double sum defining
`W_4(b)^2`. A fixed sharp projection can only delete output modes, so the same estimate applies to
`E_q` and `F_q`.

## The complete differential-degree ledger

For a total time derivative of order `j`, (18)--(21) give

```text
functional      scalar pairing                      maximum degree used

E_q             <b,b>                               2j       <=6
X               <b,Hb>                              2j+2     <=8
F_q             <P_qb,A(s)b>                        2j+1     <=7
L^(-4)T         (1/2)<b,[H,A(s)]b>                 2j+2     <=8
P, j<=1         <Hb,Hb>                             2j+4     <=6.     (22)
```

Time derivatives assigned to `A(s)` contribute powers of ten but no scalar differential degree.
This closes all derivatives of `E_q,X,F_q,T` through order three and of `P` through order one
using only `W_4`. A separate statewise estimate of `P'''` would have degree ten and would not
close; the coupled argument below never asks for it.

The exact regression builds all word shifts and coefficients from (16), (18), and (20), rather
than storing the resulting bounds. It also applies the signed recurrence to the literal scalar
field and checks every functional bound against the full-vector Navier--Stokes jets. Hence (22)
tests both the positive architecture and its signs and physical powers of `L`.

## Exact functional majorants

Let `y=lambda^2`, `W=4435328|lambda|`, and use binomial convolution in time. The paired-word
construction gives exact rational polynomials

```text
E_j^*=e_(j,0)+e_(j,1)y,              0<=j<=3,
X_j^*=x_(j,0)+x_(j,1)y,              0<=j<=3,
P_j^*=p_(j,0)+p_(j,1)y,              0<=j<=1,
T_j^*=t_(j,1)y,                       0<=j<=3,
F_j^*=f_(j,1)y,                       0<=j<=3.            (23)
```

The horizontal pieces in `E,X,P` carry physical factors `L^2,L^4,L^6`; the scalar pieces carry
`1,L^2,L^4`; and `T,F` carry `L^4,L^2`. These are the physical powers suppressed by the
normalized operators in (7). If

```text
(a*b)_j=sum_i binom(j,i)a_i b_(j-i),                    (24)
```

then

```text
G_j^*=2(T^**E^*)_j+(F^**X^*)_j                         (25)
```

is an exact absolute bound for the actual derivative of `G=2TE_q-F_qX`. The plus sign is only in
the majorant. Finally,

```text
M_P= P_1^*,            M_X=X_1^*                        (26)
```

bound the first variations of `P` and `X`. This is the promised `E/X/F/G` third-order and
`P/X` first-order closure; `X` appears in both lists because its third derivative is needed in
`G`, while only its first derivative is used in the coupled gamma estimate.

## Preliminary Taylor window

The exact launch engine gives

```text
T(0)=T_s(0)=0,             T_ss(0)=T_2>0,
G(0)=G_s(0)=0,             G_ss(0)=G_2>0,
H_gamma(0)=(H_gamma)_s(0)=0,
(H_gamma)_(ss)(0)=H_2=P_0G_2-X_0^2T_2>0.               (27)
```

Put `M_T=T_3^*`, `M_G=G_3^*`, and

```text
S_T =3T_2/(2M_T),
S_G =3G_2/(2M_G),
S_P2=(q^2X_0-P_0)/(2(q^2M_X+M_P)),

S_0=min(1,S_mom,S_T,S_G,S_P2).                          (28)
```

Taylor's integral remainder proves on `0<=s<=S_0`

```text
T(s)>=T_2s^2/4,
G(s)>=G_2s^2/4,
M_P2(s)>=(q^2X_0-P_0)/2.                               (29)
```

Every quantity in (28) is an explicit rational reconstructed by the test from the literal B46
field.

## The time-weighted coupled gamma estimate

The launch zeros in (27) make `P'''` irrelevant. Define the exact upper values

```text
P_bar=P_0+M_P S_0,
X_bar=X_0+M_X S_0.                                     (30)
```

Taylor's formula and (26) give

```text
T=T_2s^2/2+r_T,             |r_T|<=M_Ts^3/6,
G=G_2s^2/2+r_G,             |r_G|<=M_Gs^3/6,
|P-P_0|<=M_Ps,
|X^2-X_0^2|<=M_X(2X_0+M_XS_0)s.                        (31)
```

Insert (31) directly into `H_gamma=PG-X^2T`. Retaining every variation and remainder term gives
the full exact constant

```text
C_H=
  1/2[M_P G_2+M_X(2X_0+M_XS_0)T_2]
 +1/6[P_bar M_G+X_bar^2 M_T].                           (32)
```

There is no omitted cross term: the first bracket accounts for variation of the leading
quadratic terms, and the second uses the already varied upper values to multiply both cubic
remainders. Consequently

```text
H_gamma(s)>=H_2s^2/2-C_Hs^3.                            (33)
```

With

```text
S_H=H_2/(4C_H),       S_adm=min(S_0,S_H),               (34)
```

equation (33) yields `H_gamma(s)>=H_2s^2/4>0` throughout the punctured admissible window.
Equations (32)--(34), rather than a rounded decimal or a copied constant, are the exact reduced
rational definition used by the regression.

## Candidate ledger and exact promotion

At `lambda=20`, exact fraction comparisons identify

```text
window             approximate value, for orientation only

S_mom              1.1933800231327594*10^(-12)
S_T                3.590032798270687 *10^(-19)
S_G                2.0651042955230863*10^(-23)
S_P2               8.024090247941501 *10^(-9)
S_H                1.869553027930341 *10^(-27).        (35)
```

The exact preliminary minimum is `S_G`; the exact complete minimum is `S_H`; and every fraction
in (35) is strictly larger than `S_*=10^(-27)`. This proves (3) on the whole punctured interval,
including its endpoint. No decimal is used for a sign or minimum comparison.

The scalar scale is nonzero, so it preserves the B46 Fourier graph, balanced launch, and strict
transport distance three. The first two terminal scalar jets remain zero. Exactly six signed
third-order words reach the terminal, and their sum is

```text
(lambda/((1/100)L^6)) times the B46 terminal third jet,  (36)
```

which is nonzero. The exact launch shell ledger also gives `q^2X_0-P_0>0`; (29) retains strict P2
on the certified interval.

The choice `lambda=20` is a proved candidate, not a claimed global optimizer of this proof
architecture. The theorem is confined to this explicitly reconstructed fixed smooth 2D3C packet.
It establishes neither centered temporal persistence nor any Navier--Stokes continuation result.
