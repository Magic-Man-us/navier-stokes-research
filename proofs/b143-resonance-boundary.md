# B143: exact resonance boundary and parabolic-divisor handoff

Date: 2026-08-30

## Theorem and scope

Let `U0=P0+S0` be the exact B56 datum split into its grade-zero 2D3C part and
four vertical shear modes. Let `Q` be the symmetric projected rotational
Navier--Stokes bilinear form, normalized so that `Q(u,u)` is the nonlinearity.

This packet proves four statements.

1. Every nonzero projected quadratic resonance in `U0` is a planar-shear row,
   and the sum of all 160 such rows is exactly `DN(P0)S0`. The 480 remaining
   rows are exactly the nonresonant `P0` rows and have heat mismatch at least
   `48268090` in absolute value.
2. Every interaction between two B122 shear-grade Gamma modes is
   nonresonant. The universal nonzero mismatch floor is two and is sharp.
3. That sharp floor occurs in the actual first source jet of `Q(b,b)`: its 640
   underlying nonzero rows have absolute mismatch two, four, or eight. Thus
   the large launch mismatch does not propagate beyond the B122 recenter.
4. The complete parabolic divided difference remains uniformly damped even
   at small or confluent mismatch. An exact B122 normal-form identity moves
   `Q(b,b)` to a boundary term but necessarily leaves two cubic terms.

The packet also proves a conditional two-block radii handoff suitable for a
future arbitrary finite center. None of its quantitative hypotheses is
validated here. In particular, this theorem proves no Navier--Stokes
trajectory through `T4`, no nonlinear correction radius, no B106 endpoint
box, no B95 entry, no global regularity, and no Clay Millennium solution.

## Frozen inputs

| artifact | SHA-256 |
| --- | --- |
| [proofs/b122-2d3c-linearized-shear-recenter.md](b122-2d3c-linearized-shear-recenter.md) | `37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82` |
| [tests/test_b122_2d3c_linearized_shear_recenter.py](../tests/test_b122_2d3c_linearized_shear_recenter.py) | `ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55` |
| [tests/test_finite_support_clean_edge_obstruction.py](../tests/test_finite_support_clean_edge_obstruction.py) | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |
| [proofs/b125-fixed-vertical-band-global-center.md](b125-fixed-vertical-band-global-center.md) | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` |
| [tests/test_b125_fixed_vertical_band_global_center.py](../tests/test_b125_fixed_vertical_band_global_center.py) | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` |
| [proofs/b106-intermediate-handoff-frontier.md](b106-intermediate-handoff-frontier.md) | `22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea` |
| [tests/test_b106_intermediate_handoff_frontier.py](../tests/test_b106_intermediate_handoff_frontier.py) | `994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6` |
| [proofs/b95-lattice-shear-wiener-basin.md](b95-lattice-shear-wiener-basin.md) | `29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e` |
| [tests/test_b95_lattice_shear_wiener_basin.py](../tests/test_b95_lattice_shear_wiener_basin.py) | `7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04` |

The B143 test independently locks these bytes and reconstructs the exact B56
datum. The production implementation contains an independent exact Gaussian
rational Fourier algebra rather than importing test helpers.

## 1. Canonical heat-interaction rows

For occupied launch modes `p<=q`, define the unordered quadratic row

```text
C_(p,q)=P_(p+q)[u_p cross i(q cross u_q)]                 if p=q,
C_(p,q)=P_(p+q)[u_p cross i(q cross u_q)
                         +u_q cross i(p cross u_p)]       if p<q.       (1)
```

The off-diagonal row aggregates both ordered interactions before testing for
zero. There is no additional factor two. Put

```text
lambda_p=|p|^2,       lambda_q=|q|^2,       mu=|p+q|^2,
delta=mu-lambda_p-lambda_q=2 p dot q.                       (2)
```

Each nonzero row is serialized as

```text
p|q|p+q|lambda_p|lambda_q|mu|delta|three Gaussian rationals\n. (3)
```

All fractions are reduced, modes are lexicographically sorted, and the three
Gaussian components use `real/den,imag/den`.

For `P0`, the exact census is

```text
support                         40
nonzero rows                    480
resonant rows                     0
minimum |delta|            48268090
rows attaining the minimum       12
payload bytes                  75198
payload digest
36515055d7492b64f0b6ec20ac31943152318d3d0d7e8958cc477b3c31b881ec. (4)
```

For `U0`, it is

```text
support                         44
nonzero rows                    640
resonant rows                   160
payload bytes                  98722
payload digest
c5c709316e2450daeeea19cf88299b8945233afdbeaef974c78b92ba1aef1c67. (5)
```

The resonant subpayload has 23,524 bytes and digest

```text
6032aa469b7d904231328f92b8cadf325faa3f164591699293401b44defa9cd0. (6)
```

Every resonant row has one input in `P0` and one in `S0`; no two resonant rows
share an output. Their exact aggregate is `DN(P0)S0`, has 160 modes, and has
field digest

```text
7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2. (7)
```

Its four grade digests are exactly the sealed B122 grade-oracle digests. The
480-row nonresonant subpayload is byte-for-byte (4). Therefore

```text
Q(U0,U0)=Q(P0,P0)+DN(P0)S0,                                (8)
```

and B122 absorbs every launch resonance, not merely a selected subset.

## 2. Exact first-Picard interpretation

For a row with `r=lambda_p+lambda_q`, its heat-forced response is

```text
J_t(mu,r) C_(p,q)
 =[(exp(-rt)-exp(-mu t))/(mu-r)] C_(p,q),       mu!=r,
 =t exp(-mu t) C_(p,q),                         mu=r.       (9)
```

Thus the exact first Picard term splits into 480 nonresonant planar rows with
the large divisor in (4) and 160 confluent planar-shear rows. Equation (8)
identifies the confluent rows with the launch derivative of the B122
linearized shear response. This is an exact representation identity, not a
remainder estimate.

## 3. Gamma mismatch theorem

Use the orthogonal horizontal Gamma basis

```text
g1=(-46,9),       g2=(9,46),
g1 dot g2=0,      |g1|^2=|g2|^2=2197.                     (10)
```

For Gamma-coordinate modes `P=(a,b,m)` and `Q=(c,d,n)`, their physical
horizontal components are `a g1+b g2` and `c g1+d g2`. Hence

```text
Lambda(P)=2197(a^2+b^2)+m^2,
delta(P,Q)=2[2197(ac+bd)+mn].                              (11)
```

Every nonzero mismatch is an even integer and therefore has magnitude at
least two. If `m,n` both belong to `{-2,-1,1,2}`, then `mn` is nonzero and
`1<=|mn|<=4`. It cannot cancel the multiple `2197(ac+bd)`. Consequently

```text
delta(P,Q)!=0                                                (12)
```

for every pair of B122 shear grades at every time. The conclusion uses only
the invariant Gamma lattice and grade preservation, not finite support.

The lower bound two is sharp. Take Gamma modes `(0,1,1)` and `(1,0,1)`, with
physical modes and transverse coefficients

```text
p=(-46,9,1),       u_p=(-9,-46,0),
q=(9,46,1),        u_q=(-46,9,0),
k=(-37,55,2).                                               (13)
```

Then

```text
lambda_p=lambda_q=2198,       mu=4398,       delta=2,        (14)
```

and the exact coefficient in (1) is

```text
( -162578 i/2199, 241670 i/2199, -9653618 i/2199 ).          (15)
```

The 92-byte canonical row has digest

```text
b1908fe1a9195eb424055c3c6732f3982a7a8f3d20ad4f1e8b70c63ce67a4768. (16)
```

This proves sharpness on the generated lattice. It does not assert that both
coefficients in (13) occur simultaneously in the evolved `b`.

## 4. The actual B122 source jet reaches the sharp floor

Let `p,b` be the B122 triangular center:

```text
p_t=Delta p+Q(p,p),          p(0)=P0,
b_t=Delta b+DN(p)b,          b(0)=S0.                        (17)
```

Set `F=DN(P0)S0`. Differentiating the source gives

```text
d/dt Q(b,b)(0)=DN(S0)[Delta S0+F].                          (18)
```

Every mode of `S0` is a pure vertical shear. Direct projected algebra gives
`DN(S0)Delta S0=0`, so

```text
d/dt Q(b,b)(0)=DN(S0)F.                                    (19)
```

The exact field `F` has 160 modes. Pairing each of its modes with all four
shear modes produces 640 nonzero typed rows; no row vanishes. Unlike the
unordered launch rows, these rows are serialized shear-first and
generated-second, even when that order is not lexicographic. Each row still
contains both ordered advective terms and therefore represents `DN(S0)F`
without an extra factor. Their canonical payload has 112,768 bytes and digest

```text
39a0c0e054d014779efe2e6e333b9ceb494a4876a04a77d287659d670cbca9d0. (20)
```

Because the shear input has no horizontal component,

```text
delta=2 s_3 f_3.                                            (21)
```

The exact signed census is

```text
delta=-8:80,  -4:160,  -2:80,  2:80,  4:160,  8:80.         (22)
```

Thus 160 rows have absolute mismatch two, 320 have mismatch four, and 160
have mismatch eight. Aggregation by output gives exactly 360 modes and field
digest

```text
e6ece0845ad482790abf20775a0219a223bb907b7254db0d9ae765cc0ecf9f68, (23)
```

the independently sealed B125 digest for the full first B122 source
derivative.

An actual minimum-rate mismatch-two row is

```text
s=(0,0,-1),       f=(-6929,-507,-1),       k=(-6929,-507,-2),
lambda_s=1,       lambda_f=48268091,
mu=48268094,      delta=2.                                  (24)
```

Its coefficient is nonzero, and its 161-byte canonical row has digest

```text
ab1a70e8523e416772fefb36ed80904dfd51aadc5718596255aa78cc940bc383. (25)
```

Equations (20)--(25) disprove a uniform generated mismatch floor of either
`48268090` or `2197`. A quantitative normal form based only on
`1/|delta|` therefore fails at the first B122 source jet.

## 5. The parabolic divisor survives near resonance

For `mu,r>0`, the kernel in (9) is positive. Two direct estimates give

```text
J_t(mu,r)<=integral_0^t exp[-mu(t-s)] ds<=1/mu,
J_t(mu,r)<=integral_0^t exp[-rs] ds<=1/r.
```

Therefore

```text
J_t(mu,r)<=1/max(mu,r).                                    (26)
```

Also

```text
mu(t-s)+rs>=min(mu,r)t,
J_t(mu,r)<=t exp[-min(mu,r)t]<=1/[e min(mu,r)].              (27)
```

Both estimates remain valid in the confluent case. They do not divide by the
small phase difference.

For the actual mismatch-two row (24), the lesser input/output heat rate is
`48268092`, while its output frequency is below `6948`. The rational series
estimate `e>27/10` gives the pure-heat derivative-kernel bound for this row

```text
|k| sup_t J_t(mu,r)
 <6948/[(27/10)48268092]
 =1930/36201069
 <1333/25000000.                                            (28)
```

This is a real surviving damping mechanism. It bounds one pure-heat kernel,
not the nonautonomous B122 propagator and not the coefficient-weighted sum of
all rows. B121 already shows that large individual heat divisors can coexist
with a large signed aggregate when coefficients and feedback are included.

At `T4=1/2500000`, the launch and generated phase-time scales are

```text
48268090 T4=4826809/250000,
2 T4=1/1250000.                                             (29)
```

The first is order 19 while the second is below one millionth. Equation (28),
not the phase-time difference in (29), explains what damping remains.

## 6. Exact B122 normal-form identity

For smooth Gamma fields with B122 shear grades, define the symmetric Fourier
multiplier `N` by dividing every projected `Q` row by its nonzero mismatch
`delta`. Equation (12) makes this algebraically well-defined. For the heat
operator `D=partial_t-Delta`, the product rule and (2) give

```text
D N(x,y)=Q(x,y)+N(Dx,y)+N(x,Dy).                            (30)
```

Using `Db=DN(p)b` in (30),

```text
D N(b,b)=Q(b,b)
          +N(DN(p)b,b)+N(b,DN(p)b),                        (31)
```

or equivalently

```text
Q(b,b)=D N(b,b)
        -N(DN(p)b,b)-N(b,DN(p)b).                          (32)
```

Thus under the free heat Duhamel operator the quadratic correction source is
an exact parabolic boundary normal form plus two cubic terms. Dropping either
cubic term is false. Integration by parts against a full nonautonomous
linearized propagator also differentiates that propagator and creates the
corresponding center-linearization term; no full-propagator gain is claimed.
The mismatch floor two gives no small multiplier for these terms, and B143
proves no norm bound for them. Equations (31)--(32) are structural identities,
not a trajectory enclosure.

## 7. Conditional signed-core and analytic-tail handoff

The source-jet result identifies the smallest viable architecture. The
following abstract proposition makes its proof obligation precise.

Let `W` be a specified mean-zero Fourier-Wiener Banach space used by the
endpoint evaluator. Let `X=X_C x X_T` be a Banach mild-solution path class of
zero-trace, mean-zero, Hermitian, transverse Fourier fields, continuously
embedded in `C([0,T4];W)`. For an arbitrary validated center `v` with
`v(0)=U0`, let `g` be its complete PDE residual and let `f in X` be the
corresponding complete heat-Duhamel residual. Write the correction equation as

```text
(I-L)h=f+B(h,h).                                             (33)
```

The center need not be B96 or B125, but `g`, its heat-Duhamel image `f`, its
initial trace, and its endpoint evaluator must be certified. Assume
`B:X x X -> X` is a
bounded bilinear map. Split the bounded causal operator `L` into four bounded
causal blocks. Assume `I-L_CC` and `I-L_TT` have bounded causal inverses
`S_C,S_T`, and define

```text
alpha=||S_C L_CT||,       beta=||S_T L_TC||.                 (34)
```

If `alpha beta<1`, the off-diagonal preconditioned operator has square norm at
most `alpha beta` on each component. Its Neumann series therefore converges.
Every factor in that series is causal, so `I-L` has a bounded causal inverse
`R`. For

```text
d_C=||S_C f_C||,       d_T=||S_T f_T||,                     (35)
```

define the scalar component bounds

```text
Y_C=||P_C Rf||,       Y_T=||P_T Rf||.                       (36)
```

They obey

```text
Y_C<=(d_C+alpha d_T)/(1-alpha beta),
Y_T<=(d_T+beta d_C)/(1-alpha beta).                         (37)
```

Now suppose finite nonnegative directed bounds `b_(i,j,l)` satisfy

```text
||P_i R B(P_j x,P_l z)||
 <=b_(i,j,l)||P_j x|| ||P_l z||.                            (38)
```

If positive radii `rho_C,rho_T` obey

```text
Y_i+sum_(j,l)b_(i,j,l)rho_j rho_l<rho_i                    (39)
```

and there is a positive rational vector `q` such that

```text
sum_j M_(i,j)q_j<q_i,
M_(i,j)=sum_l[b_(i,j,l)+b_(i,l,j)]rho_l,                    (40)
```

then `h -> Rf+RB(h,h)` maps the closed product ball strictly into itself and
is a contraction in the weighted maximum norm determined by `q`. Banach's
theorem gives one zero-trace mild correction in that ball, unique within the
ball.

Let `a_B106` denote the exact B106 first-Picard center and set
`c_off(T4)=v(T4)-a_B106(T4)`. To reach B95, directed endpoint evaluation must
aggregate the signed Fourier coefficients of `c_off(T4)+h(T4)` before applying
the three nonnegative functionals and prove

```text
A(c_off(T4)+h(T4))<1/2,
D(c_off(T4)+h(T4))<1,
R(c_off(T4)+h(T4))<213/50.                                  (41)
```

Only after (33)--(41), every core-tail portal, the global `B(T,T)` return, and
the analytic center tail are validated may the sealed B106/B95 implication be
invoked. The small/confluent rows in (22) belong in the signed core; remote
rows may use the full divided differences (26)--(27).

## Truth boundary

B143 certifies the exact launch resonance split, the sharp Gamma mismatch
theorem, the actual first-source-jet collapse, the confluent parabolic kernel
bounds, the exact normal-form signs, and a conditional two-block radii
handoff. It rejects only a uniform phase-gap normal-form proof.

It proves no numerical evolution of `p` or `b`, no interval bound for
`Q(b,b)`, no signed core inverse, no analytic tail gain, no nonlinear radius,
no existence through `T4`, no endpoint box, no B95 entry, no arbitrary-data
three-dimensional regularity theorem, no exclusion of every finite-time
singularity, and no Clay Millennium problem solution.
