# A dilated phase balance launches a genuine depth-three terminal

## Exact result and boundary

B43 produced an exact phase-balanced positive second jet, but its surviving same-shell transport
was only a reciprocal edge. B45 proved that planar one-shell collision vertices cannot branch,
while deliberately leaving open a separate terminal farther along a path or cycle. The datum in
this note realizes that loophole at fixed depth three.

It is a smooth finite-support 2D3C unit-viscosity Navier--Stokes datum with all of the following
properties at launch:

1. its first stretching form is exactly balanced, `Q=0`;
2. its next operator coefficient satisfies `C>0` and `60<N/C<61`;
3. at base strength `rho=61`, its stretching and division-free signal have positive second jets;
4. the complete signed on/off-shell distance is exactly three from the full initial scalar support
   to a scalar terminal outside that support;
5. that terminal is zero below order three along the actual Navier--Stokes trajectory, while its
   actual third terminal jet is explicitly nonzero.

This is one fixed-depth local launch certificate. It supplies no prescribed residence length on
a parabolic window. It is not a centered-P1 theorem or counterexample, a parabolic Morrey bound,
a weak-solution theorem, a continuation criterion, or a finite-time blowup construction. It proves
neither global regularity nor a solution of the Clay problem.

## The dilated one-shell packet

Set

```text
L=13^3=2197,
r_L^2=10L^2=48268090,
R_L^2=65L^2=313742585.                                  (1)
```

Every planar base coefficient is a scalar multiple of `p^perp=(-p_2,p_1)`. The two positive
representatives inherited from B43 are

```text
p_a=(-6591,-2197),       hat v_0(p_a)=alpha p_a^perp,
p_b=(-6591, 2197),       hat v_0(p_b)=       p_b^perp.    (2)
```

Add the three positive chord modes

```text
p_1=(6929, 507),
p_2=(6201,3133),
p_3=(4519,5277),          hat v_0(p_j)=epsilon p_j^perp. (3)
```

All five modes have squared radius `r_L^2`. Add their Hermitian conjugates. The actual horizontal
velocity is `rho v_0` with `rho=61`.

The positive scalar representatives and their unscaled B43 phase amplitudes are

| mode | amplitude |
| --- | ---: |
| `(-17576,-2197)` | `35` |
| `(-17576, 2197)` | `35` |
| `(-15379,-8788)` | `5` |
| `(-8788,-15379)` | `7` |
| `(-2197,-17576)` | `-16i` |

Add the Hermitian conjugates. The actual vertical scalar multiplies every listed amplitude by
`lambda=1/100`.

Because the horizontal vorticity of a planar one-shell field is proportional to its stream
function, its Euler nonlinearity vanishes for arbitrary coefficients in (2)--(3). Under
unit-viscosity Navier--Stokes the base therefore evolves exactly by the scalar heat factor
`exp(-r_L^2 t)`, and the vertical component obeys the passive-scalar equation.

## Correct rational rotation and the complete distance certificate

Use the rational unit rotation

```text
omega=(12+5i)/13.                                        (4)
```

The original active B43 edge is

```text
(-8788,-15379) -> (-2197,-17576)                         (5)
```

through the already present generator `(6591,-2197)=L(3,-1)`. Starting at the second endpoint of
(5), the new orbit is

```text
k_0=(-2197,-17576),
k_1=( 4732,-17069)=omega k_0,
k_2=(10933,-13936)=omega k_1,
k_3=(15452, -8659)=omega k_2.                            (6)
```

The differences `k_j-k_(j-1)` are precisely the three chords in (3). Every point in (5)--(6)
has squared radius `R_L^2`, and

```text
det(p_j,k_(j-1))=-25L^2=-120670225.                      (7)
```

The complete graph here uses all ten signed base generators, permits every on-shell and off-shell
intermediate mode, and retains an edge exactly when its determinant coupling is nonzero. An exact
breadth-first search from all ten signed initial scalar modes gives the layer ledger

```text
distance       0     1     2      3
vertices      10    92   420   1298.                     (8)
```

The terminal `k_3` first appears in layer three. Only `k_0` attains that distance. Its three
distance-two terminal predecessors are

```text
(10933,-13936) through p_3,
( 9251,-11792) through p_2,
( 8523, -9166) through p_1,                              (9)
```

and each predecessor has two shortest paths. Hence there are six shortest paths, exactly the six
orders of `(p_1,p_2,p_3)`.

There is also a human-checkable 13-adic lower bound behind the enumeration:

```text
p_1=13^2(41,3),
p_2=13(477,241),
p_3=(4519,5277),                                         (10)
```

while every original base generator and every difference between two initial scalar seeds is
divisible by `L=13^3`. For a proposed path of length at most three, reduction modulo 13 forces
its net signed `p_3` multiplicity to be one: it is congruent to one modulo 13 and has absolute
value at most three. Subtract `p_3`, divide by 13, and repeat under the same length bound: the
`p_2` and `p_1` multiplicities are also one. A path of length below three is impossible. At
length three no old generator remains available, and a starting seed other than `k_0` leaves a
nonzero multiple of `L`. This proves the complete lower bound, including all off-shell routes;
activity can only remove geometric paths, not shorten them.

The six exact products of determinant couplings are

```text
-1757115733624334267640625,
-1258053276736949386890625,
-1258053276736949386890625,
 -598391294579022352890625,
 -598391294579022352890625,
 -384391102077433592578125.                              (11)
```

They have the same sign and sum to

```text
S_3=-5854395978333711339781250!=0.                       (12)
```

Thus the off-shell permutations do not cancel the intended terminal. On the scalar shell, the
relevant graph is simply the five-vertex path (5)--(6) and its Hermitian conjugate. There is no
same-shell shortcut. The unrestricted off-shell graph can branch; equation (8), rather than a
no-branching assertion, is what certifies the distance.

## The conic balance and its nonzero rational root

Let `A_epsilon=-v_0(epsilon) dot grad`, `H=-Delta`, and put

```text
Q(epsilon)=(A_epsilon b_0,(H-R_L^2)A_epsilon b_0),
alpha(epsilon)=1+epsilon/100.                             (13)
```

Use `alpha(epsilon)` on `p_a`, weight one on `p_b`, and weight `epsilon` on all three new chords.
Exact Fourier convolution gives the literal conic

```text
Q(epsilon)=L_1 epsilon+L_2 epsilon^2,                    (14)

L_1=-2223918127881909406519104,
L_2=185423461874885313607677802874/25.                   (15)
```

Besides the old root `epsilon=0`, its nonzero rational root is

```text
epsilon=1193187184800/3979371285238477,
alpha  =3979383217110325/3979371285238477.               (16)
```

The root is transverse because `Q'(epsilon)=-L_1>0`. This is the escape from the fixed-amplitude
positive increment: varying one original collision coefficient supplies the linear term in
(14), while the three new chords supply the quadratic cost.

The complete first-generation source enumeration makes the mechanism auditable. Its only double
collisions remain the four original B43 outputs

```text
m=+-(5L,0),   d_m=-40L^2,
m=+-(11L,0),  d_m= 56L^2.                                (17)
```

No new chord participates in a first-generation collision.

## Exact operator threshold

For the shape at (16), define

```text
g=A_epsilon b_0,
h=(H-R_L^2)g,
N=||h||_2^2,
C=3(h,A_epsilon^2b_0).                                   (18)
```

The exact engine gives

```text
Q=0,

N=15622736001551867063723037967244001686271695992838704463670158592000
  /15835395825780528276922761279529,

C=259512618055167757540669594537126521048339275202024151932771840000
  /15835395825780528276922761279529 >0,                  (19)

N/C=2882783756305190502406842533532083
    /47886539195910189265474702135410,

60<N/C<61.                                               (20)
```

For base strength `rho` and scalar scale `lambda`, the one-shell actual-trajectory identity on
`Q=0` is

```text
T''(0)=lambda^2 rho^2(rho C-N).                          (21)
```

Thus `rho=61`, `lambda=1/100` give the strictly positive value

```text
T''(0)=386116448502767715112650480758292299728058117638912360267912447104
       /79176979128902641384613806397645.                (22)
```

## The actual depth-three terminal jet

Let `hat b^(j)(0,k_3)` denote the `j`th physical-time derivative along the actual smooth
unit-viscosity solution. Heat factors and time derivatives of the base preserve Fourier support.
Every term reaching `k_3` below order three would therefore need a transport path of length below
three, which (8)--(10) exclude. At order three, only the word `A_0^3b_0` can arrive. Equations
(11)--(12), including the scalar phase at `k_0`, give

```text
hat b(0,k_3)=hat b'(0,k_3)=hat b''(0,k_3)=0,

hat b'''(0,k_3)
 =-361174701282394473114860580687516733852244864981809236480000000000
   /63014919439496274627661627440563270266423237333 !=0. (23)
```

Equivalently, the last number is the compact exact expression

```text
(4/25) 61^3 epsilon^3 S_3.                               (24)
```

This is an actual third terminal jet, not merely an underlying graph path or a frozen-advection
oracle.

## Clean cutoff and full launch ledger

Choose

```text
q=4L=8788,                    q^2=77228944.               (25)
```

The cutoff contains every base mode and excludes all scalar modes. The smallest squared radius
among every nonzero first child is

```text
116214709=(313/13)L^2>16L^2=q^2.                         (26)
```

The companion regression freezes all 28 distinct child radii, not just the minimum. This is
launch cleanliness only.

With `E_q=(1/2)||P_qu||_2^2`, `X=||H^(1/2)u||_2^2`, and `P=||Hu||_2^2`, the exact ledger is

```text
E_q=5688268184715631230324548996990411111135060
    /15835395825780528276922761279529,

X=27456184068537188280192030893456921399469837765520527
  /791769791289026413846138063976450,

P=265051512742677143517807776543394113724229111723640679848459
  /158353958257805282769227612795290,

D=P/X
 =21120141591766793748911052076608767799582348035702635
  /437559091134172753121671877814370041597474531.        (27)
```

The strict `eta=1` P2 margin is

```text
q^2-D
 =12672084954125130288248370561492058538226683060322629
  /437559091134172753121671877814370041597474531 >0.     (28)
```

Let `F_q=(P_qu,P_qN(u))` and use the division-free bracket and normalized signal

```text
B_q=2TE_q/X-F_q,
J_q=P^(1/4)X^(-5/4)B_q.                                  (29)
```

Direct differentiation of the actual Navier--Stokes vector field gives

```text
T(0)=T'(0)=0,             T''(0) as in (22),
F_q(0)=F_q'(0)=F_q''(0)=0,                               (30)

B_q''(0)
 =233347762849777524772231852646878960849452105360591477720567530998592401943234467259881561328244684800
  /2309640468426133657688841300482111073411113328775680801387636369800183058633
 >0.                                                       (31)
```

The signal is fixed exactly by

```text
(J_q''(0))^4=P(B_q''(0))^4/X^5>0,             J_q''(0)>0. (32)
```

The positive-chart one-sided limits are

```text
delta_q -> B_q''/T''
 =117847384984896465352669827975178034000
  /5688268184744245790581734411586810540767168903 >0,

Gamma_q=D delta_q
 =191457958238497337142749638890961661335462714707057806532376302049964099034954031378430000
  /191457958234163296803774646193686754910917636094612986073971859944401771970827357193669961
 >1.                                                       (33)
```

Taylor's theorem therefore gives a sufficiently short punctured forward positive chart with
`T`, `B_q`, and `J_q` positive. At the launch itself `T=0`, hence `sigma=0`, and quotient formulas
that divide by `T` or `sigma` are undefined. Continuity supplies some datum-dependent interval;
it supplies no universal multiple of `q^(-2)` and no prescribed residence length. That missing
quantitative persistence, not the algebraic launch or depth-three terminal, remains the relevant
gap to P1 and parabolic Morrey control.
