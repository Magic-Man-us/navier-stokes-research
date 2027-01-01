# A phase-balanced packet escapes the negative second-jet cone

## Exact scope

This note gives an exact smooth 2D3C Navier--Stokes launch at unit viscosity. A phase rotation of
one scalar seed balances the first stretching jet, and increasing the fixed one-shell base to its
minimal positive integer strength makes the second stretching jet positive. A clean sharp cutoff
then has a positive first nonzero division-free signal jet while satisfying the `eta=1` P2
inequality for a short forward time.

The construction is local and finite-support only at launch. It produces a punctured forward
positive chart, but the launch margins vanish. It gives no universal residence length of order
`c_0 q^(-2)`, is not a centered-P1 theorem or counterexample, and is not a growing-depth
transport graph. Nothing here proves finite-time blowup, global regularity, or the Clay problem.

## Universal launch identity

Let `H=-Delta`. Take a real one-shell two-dimensional Euler base `v` with

```text
H v=r^2 v,              N(v)=0,
```

and a real vertical scalar `b` on the higher shell `H b=R^2 b`. The corresponding 2D3C solution
has horizontal part `v_t=-r^2v` and vertical equation

```text
b_t=A(t)b-Hb,           A(t)=-v(t) dot grad.               (1)
```

At launch, `A_t=-r^2A` and `A_tt=r^4A`. The operator `A` is skew-adjoint and `H` is
self-adjoint. Write

```text
T=(Hb,Ab),              a=Ab,
g=(H-R^2)a,             Q=(a,g).                           (2)
```

The first two scalar jets are

```text
b_1=a-R^2b,
b_2=A^2b-(r^2+R^2)a-Ha+R^4b.                              (3)
```

Differentiating `(Hb,Ab)` once and using `Hb=R^2b` gives

```text
T(0)=0,                 T'(0)=Q.                           (4)
```

For the second derivative, the product rule gives the directly checkable expression

```text
T''(0)
 =(Hb_2,Ab)+2(Hb_1,A_tb+Ab_1)
   +(Hb,A_tt b+2A_tb_1+Ab_2).                             (5)
```

Substitute (3), move `H` by self-adjointness, move `A` by skew-adjointness, and collect the
`A^2b`, `Ha-R^2a`, and `Q` terms. This yields the exact operator identity

```text
boxed:
T''(0)=3(g,A^2b)-||g||_2^2-(3r^2+4R^2)Q.                 (6)
```

No sign was discarded in (6). In particular, on the balanced cone `Q=0`, positivity is a
competition between a cubic return and a quadratic radial-defect cost; it is not universally
negative once phases and the base strength are allowed to vary.

## Exact phase-balanced packet

Use `r^2=10`, `R^2=65`, and the normalized real base coefficients

```text
p_1=(-3,-1,0),     hat v_0(p_1)=( 1,-3,0),
p_2=(-3, 1,0),     hat v_0(p_2)=(-1,-3,0),                (7)
```

together with their Hermitian conjugates. Put `v=rho v_0`. On the scalar shell, prescribe the
vertical coefficients at the five negative representatives

| mode | coefficient of `b_0` |
| --- | ---: |
| `(-8,-1,0)` | `35` |
| `(-8, 1,0)` | `35` |
| `(-7,-4,0)` | `5` |
| `(-4,-7,0)` | `7` |
| `(-1,-8,0)` | `-16i` |

and prescribe every opposite mode by Hermitian conjugacy. In particular, the last conjugate is
`hat b_0(1,8,0)=+16i`; this sign is part of the certificate.

Let `A_0=-v_0 dot grad`. Exact rational Fourier convolution gives

```text
Q_0=((H-65)A_0b_0,A_0b_0)=0,
N=||(H-65)A_0b_0||_2^2=1817548800,
C=3((H-65)A_0b_0,A_0^2b_0)=30191616.                    (8)
```

Because `A=rho A_0`, identity (6) reduces to

```text
T''(0)=rho^2(rho C-N).                                    (9)
```

The exact threshold is

```text
N/C=295825/4914,             60<N/C<61.                  (10)
```

Thus `rho=61` is the minimal positive integer strength for this fixed normalized base and fixed
phase packet. It gives

```text
T(0)=T'(0)=0,             T''(0)=89824106496>0.           (11)
```

This does not contradict the negative-cone result for the former real five-amplitude sector:
the coefficient at `(-1,-8,0)` has been rotated from real to purely imaginary, and the base has
been scaled.

## Transport survives, but depth does not grow

At `rho=61`, the nonzero same-shell coefficients of `A b_0` are exactly

```text
(-4,-7,0): -24400,       (-1,-8,0): -10675i,
( 1, 8,0):  10675i,      ( 4, 7,0): -24400.              (12)
```

The underlying directed same-shell graph consists of exactly two reciprocal cycles,

```text
(-4,-7,0) <-> (-1,-8,0),
( 4, 7,0) <-> ( 1, 8,0).                                 (13)
```

Consequently there is nontrivial same-shell transport, but only an underlying depth-1
reciprocal edge in each direction. This is not a growing-depth transport graph and supplies no
delayed causal chain.

## Clean `q=4` scaled certificate

Now replace `b_0` by `lambda b_0` with `lambda=1/100`, keeping `rho=61`. The last Hermitian pair
is explicitly

```text
hat b(-1,-8,0)=-4i/25,       hat b(1,8,0)=+4i/25.         (14)
```

The exact launch ledger is

```text
E_4=74420,
X=74421807/50,
P=148863491/10,
D=P/X=744317455/74421807<16,                              (15)

T=T'=0,                 T''=5614006656/625,
F_4=F_4'=F_4''=0.                                             (16)
```

Here `E_4=(1/2)||P_4u||_2^2`, `X=||H^(1/2)u||_2^2`, `P=||Hu||_2^2`, and
`F_4=(P_4u,P_4N(u))`. The first-child squared radii are exactly

```text
25,29,37,41,53,65,85,97,109,113,125.                     (17)
```

Thus `q=4` contains the base and excludes the scalar seeds and every first child. This cleanliness
claim is only at launch; nonlinear evolution need not preserve it. The strict inequality in
(15) is exactly the `eta=1` P2 condition and, by continuity, persists on some sufficiently short
forward interval. No assertion is made for arbitrary `eta`.

Use the division-free bracket and signal

```text
B_4=2T E_4/X-F_4,
J_4=P^(1/4)X^(-5/4)B_4.                                  (18)
```

Since `T=T'=F_4=F_4'=F_4''=0` at launch,

```text
B_4''=111411833423872/124036345>0,

(J_4'')^4
 =1146788920388385535944472660559583301736130784673539690683223244800000
  /864603277483302316578471459697063449940982155839637913465092367746047,
J_4''>0.                                                   (19)
```

Smooth local existence and Taylor's theorem therefore give the exact leading expansions

```text
T(t)=(2807003328/625)t^2+O(t^3),
B_4(t)=(55705916711936/124036345)t^2+O(t^3).              (20)
```

Hence `T`, `B_4`, and `J_4` are positive on a sufficiently short punctured forward interval.
On that interval define

```text
delta_4=2E_4/X-F_4/T,              Gamma_4=D delta_4.
```

The one-sided limits are

```text
delta_4(t) -> B_4''/T''=7442000/74421807,
Gamma_4(t) -> 5539210500110000/5538605357145249>0.         (21)
```

Thus this is a punctured forward positive chart with positive limiting gap. At the launch itself,
`T=0`, so `sigma=T/(XP)^(3/4)=0`; in short, launch sigma is zero. The quotient definition of
`delta_4` and any formula dividing by `sigma` are undefined there, even though the division-free
quantities and their jets are exact.

## Truth boundary

- Identity (6) is universal for the stated one-shell 2D3C launch and is derived from the actual
  unit-viscosity Navier--Stokes jets.
- The packet (7)--(11) has `Q=T'(0)=0`, surviving same-shell transport, and `T''(0)>0` at the exact
  minimal positive integer strength `rho=61` for this packet.
- After `lambda=1/100`, the `q=4` launch is clean, strictly `eta=1` P2-eligible, and has positive
  first nonzero `T`, `B_4`, and `J_4` jets.
- Positivity holds only on an unspecified short punctured forward interval. It supplies no
  universal residence length and no two-sided or centered window estimate.
- The same-shell mechanism is two reciprocal cycles, not a growing-depth transport graph.
- This is not a centered-P1 theorem or counterexample, a critical Morrey estimate, a continuation
  theorem, a global regularity theorem, or a solution of the Clay problem.
