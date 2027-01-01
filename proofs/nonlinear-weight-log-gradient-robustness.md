# Nonlinear weights: an exact log-gradient robustness theorem and its boundary

## Scope

Let

```text
h_perp=P_(span{Y,Z})^perp grad_E^T log(S/D),
e=||h_perp||_E^2.
```

This note extends the monomial-weight obstruction to a quantitative neighborhood of monomials.
For every positive `C^1` weight `Phi(S,D)`, its instantaneous effect is determined only by the
two-component logarithmic gradient of `Phi`. Two exact positive Farkas certificates prove that
the derivative of `Phi e` takes both signs across the five earlier rational rank-three witnesses
whenever those five logarithmic-gradient jets have sufficiently small pairwise oscillation.

The threshold is an exact rational number. It is independent of the absolute size and common
part of the five gradients, so the theorem includes nonlinear weights with large exponents and
nonzero curvature. It does not cover arbitrary `C^1` weights. Indeed, the five invariant points
are distinct, and arbitrary first jets can be assigned at a finite set of distinct points by a
positive smooth weight. An exact same-invariant phase collision is also reconstructed below; its
half-planes remain feasible in both sign directions.

This is a finite, instantaneous, statewise theorem. It gives no trajectory estimate,
continuation criterion, global regularity theorem, blowup construction, or solution of the Clay
Millennium problem.

## General positive scalar weight

Use the normalized shape equations

```text
(v,v)_E=1,
S=(v,N(v))_E>0,
D=(v,Lambda v)_E>0,
V_y=yY+3Z/2,

Y=N/(2S)-v/2,
Z=N/S-Lambda v/D.
```

Assume `Y,Z` are independent on a neighborhood of the state. With `L(r,s)=rY+sZ`, set

```text
G=L^*L,
alpha=G^(-1)L^*h,
h_perp=h-L alpha.
```

Differentiating the moving projector, including both frame-rotation terms, gives

```text
R_v(y)
 =(1/2)d_tau e
 =(h_perp,nabla_(V_y)h-(nabla_(V_y)L)alpha)_E.            (1)
```

Let `Phi:(0,infinity)^2 -> (0,infinity)` be `C^1`, and define at the current state

```text
a=S partial_S log Phi=partial_(log S) log Phi,
b=D partial_D log Phi=partial_(log D) log Phi.            (2)
```

The chain and product rules give the exact identity

```text
(d_tau(Phi e))/Phi=C_0+aC_p+bC_q,                        (3)

C_0=2R_v(y),
C_p=e DS[V_y]/S,
C_q=e DD[V_y]/D.                                        (4)
```

At the production threshold `y=0`, `V_0=3Z/2`, and (4) is exactly the coefficient triple in the
monomial certificate. For `Phi=S^pD^q`, `(a,b)=(p,q)` everywhere. For a nonlinear weight the
same affine bracket remains valid, but `(a,b)` is evaluated separately at each invariant point.
The value of `Phi` is a strictly positive prefactor and cannot affect the sign.

The rank assumption is material. Formula (1) is differentiated only on a local constant-rank
stratum of `span{Y,Z}`; a statewise pseudoinverse does not justify differentiation through a rank
change.

## Five exact coefficient triples

For a raw rational field `w`, write `Q=(w,w)_E` and `v=w/sqrt(Q)`. The rational barred-field
reconstruction is

```text
h_bar=sqrt(Q)h=Q grad_E S(w)/S(w)-2Q Lambda w/D(w)-w,
Y_bar=sqrt(Q)Y=Q N(w)/(2S(w))-w/2,
Z_bar=sqrt(Q)Z=Q N(w)/S(w)-Q Lambda w/D(w).               (5)
```

It reconstructs the normalized projector and the complete derivative using only rational
arithmetic. The derivative domain is the direction-dependent set

```text
K union supp(V_0) union (K+supp(V_0)) subset 3K.          (6)
```

For witnesses `A`--`E` from the monomial theorem, exact reconstruction gives the following
threshold triples. Entries on successive lines are `(C_0,C_p,C_q)`.

```text
A:
-3229973415810786270736950059825784755
 /3536201359533131529115701691008
32637417138703264624590336625
 /71382064176918840451392
-7313417770054828607961875
 /6629222246883053123592

B:
1996859672112242435502302399809138673684087
 /305623242854021888702360818021350
-20291165920524915804590004214944767
 /6230223590934918778347375
-5504705236312668199409389
 /36281621766960217725

C:
-53145032607174940840933651
 /21394732347016758000
679638044568920861701
 /558399877812000
17943035741302732
 /15381848486025

D:
12494910508859879437747025123079460551403654207151
 /238315540474145017338029941604967900000
-3393117437138960579789547128354837233
 /130151167614895120516012500
-3762232213348730443865832293596163
 /1528231796525021594108388750

E:
-3484391470306841391559301577653677
 /568398640987815037997722031250
81386760158477548294606073
 /18447250004286141093750
649843949529414644293
 /11799073537254125625.                                  (7)
```

Every field is real, mean-zero, divergence-free, has positive stretching, and has Fourier lattice
rank three. The executable proof checks the complete domain (6), the restored-mode pairing, and
direct differentiation of the moving projector before using any scalar in (7).

## Two positive Farkas certificates

Write

```text
c_i=(C_(p,i),C_(q,i)),
ell_i(g)=C_(0,i)+c_i dot g,
g_i=(a_i,b_i).                                           (8)
```

### Obstruction to universal nonnegativity

For the ordered triple `(A,B,C)`, take

```text
lambda_A=1,

lambda_B=
79426011450186331480755606692755445609451305535484375
 /153024530097289331131459116215547923495047287207145135512,

lambda_C=
157272763300606970222349640120575585906700765859375
 /155216751776500856073047358513407260738972626180498.  (9)
```

All three numbers are strictly positive, and exact cancellation gives

```text
lambda_A c_A+lambda_B c_B+lambda_C c_C=0.                (10)
```

The constant and absolute-coefficient sums are

```text
kappa_ABC=sum lambda_i C_(0,i)
=-128573431114423827476839787125588481054075945358751600982529349584402112783198189059475161037547015
  /3292039950489150747875389993843573096814258747583984297027177367035989730294291526751020151424
<0,

M_ABC=sum lambda_i(|C_(p,i)|+|C_(q,i)|)
=68103854648006043668542381602570355919038132625
  /20129504263119597102629666097545393204052.             (11)
```

Therefore

```text
delta_ABC=-kappa_ABC/M_ABC
=180002803560193358467575701975823873475706323502252241375541089418162957896477464683265225452565821
  /15593074240384441530413751990051088436511323631555978324755908516577127824934971952837036074832885600
>0.                                                       (12)
```

Its decimal value is approximately `0.01154376621218`; the fraction in (12), not the decimal,
is the certificate.

### Obstruction to universal nonpositivity

For the ordered triple `(D,A,E)`, take

```text
mu_D=1,

mu_A=
1853471864362932152066507580606873332833531846608132139252438368736
 /39084328742996264811312105804954043169643525468676168651171875,

mu_E=
33557888236732527629738217586937532915346138129721687135871275125
 /33739973088503795222689297579334643979653002729235926863626.    (13)
```

Again every multiplier is positive and

```text
mu_D c_D+mu_A c_A+mu_E c_E=0.                            (14)
```

This time

```text
kappa_DAE=sum mu_i C_(0,i)
=139822027822027551975958908724590082397521756570271865380748378244748411555830924009460582669903165352585405069769
  /46339978050358605298327450443971103776729400342443502038291818788077226736348169370013650308179882500000
>0,

M_DAE=sum mu_i(|C_(p,i)|+|C_(q,i)|)
=9210622914489239879068205959365783469221539274121919556239
  /176277392290051677138842749864097263785352331250,       (15)

delta_DAE=kappa_DAE/M_DAE
=2168018665933164094955404597779450210061894415987345376719153679387660855532087575542471007239594457578115533
  /37543575407715989870017650119939035966275979669527532341512993773159056208515677054160894254294321894703161200
>0.                                                        (16)
```

The orientation decimal is `0.05774672876488`, and exact comparison proves

```text
delta_ABC<delta_DAE.                                     (17)
```

## Log-gradient robustness theorem

Let `x_i=(log S_i,log D_i)` be the invariant point of witness `i`, and put

```text
omega=max_(i,j in {A,...,E}) ||grad log Phi(x_i)-grad log Phi(x_j)||_infinity.
```

Suppose

```text
omega<delta_ABC.                                         (18)
```

Choose any one of the five jets as a common reference `g_*`. For `(A,B,C)`, equations
(10)--(12) and the triangle inequality give

```text
sum lambda_i ell_i(g_i)
 =kappa_ABC+sum lambda_i c_i dot(g_i-g_*)
 <=kappa_ABC+omega M_ABC<0.                              (19)
```

If all three derivatives were nonnegative, their positive weighted sum would be nonnegative,
contradicting (19). Hence at least one of `A,B,C` has strictly negative derivative.

For `(D,A,E)`, equations (14)--(18) similarly give

```text
sum mu_i ell_i(g_i)
 >=kappa_DAE-omega M_DAE>0.                              (20)
```

If all three derivatives were nonpositive, their positive weighted sum would be nonpositive.
Thus at least one of `D,A,E` has strictly positive derivative. Because `Phi(S_i,D_i)>0`, the
bracket signs in (19)--(20) are the signs of the actual threshold derivatives of `Phi e`.

Consequently every positive `C^1` weight satisfying (18) has both exact derivative signs across
the five smooth rank-three states. This strictly extends the monomial theorem: a monomial has
`omega=0`, while a nonlinear weight may have a nonconstant logarithmic gradient satisfying
(18). The theorem controls finite jet oscillation, not the magnitude of the common gradient and
not the Hessian of `log Phi` away from the five points.

## Why five distinct points do not obstruct all `C^1` weights

The normalized invariant pairs are exactly distinguished by the following `(S_i^2,D_i)` data:

```text
A: (19602/244140625, 2347/625),
B: (361/1064964240, 1127/237),
C: (9/109744, 119/76),
D: (4050/201539270647, 28533/5863),
E: (24025/36382894, 461/263).                            (21)
```

All `S_i` are positive, so (21) proves the five points `x_i=(log S_i,log D_i)` are distinct.
Given arbitrary target jets `g_i in R^2`, choose pairwise disjoint neighborhoods of the `x_i`
and smooth cutoff functions `chi_i` equal to one near `x_i`. Then

```text
f(x)=sum_i chi_i(x) g_i dot(x-x_i),
Phi(S,D)=exp(f(log S,log D))                              (22)
```

is positive and smooth, with `grad f(x_i)=g_i`. Thus the symmetry of second derivatives, or
equivalently the curl-free condition on a gradient field, imposes no relation among arbitrary
first jets at finitely many distinct points. The monomial contradiction cannot simply be reused
with five independently varying pairs `(a_i,b_i)`.

This does not construct a weight having one derivative sign on every state. It proves only the
logical limitation of any finite distinct-point certificate. An unrestricted-`C^1` obstruction
would need an inconsistent same-point fiber, a family accumulating at a finite invariant point,
or a continuous closed-loop certificate in the `(log S,log D)` plane.

## An exact same-invariant phase collision remains feasible

Let `w_zeta` have positive representatives

```text
(1,0,0) -> (0,3-3i,-1-3i),
(0,1,0) -> (-2-i,0,-2+i),
(1,1,0) -> (1+2i,-1-2i,-1),
(0,0,1) -> (-3+3i,0,0),
(1,2,0) -> (12-12i,-6+6i,6-4i),
(0,2,1) -> zeta (10+5i,-2-i,4+2i),                     (23)
```

with conjugates at negative modes and `zeta in {1,-1,i,-i}`. Every field has Fourier rank three
and the identical raw invariants

```text
Q=5776=76^2,
S(w_zeta)=312,
D(w_zeta)=28300.                                        (24)
```

Thus `v_zeta=w_zeta/76` all lie above the identical normalized point

```text
(S,D)=(39/54872,7075/1444).                             (25)
```

They are not duplicate translations: their exact nonlinear triples
`(||N||_E^2,(N,Lambda N)_E,DS[N])` are

```text
zeta= 1: (1169036,6777460,-469849708/2145),
zeta=-1: (1494860,8820724,-123183388/2145),
zeta= i: (1465004,8716468,-303843868/2145),
zeta=-i: (1198892,6881716,-289189228/2145).              (26)
```

Their normalized endpoint Gram determinants are respectively

```text
9012794877717/33837602500,
11524828435749/33837602500,
11294645042541/33837602500,
369719130837/1353504100,                                 (27)
```

so the frame rank is two at every state and the dynamics and frames are genuinely distinct.

Exact reconstruction of (3)--(6) gives:

```text
zeta=1:
C_0=6591303944635969996254677302189477895271698775413
    /4474956459582904639136894684198145708750
C_p=-789017379635710434129723716624440541083
    /1075443946407866100023755582500
C_q=-515337379477394397445066464288388
    /37897545080168811675273796875

zeta=-1:
C_0=1236954679486933383897118821619359047949371187527
    /2439032139971697416526076913898164876250
C_p=-346370866982420815415775914058638348983
    /1375190176052809272967098502500
C_q=-862565104878608336147248444603588
    /48460295736325910018539546875

zeta=i:
C_0=2640845367746165102260370619258889786310744947763
    /2342576374343178764442711282734236976250
C_p=-756481023558599648156915218466367983683
    /1347723741928007467785784522500
C_q=-763976969679308727025640220781588
    /47492406680914932533343421875

zeta=-i:
C_0=140111689178229311624666312145916793641622110123
    /134470078908337588377913146977187656250
C_p=-572136709589867286230870048544937568383
    /1102910380532667905205069562500
C_q=-607079982924736100882061905262388
    /38865434135579789160469921875.                       (28)
```

Every `C_0` in (28) is positive. Therefore the common jet `g=(0,0)` makes all four brackets
positive. The common jet `g=(3,0)` makes them all strictly negative; the exact values
`C_0+3C_p` are

```text
-260646022114487562424681134150511502060667898493
 /357996516766632371130951574735851656700,
-22036783032743055963876343910853621480942060989
 /88692077817152633328220978687205995500,
-173845095473948004602504558855256746487778662481
 /312343516579090501925694837697898263500,
-138316168516328903081211839630466203613057741619
 /268940157816675176755826293954375312500.               (29)
```

Hence this first exact nontrivial invariant fiber has nonempty half-plane intersections for both
desired orientations. It is a search advance and a falsification of this particular collision,
not an arbitrary-weight no-go.

## Dilation and the next exact certificate

For integer critical dilation `(U_n f)_hat(nk)=n^(-1)f_hat(k)`, exact covariance gives

```text
S(U_n v)=S(v),             D(U_n v)=n^2D(v),
e(U_n v)=e(v),             C_j(U_n v)=C_j(v), j=0,p,q.   (30)
```

For a general nonlinear weight, however, the logarithmic gradient in (3) is evaluated at
`(S,n^2D)`. Therefore dilation does not in general preserve the bracket or its sign.
Log-gradient covariance is sufficient for preservation; without it, the robustness theorem must
be rechecked through condition (18) at the five shifted invariant points. The dilation orbit
escapes to infinity, and mere `C^1` regularity does not imply uniform continuity there.

The sharp finite-dimensional target for a universal obstruction is now explicit. At one common
invariant point, find positive rational multipliers satisfying

```text
sum lambda_i(C_(p,i),C_(q,i))=0,
sum lambda_i C_(0,i)<0                                  (31)
```

to rule out universal nonnegativity, and another positive certificate with the final sign
reversed to rule out universal nonpositivity. Every entry in (31) is accessible to the same
complete `Fraction` reconstruction. No such pair is claimed here.

## Reproducibility and truth boundary

The executable certificate is
[test_nonlinear_weight_log_gradient_robustness.py](../tests/test_nonlinear_weight_log_gradient_robustness.py).
It rebuilds all B21 coefficient triples, proves both positive Farkas cancellations and their
exact radii, reconstructs the four literal phase fields, checks their common invariants and
distinct dynamics, verifies the complete direction-dependent derivative and direct moving
projector, and checks the feasible common jets and dilation law.

The result is an exact robustness theorem around constant logarithmic gradients and an exact
boundary on what the current finite witnesses imply. It does not exclude every positive `C^1`
weight, control any trajectory for a positive uniform time, provide a continuation estimate, or
prove blowup or global regularity. It does not solve the Clay Millennium problem.
