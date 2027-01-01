# Strict dark states are transport-free; a balanced same-shell packet bends negative

## Exact scope

B41 excluded a single real scalar seed because its first stretching jet is a positive sum of
squares. Multiple scalar seeds can collide at common children. This packet resolves the resulting
split:

1. for every finite one-shell 2D base and every finite higher-shell scalar support, a strict state
   with no off-radial transport is necessarily transport-free;
2. the weaker signed stretching form is genuinely indefinite, and an exact rational five-seed
   packet has `T_b'(0)=0` together with nonzero same-shell transport;
3. on the complete real five-amplitude sector containing that packet, every first-jet-balanced
   state with a nonzero scalar amplitude vector has `T_b''(0)<0`.

The explicit packet therefore cancels one stretching jet but immediately enters the negative
chart. Scaling the passive scalar makes its clean cutoff satisfy the `eta=1` instance of P2, so
the obstruction is the second-jet sign and the zero launch margin, not a selector failure.

These are exact finite-support 2D3C Navier--Stokes statements. They do not classify every signed
quadratic balance, other support/phase sectors, 3D helical bases, centered P1, finite-time blowup,
global regularity, or the Clay problem.

## Universal strict-dark classification

Let

```text
P=-P subset {|p|=r},          S_0=-S_0 subset {|k|=R},
0<r<R,                        A=-grad^perp psi dot grad,    (1)
```

where `P` is the actual finite support of the real base stream function and `S_0` is an ambient
finite Hermitian scalar support. For each nonzero scalar `b` supported in `S_0`, put
`S=supp hat b subset S_0`; every coefficient listed in `S` is then nonzero. Fourier transport is

```text
hat(Ab)(m)=sum_(p+k=m) det(p,k)hat psi(p)hat b(k).          (2)
```

Let `M_rad b` retain the coefficients in (2) with `|m|!=R`. Then, as operators on the scalar
space supported in `S_0`,

```text
boxed: ker M_rad=ker(A restricted to the scalar support).  (3)
```

More precisely, if `P` contains two nonparallel Hermitian pairs, `M_rad` is injective. If
`P={+-p_0}` is a shear, its kernel consists exactly of scalar modes parallel to `p_0`, and all of
them satisfy `Ab=0`.

The proof below applies separately to the actual support `S` of each nonzero kernel vector; it
does not assume that every ambient coordinate in `S_0` is populated.

To prove (3), choose any active `k_0` and expose the Minkowski sum `P+S` with the functional
`k_0 dot x`. The scalar maximizer is uniquely `k_0`, because every scalar mode has radius `R`.
Every maximizing `p` therefore gives a uniquely represented output `k_0+p`. Hermitian symmetry
gives `p dot k_0>=0`, so

```text
|k_0+p|^2-R^2=r^2+2p dot k_0>0.                            (4)
```

The strict-dark hypothesis makes its unique coefficient zero. Actual support then forces
`det(p,k_0)=0`, so the positive parallel mode `p_0=(r/R)k_0` belongs to `P`. Repeating this for
every active scalar mode shows that every scalar direction is a base direction.

If `P` has another direction, choose an angular neighbor `p_1` of `p_0` with gap
`theta<=pi/2`; central symmetry guarantees this choice. The chord normal exposes precisely the
base face `{p_0,p_1}`. The corresponding scalar face is `{k_0}` or `{k_0,k_1}`, with
`k_j=(R/r)p_j`. The output `k_0+p_1` is unique. Its only possible competing mixed representation
would be `k_1+p_0`, but

```text
k_1+p_0=k_0+p_1
 iff (R/r-1)(p_1-p_0)=0,                                  (5)
```

which contradicts `R>r` and `p_1!=p_0`. Its defect is at least `r^2`, while its coefficient is
nonzero. This contradicts strict darkness. Hence only a shear remains, and its kernel modes are
parallel to the shear and have zero transport. The same proof applies to the stronger map keeping
every output outside the literal scalar support.

Individual collisions do not invalidate the theorem. For the shear `P={+-(0,1)}` and scalar shell
`R^2=2`, two inputs can cancel at the child `(-1,0)`, but adjacent uniquely represented sidebands
make the complete off-radial matrix injective.

## A rational balanced packet with same-shell transport

Strict darkness is stronger than vanishing of the signed form

```text
T_b'(0)=(A_0b,(H-R^2)A_0b)
       =sum_m(|m|^2-R^2)|hat(A_0b)(m)|^2.                 (6)
```

Positive and negative radial defects can balance. The first exact chain-relevant example uses the
real divergence-free base coefficients

```text
p_1=(-3,-1),       hat v(p_1)=(1,-3),
p_2=(-3, 1),       hat v(p_2)=(-1,-3),                    (7)
```

and their real Hermitian conjugates. Every base mode has squared radius `r^2=10`; the horizontal
Leray nonlinearity vanishes. On the scalar shell `R^2=65`, use

| mode | real vertical amplitude |
| --- | ---: |
| `(-8,-1)` | `35` |
| `(-8,1)` | `35` |
| `(-7,-4)` | `5` |
| `(-4,-7)` | `7` |
| `(-1,-8)` | `16` |

and the Hermitian conjugates. On the complete real amplitude sector with these five positive
representatives, write the amplitudes as `(x,y,a,b,c)`. Exact Fourier convolution gives

```text
Q(x,y,a,b,c)
 =5840x^2-23104xy+5840y^2
  +15440a^2+36560b^2+46160c^2.                            (8)
```

For the displayed packet,

```text
Q(35,35,5,7,16)
 =-11424*35^2+15440*5^2+36560*7^2+46160*16^2=0.           (9)
```

This is not a strict dark state and not transport-free. With

```text
hat(A_0b)(m)=sum_(p+k=m)-i(hat v(p) dot k)hat b(k),        (10)
```

the same-shell outputs include

```text
hat(A_0b)(-4,-7)=-400i,       hat(A_0b)(-1,-8)=-175i,
hat(A_0b)( 1, 8)= 175i,       hat(A_0b)( 4, 7)= 400i.      (11)
```

They form one Hermitian pair of two-cycles between the last two scalar representatives. Thus
`T_b'(0)=0` does not imply transport-free data, even when actual same-shell transport survives.
This is not yet a growing-depth chain.

The cancellation is a rational family, not an isolated coincidence. Holding `x=y=35` and `a=5`
reduces (8) to

```text
36560b^2+46160c^2=13608400.                               (12)
```

Besides `(b,c)=(7,16)`, every rational slope `t` gives the second intersection, counted with
multiplicity,

```text
d(t)=-(6398+18464t)/(457+577t^2),
b(t)=7+d(t),             c(t)=16+t d(t).                  (13)
```

For these general amplitudes, the same-shell coefficients are

```text
hat(A_0b)(-4,-7)=-25ic,       hat(A_0b)(-1,-8)=-25ib,
```

with Hermitian conjugates `25ic` and `25ib`. Equation (12) prevents `b` and `c` from vanishing
together, so every member retains nonzero same-shell transport. At the rational tangent slope
`t=-3199/9232`, the parametrization returns the original point with multiplicity.

## The entire balanced cone in this sector bends negative

Let the actual unit-viscosity Navier--Stokes jets be

```text
U_1=N(U)-Lambda U,
U_2=N'(U)U_1-Lambda U_1.                                  (14)
```

Exact differentiation of the cubic stretching gives

```text
T_b''(0)=D^2T(U)[U_1,U_1]+DT(U)[U_2]=K(x,y,a,b,c),         (15)
```

where

```text
K=-3026144x^2+8377984xy-3026144y^2
  -6551264a^2-12887264b^2-15122144c^2.                    (16)
```

Set `u=x+y` and `z=x-y`. Then

```text
Q=-2856u^2+8696z^2+15440a^2+36560b^2+46160c^2,
K=581424u^2-3607568z^2-6551264a^2
  -12887264b^2-15122144c^2.                               (17)
```

On `Q=0`, eliminate `u^2` using `581424/2856=24226/119`. The result is

```text
K|_(Q=0)
 =-[218631296z^2+405550976a^2
     +647881856b^2+681262976c^2]/119<0                   (18)
```

for every nonzero scalar amplitude vector on the cone. Equality in (18) forces `z=a=b=c=0`, and
then `Q=0` forces `u=0`. Therefore no first-jet-balanced state with a nonzero scalar amplitude
vector in this complete five-amplitude real sector has a nonnegative second stretching jet. The
rational packet has

```text
T(0)=T'(0)=0,            T''(0)=-1817548800,
T(t)=-908774400t^2+O(t^3).                                (19)
```

It enters `T<0` immediately for positive time. Any smooth two-sided extension through the launch
would be negative on both local sides.

## A clean P2 cutoff does not repair the second-jet sign

For the displayed integer amplitudes, the global launch values are

```text
X=361800,       P=23495000,
D=P/X=117475/1809,       64<D<65.                         (20)
```

The first-child squared radii are

```text
25,29,37,41,53,65,85,97,109,113,125.                     (21)
```

The clean integer cutoff `q=4` contains the base and excludes the scalar plus every first child.
At the unscaled amplitude it has `E_q=20` and

```text
E_q=20,       F_q(0)=F_q'(0)=F_q''(0)=0,
B_q''(0)=(40/361800)T''(0)=-121169920/603,                (22)

(J_q''(0))^4
 =395680606161238000201508061184
  /64032740823333042041437179225,                         (23)
J_q''(0)<0.
```

The unscaled packet is not P2-eligible at `q=4`, but passive-scalar amplitude scaling removes that
issue without changing the support, balance, or transport graph. Replace `b` by `lambda b`. Then

```text
X(lambda)=400+361400lambda^2,
P(lambda)=4000+23491000lambda^2.                           (24)
```

For `eta=1`, the clean cutoff satisfies P2 exactly when

```text
D(lambda)=P(lambda)/X(lambda)<=16
 iff lambda^2<=12/88543.                                  (25)
```

Choose `lambda=1/100`. The five scalar amplitudes become

```text
(7/20,7/20,1/20,7/100,4/25),
X=21807/50,       P=63491/10,
D=317455/21807<16.                                        (26)
```

The same-shell coefficients in (11) become `-4i,-7i/4,7i/4,4i`, so transport remains nonzero.
All scalar-quadratic stretching jets scale by `lambda^2`, giving

```text
T(0)=T'(0)=0,       T''(0)=-4543872/25,
F_q(0)=F_q'(0)=F_q''(0)=0,
B_q''(0)=-121169920/7269,                                 (27)

(J_q''(0))^4
 =427702189670707161026498375188480000000000000
  /13768235737815814259062124808626146047,
J_q''(0)<0.                                                (28)
```

Thus `q=4` is clean at launch, and the strict `eta=1` P2 inequality persists on a sufficiently
short forward window by continuity of `D`. At launch `T=J_q=0` and the positive chart margins
vanish. Its first nonzero jets point into `T<0` and `J_q<0`; it is not a centered positive-chart
packet.

For completeness, for any cutoff `q<R` and any scalar launched on the `R` shell,

```text
F_q'(0)=||P_qA_0b||_2^2.                                  (29)
```

Indeed `P_qb_0=0` and `P_qb_t(0)=P_qA_0b`, so the product rule for
`F_q=(P_qb,P_qA(t)b)` gives (29). At the unscaled amplitude, every `eta=1` P2 cutoff below the seed
shell lies in the tiny interval `sqrt(D)<=q<sqrt(65)` and already includes inward children. Its
spectral projector is the same as the integer `q=8` projector, for which

```text
F_q'(0)=911370,          B_q'(0)=-911370<0.                (30)
```

The first eligible integer cutoff is `q=9`, which includes the seed shell. Exact differentiation
then gives `F_q'(0)=-822220` and `B_q'(0)=822220`, but (19) makes `T<0`; hence the forward ratio
`B_q/T` is negative. This unscaled comparison explains why moving the cutoff is not a substitute
for the clean rescaling (26).

## Truth boundary

- Every strict off-radial dark state for a finite higher-shell scalar over a finite real one-shell
  2D base is transport-free; the only kernel is the parallel kernel of a one-pair shear.
- Signed radial defects can nevertheless balance. The rational packet (7)--(11) has exact
  `T_b'(0)=0` and nonzero same-shell transport.
- Every balanced state with a nonzero scalar amplitude vector in its complete real five-amplitude
  sector has `T_b''(0)<0`.
- The rational family (12)--(13) shows that this balance is not an isolated arithmetic point.
- After the exact scalar rescaling (26), the cutoff is clean at launch, satisfies the `eta=1`
  instance of P2 on a short forward window, retains same-shell transport, and still has a negative
  first nonzero signal jet.
- At launch the rescaled packet has zero positive-chart margins, and it moves immediately into
  negative stretching; it is not a centered-P1 counterexample.
- The same-shell transport is a two-cycle, not a growing-depth terminal chain.
- Other signed-balance sectors, phase freedoms, shells, 3D helical bases, and observation
  geometries remain open.
- No centered-P1 theorem or counterexample, critical Morrey theorem, terminal continuation,
  global regularity theorem, or Clay solution follows.
