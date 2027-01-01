# B96: first-Picard entry frontier

## Status and exact scope

This document freezes the smallest presently justified bridge targets between
the exact B56 datum and the B95 invariant-lattice shear basin.  It records four
proved reductions and one exact structural warning:

1. the exact launch split and first-Picard representation;
2. a directed `H+D1` center enclosure at `t=3e-7` and sufficient endpoint
   remainder budgets for the simple B95 box;
3. a directed center enclosure and a more permissive reduction at `t=1e-6`
   through the general B95 gate;
4. an exact `H2`-to-Wiener conversion for the non-horizontal remainder;
5. exact absence of the primitive horizontal shell in `c0,...,c6`, followed by
   a nonzero primitive pair in the formal Taylor coefficient `c7`.

None of these statements encloses the full Navier--Stokes remainder through
either candidate handoff time.  In particular, this document does **not**
prove that the B56 solution enters B95.  The validator contract below is a
frontier specification, not a completed certificate.

**B96 non-entry verdict:** the center and reduction theorems identify two
falsifiable entry targets, but no actual-trajectory entry or continuation
conclusion follows until a complete remainder validator passes.

## Frozen permanent provenance

The repository was at the sealed B95 commit

```text
4748f1bd8a40e99087531cd669a3f7d10abf2e45
```

while this frontier was written.  Every promoted executable must fail closed
on the exact permanent bytes it imports:

```text
proofs/b56-attenuated-two-scale-launch.md
  6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
tests/test_b56_attenuated_two_scale_launch.py
  18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
tests/test_finite_support_clean_edge_obstruction.py
  a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
proofs/b92-decreasing-radius-first-slab.md
  910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e
tests/test_b92_decreasing_radius_first_slab.py
  47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195
proofs/b95-lattice-shear-wiener-basin.md
  29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e
tests/test_b95_lattice_shear_wiener_basin.py
  7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04
research/b95-final-certificate-review.md
  014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8
```

The bounded scratch reports that led to this synthesis were:

```text
/tmp/b96_adr_basin_entry_design.md
  99a8c9ab473062af4a6c53fe2fcc1b722d9298a3d3e83d74d3c8203f2465b6f2
/tmp/b96_l2_to_wiener_bridge.md
  3f3bbff2c8a15b25258434635056b93a780cab401d3254aff2df155bd9a405e8
/tmp/b96_semigroup_bridge.md
  825a76127908ed89b6934ee18ad1e16db70df4819926754cc8b93478b3af2a91
/tmp/b96_primitive_shell_delay.md
  13e5588cd997b45a6cc4dbc60018c7aa0b8acf5139bb6ed7fed6e2a64b5ba398
```

Their principal scouts were:

```text
/tmp/b96_adr_basin_entry_scout.py
  29df67b0c413bc2c874162704891ba43ca3194f943d6fb428d8038ceddc91436
/tmp/b96_l2_to_wiener_scout.py
  21171b99a6829c81d1891f9f771d979f9b3de1d21cbe3d76d1dfe8c658357ee4
/tmp/b96_primitive_shell_delay.py
  70615a7aa2fb2649ff510952c2eb96f6028a86af38e178db6015c164d1e9ebf0
```

These `/tmp` hashes are historical provenance only.  No theorem in this file
depends on the continued existence of a scratch artifact.  A future promotion
must reconstruct every proof-critical value from the permanent locked sources.

## 1. Exact lattice and launch split

Use viscosity one and the repository convention

```text
u_t-Delta u=Q(u,u),
Q(v,w)=(P[v cross curl(w)]+P[w cross curl(v)])/2.          (1)
```

The exact B56 launch `U0` has amplitude `1/9`, support 44, and field digest

```text
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4.
```

Its Fourier support lies in

```text
Gamma=span_Z{b1,b2,b3},
b1=(-46,9,0),       b2=(9,46,0),       b3=(0,0,1).         (2)
```

For `k=a b1+b b2+m b3`,

```text
|k|^2=2197(a^2+b^2)+m^2,
k_h!=0  implies  |k|^2>=2197 and |k|>46.                  (3)
```

Write `S=M_xy u` and `q=(I-M_xy)u`, and define the B95 endpoint functionals

```text
A=sum_m |S_(0,0,m)|_2,
D=sum_m |m| |S_(0,0,m)|_2,
R=sum_(k_h!=0)|q_k|_2.                                    (4)
```

There are four launch shear modes and 40 non-horizontal modes.  Exact
Gaussian-rational reconstruction gives

```text
A(U0)=22/9,
D(U0)=26/9,

R_up(U0)=1038816069788610561/500000000000
        =2077632.139577221122...,
R_up digest
70977968e782167ff13c01d1af5ab5f11db2fccef70eaed3cb290793c92e24c9.
                                                                    (5)
```

`R_up` is a sum of rational upward square-root ceilings, not the exact
irrational value.  The launch nevertheless fails `R<4` exactly: the single
coefficient at `(6591,2197,0)` has squared Euclidean magnitude

```text
2844142236729382973782454276669287715256250
------------------------------------------------ >16.     (6)
           15835395825780528276922761279529
```

Thus B95 cannot be invoked at launch.

## 2. Exact first-Picard center

Let

```text
H(t)=exp(t Delta)U0,
D1=mathcal B(H,H),
c=H+D1,                                                   (7)
```

where `mathcal B` is the symmetric heat-Duhamel bilinear map for (1).  B92
reconstructs exactly

```text
launch modes                         44
nonzero forcing rate groups         630
nonzero D1 modes                    622
nonzero center modes H+D1           658
non-horizontal center modes         654
rate-group digest
fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed.
                                                                    (8)
```

For an exact grouped coefficient `G_(k,lambda)`,

```text
H_k(t)=U0_k exp(-|k|^2 t),

D1_k(t)=sum_lambda G_(k,lambda) Phi_(|k|^2,lambda)(t),    (9)

Phi_(mu,lambda)(t)
 =(exp(-lambda t)-exp(-mu t))/(mu-lambda),  mu!=lambda,
 =t exp(-mu t),                            mu=lambda.
```

All modes, rates, and grouped coefficients in (9) are exact integers or
Gaussian rationals.  Only the exponentials require directed transcendental
enclosure.

The exact 630-row group dictionary has no horizontal-mean output.  This also
follows structurally: shear--shear interaction vanishes, planar--planar
interaction has zero vertical wave number and its zero horizontal output is
the zero mode killed by the output derivative, while shear--planar interaction
remains non-horizontal.  Consequently

```text
M_xy D1=0,
A(c(t))=2exp(-t)+(4/9)exp(-4t),
D(c(t))=2exp(-t)+(8/9)exp(-4t).                           (10)
```

In particular,

```text
A(c(t))<22/9,       D(c(t))<26/9                         (11)
```

for every `t>0`.

## 3. Promoted directed center at `t=3e-7`

Set

```text
T3=3/10000000.                                            (12)
```

The permanent executable independently reconstructs the locked launch and
all 630 rate groups.  It uses exact coefficient arithmetic, B92's rational
upward square-root ceilings, correctly rounded 90-digit Decimal exponentials
enlarged by one adjacent representable value on each side, and directed
ceiling arithmetic.  It obtains

```text
A(H(T3))^+
  2.44444331111307666466300115907454274363624519242794...
D(H(T3))^+
  2.88888722222606332933500231747408552777248835985597...
R(H(T3))^+
  0.87226064607520766225621841460812905341613754711680...
R(D1(T3))^+
  1.46396494172730519910550537898566192059980853900519...
R(c(T3))^+
  2.33622558780251286136172379359379097401594608612198....
                                                                    (13)
```

The last line uses triangle aggregation after exact rate grouping; it does not
assume cancellation between distinct rate terms.  The canonical directed
payload digest is

```text
e3b9357d257bd9b0927e6c4bbc3bb618bc8fd49aaff2fa061e7d96a61ff2a701.
                                                                    (14)
```

This is an outward directed calculation from the permanent sources.  It is
not itself a full-trajectory validator and does not enclose `w`.

Therefore the finite center satisfies the simple exact caps

```text
A(c(T3))<5/2,       D(c(T3))<3,       R(c(T3))<12/5.      (15)
```

### Sufficient complete-remainder budget

Let `w(T3)=u(T3)-c(T3)`.  If a full infinite-dimensional validator proves

```text
A(w(T3))<=1/2,
D(w(T3))<=1,
R(w(T3))<=8/5,                                             (16)
```

then subadditivity and (15) give

```text
A(u(T3))<3,       D(u(T3))<4,       R(u(T3))<4.           (17)
```

The simple B95 corollary therefore continues this one lattice-supported
solution globally.  Equation (16) is a sufficient theorem target, not a result
of the present frontier.  Every retained, pruned, unresolved, and infinite
tail mode must be included in it.

## 4. Directed center and general B95 reduction at `t=1e-6`

Set

```text
T6=1/1000000.                                              (18)
```

The permanent executable independently reconstructs all 630 exact rate groups
from the locked launch and certifies

```text
R(c(T6))<=1/1000000.                                      (19)
```

Assume a complete remainder validator additionally proves

```text
a_w:=A(w(T6))<=3,
d_w:=D(w(T6))<=10,
r_w:=R(w(T6))<=3.                                         (20)
```

Equations (11), (19), and (20) give

```text
A(u(T6))<=22/9+3=49/9,
D(u(T6))<=26/9+10=116/9,
R(u(T6))<=1/1000000+3=3000001/1000000.                   (21)
```

The general B95 gate with `c_B95=1/2` is

```text
1/2
 +(A+R+2R^2/23)/23
 +2(D+8R^2)/2197
 <1.                                                       (22)
```

Substitution of (21) produces the exact strict margin

```text
1-[left side of (22)]
 =37562558481480713/1743319500000000000
 =0.02154657163043304...>0.                               (23)
```

Thus (19)--(20) are a sufficient endpoint theorem for the frozen datum.  They
are strictly weaker than requiring the simple `3/4/4` box.

### Permanent directed center gate

The promoted replay uses 90-digit correctly rounded Decimal exponentials,
widens both endpoints by one adjacent representable value, uses rational
upward square-root ceilings, and aggregates exact rate groups before taking
absolute values.  It returns

```text
R(H(T6))^+
 =1.84863291530930395...e-15,

R(D1(T6))^+
 =8.75821313275836016...e-8,

R(c(T6))^+
 =8.7582133176216516877796552794800522698761494613742...e-8
 <1e-7<1e-6.                                              (24)
```

The canonical terminal enclosure digest is

```text
c7bf2a6e40d513bc24d940522969b9fc6972b4edf74eefd1dd82301082c9b9df.
                                                                    (24a)
```

This discharges the finite-center hypothesis (19).  It does not enclose `w`;
the three complete-remainder bounds (20) remain unproved, so (23) still does
not prove entry.

For comparison, the exact shear formulas at `T6` are

```text
A(c(T6))
 =2exp(-10^-6)+(4/9)exp(-4*10^-6)
 =2.4444406666712222171481529722...,

D(c(T6))
 =2exp(-10^-6)+(8/9)exp(-4*10^-6)
 =2.8888833333414444346296391944....                       (25)
```

The rational bounds (11), not the decimals, are used in (21)--(23).

### Optional one-number endpoint reduction

If a validator already controls

```text
E1=sum_(k!=0)|k||w_k(T6)|<=8,                             (26)
```

then mean zero gives `A(w)<=E1`, `D(w)<=E1`, while (3) gives
`R(w)<=E1/46`.  Together with (19), B95 passes with exact margin

```text
25900537104833297177/922216015500000000000>0.             (27)
```

This is convenient but weights high-frequency errors more heavily than the
split target (20); it is not declared the preferred certificate.

## 5. Exact `H2`-to-`R` alternative

For a non-horizontal field `f` supported in `Gamma`, define

```text
||f||_H2^2=sum_(k_h!=0)(1+|k|^2)^2|f_k|_2^2.             (28)
```

Cauchy--Schwarz gives

```text
R(f)<=C_Gamma ||f||_H2,

C_Gamma^2
 =sum_((a,b)!=0,m in Z)
   [1+2197(a^2+b^2)+m^2]^-2.                              (29)
```

For `C=1+2197(a^2+b^2)`, monotone integral comparison gives

```text
sum_(m in Z)(C+m^2)^-2 <=C^-2+pi/(2C^(3/2)).              (30)
```

Group `(a,b)` by `j=max(|a|,|b|)`.  There are `8j` points,
`a^2+b^2>=j^2`, `sum j^-3<=3/2`, `sum j^-2<=2`,
`sqrt(2197)>46`, and `pi<22/7`.  Hence

```text
C_Gamma^2
 <=12/2197^2+176/(7*2197*46)
  =195268/777116249
  <1/63^2,

R(f)<||f||_H2/63.                                         (31)
```

This gives three useful replacements for a direct remainder-`R` sum:

```text
at T3,  ||w_q(T3)||_H2<=504/5  implies R(w_q)<8/5;

at T6,  ||w_q(T6)||_H2<=189    implies R(w_q)<3
         and may replace the third line of (20);

at T6,  ||w_q(T6)||_H2<=251,
        A(w_S)<=1/2, D(w_S)<=1,
        and (19) imply the simple B95 box.                 (32)
```

The strict inequality in (31) preserves the required strict endpoint margins.
This is an alternative trace norm, not a proof that the remainder has finite
or sufficiently small `H2` norm.

## 6. Exact primitive-shell delay

The 40 non-horizontal launch modes have vertical wave number zero.  In the
horizontal basis `(b1,b2)`, their exact atom-table digest is

```text
83387118ef43ac31bdf4dafabcdfd532451f879e261ee0e34c2a0c68b222d7fa.
                                                                    (33)
```

Their integer span is all of `Z^2`, but exhaustive meet-in-the-middle
enumeration proves that none of the primitive horizontal targets

```text
(0,1), (0,-1), (1,0), (-1,0)                             (34)
```

has an additive word of length at most seven.  At length eight there are
exactly two unordered multiset representations of `(0,1)`, two of `(0,-1)`,
and none of `(1,0)` or `(-1,0)`.  The length-one-through-eight representation
ledger is

```text
lengths 1,...,7:  (0,0,0,0),
length 8:         (2,2,0,0),                              (35)
```

in the target order (34).  The complete word-table digest is

```text
d9c9e3d7e6ce9ff43e6fb683cf0011df06bb5b2b25184fd57ba7bb175c01083c.
                                                                    (36)
```

Here the primitive horizontal shell means every physical mode with
`|k_h|^2=2197`, allowing arbitrary vertical index `m`.  A nonzero `m` requires
at least one shear leaf, leaving at most seven non-horizontal leaves, so the
same word-length obstruction excludes those modes through `c6` and at the
first eight-leaf contribution.

Let the formal Taylor coefficients be defined by

```text
u(t)~sum_(n>=0)c_n t^n,

(n+1)c_(n+1)
 =sum_(j=0)^n B(c_j,c_(n-j))-Lambda c_n.                 (37)
```

A monomial in `c_n` contains at most `n+1` non-horizontal launch leaves.
Viscosity preserves horizontal wave number, and a shear leaf contributes zero
horizontal coordinate.  Equations (35)--(37) therefore prove exactly:

```text
the entire primitive horizontal shell is absent in c0,...,c6.      (38)
```

At `c7`, a primitive target requires all eight leaves to be non-horizontal.
There is no shear leaf, viscosity edge, or lower homogeneous degree.  Exact
Gaussian-rational polarization kills one eight-leaf representation for each
sign and gives the nonzero Hermitian pair

```text
(c7)_( 9, 46,0)=(0,0,C),
(c7)_(-9,-46,0)=(0,0,C),                                 (39)
```

with

```text
C=
321476872570076599394740969276685997102779781992311099682768462411894665163510921423723528250860355697980814400839116292008367817577073668521984000000000000000
/
6531483284869289513858244081439072597210028852996613264685010120630150062688576661674820630918203302791956574637179

 =4.9219581303193997960...e43.                            (40)
```

The two-mode field digest is

```text
92edd56dfd4265e1135873a141be0d2fae85caa3ce176240a4b6a0bc169f3be3,
                                                                    (41)
```

and the stable combined structural digest is

```text
011b13a98dbd0ee8e3096db9fd987cda5eede2ed7fef8aa68a49a7c0c5cf2fdc.
                                                                    (42)
```

### Formal `t^7` diagnostics only

If one displays only the formal term `t^7 c7`, the primitive pair contributes

```text
R_primitive^(7)(t)=2C t^7.                                (43)
```

Thus

```text
2C T3^7=0.021528644862017054708140030852210815...,
2C T6^7=98.4391626063879959219937396077312078....          (44)
```

The values in (44) are evaluations of one exact formal coefficient.  No Taylor
convergence radius, alternating sign pattern, truncation error, or lower bound
on the actual solution has been proved.  In particular, the large `T6` value
cannot be compared with the first-Picard center by discarding `c8,c9,...`;
those terms may cancel it or reinforce it.  Equation (44) is a warning that a
validator through `T6` must represent or bound at least the primitive
generation corridor.  It is not evidence that B95 entry fails.

The exact scout did not construct the full fields `c5`, `c6`, or `c7`; it
proved only the primitive-shell statements (38)--(42).

## 7. Why scalar `L2` and `H^-1` smoothing do not close the bridge

For the non-horizontal component, use coefficient Parseval norms

```text
E_q=sum|q_k|^2,
Z_q=sum|k|^2|q_k|^2,
P_q=sum|k|^4|q_k|^2.                                     (45)
```

The exact launch values are

```text
E_q(0)=
967008584924884214706238798967162171055120200
-------------------------------------------------,
1282667061888222790430743663641849

Z_q(0)=
17755356293581988782550511501138591954102527355729200
-------------------------------------------------------,
427555687296074263476914554547283

P_q(0)=
3843749599646455487956508477311433711455056210731415853940000
----------------------------------------------------------------.
1282667061888222790430743663641849                         (46)
```

Numerically, the corresponding norms are approximately

```text
||q(0)||_2       8.682767932e5,
||grad q(0)||_2  6.444190227e9,
||Delta q(0)||_2 5.474198896e13.                          (47)
```

The `q,q` self-interaction cancels exactly in the `L2` balance.  Since
`S=(S_1(z),S_2(z),0)` and `||S'||_infinity<=D`,

```text
(1/2)E_q'+Z_q <=(D/2)E_q.                                (48)
```

Using `Z_q>=2197E_q`, even the favorable conditional hypothesis `D<=4` gives

```text
||q(t)||_2<=exp(-2195t)||q(0)||_2.                        (49)
```

The resulting upper bounds remain approximately `867705` at `T3` and
`866373` at `T6`.  There is no embedding `ell2(Gamma)->ell1(Gamma)`.

The cancellation does not persist in enstrophy.  The exact launch cubic
`<q,Q(q,q)>_H1` happens to vanish, but its derivative along the exact actual
first direction equals the positive rational

```text
600646868287902744652149920766445912770534646400000
--------------------------------------------------- >0.  (50)
                 322329074104316637
```

Thus deleting the three-dimensional enstrophy-transfer term would be false.
Standard `H1` estimates reintroduce a cubic enstrophy charge and do not close
at the scales in (46).

Finally, an energy residual naturally lies in `H^-1`.  Heat smoothing from
`H^-1` to `H2` gains three derivatives and costs `(t-s)^(-3/2)`, which is not
integrable at the endpoint.  Consequently

```text
L_infinity(time;L2) intersect L2(time;H1)                 (51)
```

does not imply the endpoint `H2` bounds in (32).  Claiming automatic analytic
or `H2` smoothing from (48) would assume the regularity that the bridge must
prove.  An `L2` error estimate may be one ledger inside a validator, but it
cannot be the whole validator.

## 8. Error equation and smallest validator theorem

For `c=H+D1`, define the exact forcing

```text
g=Q(c,c)-Q(H,H)=2Q(H,D1)+Q(D1,D1).                       (52)
```

The conventional PDE residual of `c` is `-g`.  For `w=u-c`,

```text
w_t-Delta w-2Q(c,w)=g+Q(w,w),
w(0)=0.                                                   (53)
```

Let `U_c(t,s)` be the evolution operator for the signed linearized equation

```text
v_t-Delta v-2Q(c,v)=0,                                   (54)
```

and set

```text
(G_c f)(t)=integral_0^t U_c(t,s)f(s)ds.                  (55)
```

### Conditional a posteriori theorem

Let `X` be a Banach space of zero-initial, Hermitian, mean-zero,
divergence-free paths supported in `Gamma`.  Require that `X` embed
continuously in a mild-solution path space on `[0,T]`, that the three endpoint
traces in (57) exist with Wiener continuity, and that (55)--(56) act on the
complete lattice space rather than a finite truncation.  Suppose a validator
then proves outward constants `Y,Z,J_A,J_D,J_R>=0` such that

```text
||G_c g||_X<=Y,
||G_c Q(v,z)||_X<=Z||v||_X||z||_X,                       (56)

A(v(T))<=J_A||v||_X,
D(v(T))<=J_D||v||_X,
R(v(T))<=J_R||v||_X.                                     (57)
```

If

```text
Delta_*=1-4ZY>0,
r_-=(1-sqrt(Delta_*))/(2Z)                               (58)
```

for `Z>0` (and `r_-=Y` for `Z=0`), then

```text
Y+Zr_-^2=r_-,
2Zr_-=1-sqrt(Delta_*)<1.                                 (59)
```

Banach's theorem applied to

```text
w=G_c g+G_c Q(w,w)                                       (60)
```

constructs the full infinite-dimensional mild error with `||w||_X<=r_-`.
Either of the following terminal rows then suffices:

```text
T=T3:
J_A r_-<=1/2,       J_D r_-<=1,       J_R r_-<=8/5;

T=T6:
R(c(T6))^+<=1/1000000,
J_A r_-<=3,         J_D r_-<=10,      J_R r_-<=3.         (61)
```

The first row invokes (15)--(17); the second invokes (19)--(23).  Equation
(61) is a conditional theorem, not a verified ledger.

## 9. Minimal immutable validator contract

A smallest credible promoted validator has one exact center, one signed or
mode-resolved error enclosure, one complete tail, and one terminal B95 gate.
It must freeze before computation:

```text
sealed commit and every source SHA above;
B56 field digest and 44 exact launch modes;
Gamma basis, metric, and support-invariance checks;
B92 counts 630/622/658/654 and rate-group digest;
candidate time T3 or T6, never selected after seeing the margin;
directed exponential method, precision, and canonical aggregation order;
finite signed core definition and digest;
complete low-output ball and every center/core/tail portal;
analytic or H2 tail weights and all shell boundaries;
time partition and interval-polynomial/integrator degree;
wall, RSS, mode, node, and precision caps.                           (62)
```

The proof-bearing output must reconstruct and validate:

```text
1. H, D1, c and g from permanent sources;
2. the residual identity
     g=2Q(H,D1)+Q(D1,D1)=Q(c,c)-Q(H,H),
   before absolute values;
3. Hermitian symmetry, mean zero, transversality, and Gamma support;
4. exact rate aggregation, including the resonant t exp(-mu t) case;
5. a disjoint and exhaustive core/tail ownership ledger;
6. every tail-tail-to-low cancellation corridor;
7. outward Y,Z and terminal gains, or a stricter vector self-map and
   rational Perron/Jacobian contraction witness;
8. the full endpoint A,D,R sums, not retained-mode sums;
9. the directed center cap and the appropriate exact B95 margin;
10. adjacent forged certificates that fail every preceding invariant.        (63)
```

The full tail is mandatory.  High-frequency parents can cancel into a low
output in `Gamma`, and the exact `c7` pair proves that a primitive low shell is
eventually reached.  A finite core may precondition the signed linearization,
but it may not be identified with the PDE or silently set omitted modes to
zero.

The cheapest first attempt is a coefficientwise heat-majorant envelope with
exact output damping.  If its positive linearized gain fails, the same center,
tail partition, and endpoint target should be retained while only the finite
core linearization is promoted into the signed propagator (54).  Returning to
a whole-field scalar Wiener or scalar `L2` estimate discards the structure
isolated above.

## 10. Current frontier and nonclaims

What is established:

- the exact launch split, invariant lattice, and first-Picard formula;
- the directed `T3` center caps and their sufficient remainder box;
- the directed `T6` center cap, exact conditional remainder reduction, and
  B95 margin;
- the exact `H2`-to-`R` constant `1/63`;
- primitive-shell absence through `c6` and the nonzero exact `c7` pair;
- the scalar `L2`/enstrophy obstruction and the abstract validator theorem.

What is not established:

- no complete remainder enclosure through `T3` or `T6`;
- no Taylor convergence or truncation bound using (37)--(44);
- no proof that the formal primitive contribution has the sign or size of the
  actual solution coefficient;
- no B56 entry into B95 and no continuation conclusion for this datum from
  B96 alone;
- no arbitrary-data regularity, singularity or blowup result, maximality
  statement, or Clay Millennium problem solution.
