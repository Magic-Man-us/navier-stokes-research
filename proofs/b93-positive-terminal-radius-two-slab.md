# B93: positive-terminal-radius two-slab continuation

## Theorem and exact scope

Let `U0` be the exact 44-mode B56 datum and let viscosity be one on

```text
T^3=(R/2pi Z)^3.
```

Define the first-slab parameters

```text
h1=1/1024000000000,
alpha1=100000000,
rho_*=1/100000,
rho1(t)=rho_*+alpha1(h1-t),       0<=t<=h1,               (1)
```

and the second-slab parameters

```text
h2=1/15000000000000,
alpha2=150000000,
rho2(tau)=alpha2(h2-tau),         0<=tau<=h2.              (2)
```

Then the full infinite-dimensional periodic Navier--Stokes mild equation with
datum `U0` has a solution through

```text
T=h1+h2=2003/1920000000000000
       =1.0432291666666666...e-12.                        (3)
```

On the first slab the solution belongs to the coefficient-Wiener space with
radius `rho1`; at `t=h1` it obeys the strict analytic endpoint bound

```text
sum_k exp(|k|/100000)|u_k(h1)|_2 < 9280000.               (4)
```

After shifting time by `h1`, the solution belongs to the coefficient-Wiener
space with radius `rho2`.  The second construction is a generic norm-only
continuation from the actual endpoint in (4).  It does not replace that
endpoint by a computed finite Fourier center.

The solution is unique among mild solutions in these two piecewise
variable-radius spaces.  This is not a Galerkin statement: every Fourier mode
of each error belongs to the relevant complete Wiener space.

## Frozen provenance

The proof depends on the B92 construction and directly reuses the B56 datum
and exact Gaussian-rational Fourier operations.  A promotion executable must
verify these exact hashes before accepting a certificate and must reconstruct
the datum and the new weighted launch enclosure after all imports:

```text
proofs/b92-decreasing-radius-first-slab.md
  910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e
tests/test_b92_decreasing_radius_first_slab.py
  47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195
proofs/b56-attenuated-two-scale-launch.md
  6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
tests/test_b56_attenuated_two_scale_launch.py
  18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
tests/test_finite_support_clean_edge_obstruction.py
  a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
```

The reconstructed launch has support 44, is Hermitian, mean zero, and
transverse, and has canonical digest

```text
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4. (5)
```

The independent exact pre-promotion scout was

```text
/tmp/b93_positive_terminal_radius_scout.py
  2e355abc1aaf7193c8d160a3862ed2a005ad5c098a1b7a9a31320381596874bb
```

That scratch hash corroborates the new launch enclosure and the generic
second-slab mechanism.  It predates the sharper second-slab parameters in
(2), which are independently closed by the displayed rational arithmetic
below.  The scratch file is not a permanent theorem executable.

## The complete variable-radius spaces

For a nonnegative affine radius `rho` on `[0,h]`, define

```text
W_rho(v)(t)=(exp(rho(t)|k|)v_k(t))_(k in Z^3),

X(rho,h)
 ={v: W_rho(v) belongs to C([0,h],ell1(Z^3;C^3))},

||v||_(rho,h)
 =sup_(0<=t<=h) sum_k exp(rho(t)|k|)|v_k(t)|_2.           (6)
```

Work in the closed subspace of Hermitian, mean-zero coefficients transverse
to `k`.  The transform `W_rho` is an isometry into a closed subspace of
`C([0,h],ell1)`, so (6) is a Banach space and endpoint evaluation is
continuous.  These are coefficient norms; no torus-volume factor occurs in
them.

Use the repository convention `B(v,w)=P[v cross curl(w)]`.  For
divergence-free inputs pair before taking absolute values:

```text
Q(v,w)=(B(v,w)+B(w,v))/2
      =-(1/2)P div(v tensor w+w tensor v).                 (7)
```

Then `Q(u,u)=B(u,u)` and, at `k=p+q`,

```text
|Q(v,w)_k|
 <=|k| sum_(p+q=k)|v_p|_2|w_q|_2.                        (8)
```

There is no extra factor two: after relabeling ordered pairs, the second
tensor convolution equals the first.  At `k=0`, the output derivative makes
the coefficient zero before a convention for `P_0` is needed.

## Positive-offset bilinear lemma

Let

```text
rho(t)=rho_T+alpha(h-t),       rho_T>=0,
tau=t-s,
Ppq=|p|+|q|,
k=p+q.
```

Triangle inequality gives the exact decomposition

```text
rho(t)|k|-rho(s)Ppq
 =[rho_T+alpha(h-t)](|k|-Ppq)-alpha tau Ppq
 <=-alpha tau Ppq
 <=-alpha tau |k|.                                      (9)
```

Thus a positive terminal radius only adds a nonpositive triangle-defect term;
it does not worsen the B92 bilinear constant.  For

```text
mathcal B(v,w)(t)
 =integral_0^t exp((t-s)Delta)Q(v,w)(s) ds
```

equations (8)--(9) imply

```text
||mathcal B(v,w)||_(rho,h)
 <=beta(alpha,h)||v||_(rho,h)||w||_(rho,h),               (10)

beta(alpha,h)=integral_0^h K_alpha(tau)d tau,
K_alpha(tau)=sup_(r>=0) r exp[-tau r^2-alpha tau r].
```

The kernel bounds

```text
K_alpha(tau)<=(2e tau)^(-1/2),
K_alpha(tau)<=(e alpha tau)^(-1)                          (11)
```

make the map continuous from `X x X` to `X`.  Splitting at
`2/(e alpha^2)<h` yields

```text
beta(alpha,h)
 <=[2+log(e alpha^2 h/2)]/(e alpha).                      (12)
```

The integrable `tau^(-1/2)` majorant also supplies dominated convergence at
each endpoint and will be used in the whole-space uniqueness argument.

## Exact first-slab gain and launch enclosure

For (1),

```text
alpha1^2 h1=78125/8,
8/3<e<3,
e alpha1^2 h1/2<234375/16<(8/3)^10<e^10,
(8/3)^10-234375/16=3340259809/944784>0,
1/e<3/8.
```

Hence (12) gives the strict rational witness

```text
beta1<9/200000000.                                       (13)
```

The initial radius is now

```text
rho1(0)=1/100000+1/10240=689/6400000.                    (14)
```

Put

```text
A1=sum_k exp(rho1(0)|k|)|U0_k|_2.                        (15)
```

Square-root every exact squared mode radius and coefficient magnitude upward
on denominator `10^12`.  Enclose every exponential by its rational Taylor
polynomial through degree 60 and the positive geometric tail

```text
term_61/(1-5/62).
```

The maximum upward exponential argument is

```text
6102052804052604373/1600000000000000000<5.               (16)
```

The resulting exact rational upper enclosure has fraction digest

```text
04b0c9843f91196255c23bd94b753f505455b2e9582ea1769eb6c06cb06155a4  (17)
```

and satisfies the independently checkable strict chain

```text
A1<=A1_up<5330979<16000000/3,
16000000/3-5330979=7063/3>0.                             (18)
```

The decimal `A1_up=5330978.7872520545...` is diagnostic only.  The theorem
uses the exact upward fraction, its digest, and (18).

## First-slab fixed point and analytic endpoint

Write

```text
H1(t)=exp(t Delta)U0,
D11=mathcal B1(H1,H1),
c1=H1+D11,
Abar1=16000000/3,
zbar1=(9/200000000)Abar1=6/25,
x1=1/2.                                                   (19)
```

Heat contraction with the decreasing weight and (10) give

```text
||H1||_X<=A1,
||D11||_X<=beta1 A1^2,
||c1||_X<=A1(1+z1),        z1=beta1 A1<zbar1.             (20)
```

The exact first-Picard defect is

```text
delta1=c1-H1-mathcal B1(c1,c1)
      =-2mathcal B1(H1,D11)-mathcal B1(D11,D11),
||delta1||_X<=A1 z1^2(2+z1).                             (21)
```

For `u=c1+e1`, the error satisfies

```text
e1=-delta1+2mathcal B1(c1,e1)+mathcal B1(e1,e1),
e1(0)=0.                                                  (22)
```

On `||e1||_X<=A1 x1`, monotonicity in the nonnegative variables gives

```text
||Phi1(e1)||_X/A1
 <=zbar1^2(2+zbar1)
   +zbar1[2(1+zbar1)x1+x1^2],
Lip(Phi1)<=2zbar1(1+zbar1+x1).                           (23)
```

Exact arithmetic is

```text
defect ratio             2016/15625,
self-map upper            15207/31250,
self-map margin              209/15625,
contraction upper             522/625,
contraction margin            103/625.                   (24)
```

Thus Banach's theorem supplies the full first-slab mild solution with

```text
||e1||_X<=A1/2<8000000/3.                                (25)
```

Since endpoint evaluation in (6) is continuous and `rho1(h1)=rho_*`,

```text
||u(h1)||_(ell1,rho_*)
 <=||c1||_X+||e1||_X
 <Abar1(1+zbar1+x1)
 =9280000.                                                (26)
```

This is a bound on the actual infinite-dimensional endpoint.  It is not a
bound on a truncated center and is not a physical `H1` norm.

## Generic time-shifted second slab

Let

```text
V0=u(h1),
A2=||V0||_(ell1,1/100000)<Abar2=9280000,
H2(tau)=exp(tau Delta)V0,
D12=mathcal B2(H2,H2),
c2=H2+D12.                                                (27)
```

No coefficient of `V0` is asserted to have been computed.  Closedness of the
first-slab space implies that `V0` is Hermitian, mean zero, and transverse,
so it is admissible initial data for the same abstract theorem.

For (2),

```text
alpha2^2 h2=1500,
(8/3)alpha2^2 h2-2=3998>0,
e alpha2^2 h2/2<2250<(8/3)^8<e^8,
(8/3)^8-2250=2014966/6561>0.
```

Equations (11)--(12) therefore give

```text
beta2<10*(3/8)/150000000=1/40000000,
z2=beta2 A2<zbar2
 =(1/40000000)(9280000)=29/125.                          (28)
```

Choose `x2=1/2`.  Repeating (20)--(23), now with `V0`, gives

```text
defect ratio
 =zbar2^2(2+zbar2)
 =234639/1953125,

self-map upper
 =3624681/7812500,
self-map margin
 =1/2-self-map
 =281569/7812500>0,

contraction upper
 =2zbar2(1+zbar2+1/2)
 =12557/15625,
contraction margin
 =3068/15625>0.                                          (29)
```

Hence the second Banach fixed point exists in the full error ball

```text
||u(h1+tau)-c2(tau)||_(rho2,h2)
 <=A2/2<4640000.                                          (30)
```

## Gluing and uniqueness

The first construction gives `u(h1)=V0`; the second is initialized by that
same coefficient field.  For `t=h1+tau`, substitute the first-slab mild
formula for `V0` into

```text
u(h1+tau)
 =exp(tau Delta)V0
  +integral_0^tau exp((tau-s)Delta)Q(u,u)(h1+s) ds.
```

The heat semigroup property converts the first term into the launch heat term
plus the first-slab Duhamel integral.  After the time translation in the
second integral, the two integrals join exactly into the Duhamel integral on
`[0,h1+tau]`.  The concatenated path therefore solves the original full mild
equation on `[0,T]`, not two disconnected equations.

For whole-space uniqueness, let `u,v` be two mild solutions with the same
initial datum in the relevant slab space.  On a subinterval their difference
has factor

```text
beta_delta(||u||_X+||v||_X),
```

where `beta_delta` is the integral of the kernel in (10) over the subinterval.
The integrable majorant in (11) makes `beta_delta` tend to zero with the
subinterval length.  A uniformly short finite cover first proves equality on
the first slab and then, from the common endpoint, on the second.  This proves
the stated piecewise-space uniqueness; it is not merely uniqueness inside the
two contraction balls.  Standard heat smoothing gives the usual smooth
solution at every positive time in the certified interval.

## Separate retained-radius corollary

This paragraph is an alternative to the main second slab, not a third slab
after it.  Replace (2) by

```text
h2_ret=1/30000000000000,
rho2_ret(tau)=1/200000+150000000(h2_ret-tau).              (31)
```

Then `rho2_ret(0)=1/100000`, `rho2_ret(h2_ret)=1/200000`, and

```text
alpha2^2 h2_ret=750,
(8/3)alpha2^2 h2_ret-2=1998>0,
(8/3)^8-1125=9396091/6561>0.                             (32)
```

The same deliberately coarse caps (28)--(30) remain valid.  This alternative
therefore certifies the solution through

```text
h1+h2_ret=1939/1920000000000000
         =1.0098958333333333...e-12                       (33)
```

while retaining analytic radius `1/200000`.  No third slab is proved here.

## Validation contract and nonclaims

A permanent executable for this proof must fail closed on every source hash
listed above; reconstruct the support, launch digest, symmetry, mean, and
transversality; reproduce the exact enclosure digest (17); validate all
rational logarithm witnesses; validate both fixed-point ledgers; and reject
forged radii, caps, margins, source locks, endpoint semantics, and scope.

This theorem is local and specific to the frozen B56 datum.  It does not claim
that (3) is optimal or maximal, does not certify another interval of length
`h1`, and does not compute the endpoint Fourier field.  It proves no B87
small-data or shear-basin entry, no global continuation, no arbitrary-data
regularity, no blowup or singularity result, and no Clay Millennium problem
solution.
