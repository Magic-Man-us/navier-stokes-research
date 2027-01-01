# B125: fixed-vertical-band global projected center

Date: 2026-08-29

## Theorem and exact scope

Let `T3=(R/2pi Z)^3` carry normalized Haar measure. Let `E_K` be the
orthogonal Fourier projection onto vertical grades `|k_3|<=K`, where `K` is
an integer with `K>=0`, and let

```text
Q(u,u)=P_sigma[u cross curl u]
      =-P_sigma[(u dot grad)u].                            (1)
```

For every smooth periodic divergence-free datum `c_0` satisfying
`E_Kc_0=c_0`, the projected equation

```text
c_t=Delta c+E_KQ(c,c),                  c(0)=c_0           (2)
```

has a unique global smooth solution. The proof below is internal to the
periodic projected equation. It does not assume or cite global smoothness for
the unprojected three-dimensional equation.

The exact B56 datum belongs to `range(E_K)` precisely when `K>=2`; this is a
B56 containment threshold, not a restriction on the abstract theorem. For
that datum the smallest projected center is `K=2`.

The proof constant in the final Gronwall exponent is proportional to
`(2K+1)^2`. Thus the displayed bound grows exponentially in a quadratic
function of the band width, `exp(C(2K+1)^2)`; the bound itself is not
quadratic in `K`. No estimate uniform in `K` is proved.

## Frozen evidence and provenance

| artifact | SHA-256 |
| --- | --- |
| [proofs/b56-attenuated-two-scale-launch.md](b56-attenuated-two-scale-launch.md) | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| [tests/test_b56_attenuated_two_scale_launch.py](../tests/test_b56_attenuated_two_scale_launch.py) | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| [proofs/b122-2d3c-linearized-shear-recenter.md](b122-2d3c-linearized-shear-recenter.md) | `37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82` |
| [tests/test_b122_2d3c_linearized_shear_recenter.py](../tests/test_b122_2d3c_linearized_shear_recenter.py) | `ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55` |
| [tests/test_finite_support_clean_edge_obstruction.py](../tests/test_finite_support_clean_edge_obstruction.py) | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |

The promoted derivation came from scratch note
`/tmp/b125_vertical_band_center.md`, SHA-256
`69e27cb9f890a6bcd0bed11536ab482c5d4c6f1d4847c4d472b9fe1383cc8c76`.
The independent hostile derivation was
`/tmp/b125_fixed_band_hostile_derivation.md`, SHA-256
`a6935b90fbbddffb23588fdb05e2bac21a94c72c7c95bf4fa142596219ba5b8c`.
Those scratch artifacts are provenance records, not runtime dependencies of
the permanent executable.

## 1. Projection algebra and vertical-band invariance

Both `E_K` and periodic Leray projection are real self-adjoint diagonal
Fourier multipliers. They commute with each other, with every
constant-coefficient derivative, and with `Delta`:

```text
E_KP_sigma=P_sigmaE_K,
[E_K,partial_j]=[E_K,Delta]=0.                            (3)
```

Consequently transversality and Hermitian reality are preserved. Applying
`I-E_K` to (2) gives

```text
partial_t(I-E_K)c=Delta(I-E_K)c,
(I-E_K)c(0)=0,
```

and uniqueness for the heat equation yields

```text
E_Kc(t)=c(t)                                               (4)
```

throughout every local lifespan.

Equivalently, writing

```text
c(t,x_h,z)=sum_(|n|<=K)c_n(t,x_h)exp(inz),                (5)
```

the retained grades solve the finite family of two-dimensional PDEs

```text
partial_t c_n=(Delta_h-n^2)c_n
 -P_n sum_(p+q=n; |p|,|q|<=K)
       [(c_(p,h) dot grad_h)c_q+i q c_(p,3)c_q],

div_h c_(n,h)+i n c_(n,3)=0.                              (6)
```

For nonzero `(k_h,n)`, `P_n` has symbol

```text
I-(k_h,n) tensor (k_h,n)/(|k_h|^2+n^2).                  (7)
```

This is a finite coupled family of PDEs on `T2`, not a finite-dimensional
ODE. Vertical derivatives are bounded multipliers inside a fixed band, but
horizontal derivatives remain unbounded.

## 2. Exact energy identity and removal of the mean

Self-adjointness, (4), and periodic incompressible transport skew-symmetry
give

```text
<c,E_KQ(c,c)>=<E_Kc,Q(c,c)>=<c,Q(c,c)>=0.                 (8)
```

Therefore every smooth solution satisfies the exact identity

```text
(1/2)d/dt||c(t)||_2^2+||grad c(t)||_2^2=0,

||c(t)||_2^2+2 integral_0^t||grad c(s)||_2^2 ds
 =||c_0||_2^2.                                            (9)
```

The spatial mean `m` is conserved because the mean of
`(c dot grad)c=div(c tensor c)` vanishes. For a nonzero mean, write `c=m+v`
and translate `v(t,x)` by the constant drift `m`; the translated fluctuation
satisfies (2), remains in the same vertical band, and all norms below are
translation invariant. It is therefore sufficient to prove the estimates for
mean-zero data.

For a mean-zero datum, Poincare and (9) imply

```text
||c(t)||_2^2<=exp(-2t)||c_0||_2^2,
integral_0^infinity||grad c(t)||_2^2dt<=||c_0||_2^2/2.    (10)
```

The constant drift is skew in the `L2` and `H1` identities, so the mean
reduction loses no estimate.

## 3. Self-contained fixed-band Ladyzhenskaya inequality

Put

```text
N=2K+1,                         C_*=7744/49.               (11)
```

On normalized `T2`, the exact inequality `pi<22/7` gives
`C_*>16pi^2`. For a scalar horizontal field `f`, the one-dimensional
fundamental theorem applied to `|f|^2` on each period gives

```text
integral_(x2) sup_(x1)|f|^2
 <=||f||_2^2+4pi||f||_2||partial_1f||_2,                  (12)
```

and the symmetric estimate with the coordinates exchanged. Since
pointwise `|f|^4` is bounded by the product of these two directional
suprema, integration, Cauchy--Schwarz, and

```text
(a+b)(a+d)<=2a^2+b^2+d^2
```

give

```text
||f||_(L4(T2))^4
 <=16pi^2||f||_2^2(||f||_2^2+||grad_hf||_2^2)
 <C_*||f||_2^2(||f||_2^2+||grad_hf||_2^2).               (13)
```

Applying (13) to `|F|` and using
`|partial_j|F||<=|partial_jF|` proves the same bound for vectors and fixed
finite tensors without a component-count factor.

Now let `F` have vertical support in `[-K,K]` and write
`F=sum F_n(x_h)e^(inz)`. Cauchy--Schwarz in the `N` vertical coefficients
gives

```text
sup_z||F(.,z)||_(L2_h)^2<=N||F||_2^2.                    (14)
```

Apply (13) to each horizontal slice and use (14) only on its first factor.
Integration in `z` gives the fixed-band inequality

```text
||F||_4^4
 <=C_*N||F||_2^2(||F||_2^2+||grad_hF||_2^2).             (15)
```

For `F=c`, equations (10) and (15) yield the global spacetime estimate

```text
integral_0^infinity||c||_4^4dt
 <=(3/4)C_*N||c_0||_2^4.                                 (16)
```

Indeed, the `||c||_2^4` contribution is at most `||c_0||_2^4/4`, while
the mixed contribution is at most
`sup||c||_2^2 integral||grad_hc||_2^2<=||c_0||_2^4/2`.

## 4. Global `H1` estimate

Set

```text
X=||grad c||_2^2,                    Z=||Delta c||_2^2.
```

Since `-Delta c` is divergence free and remains in the band,
self-adjointness removes `E_K` and Leray may be removed against the test.
Thus

```text
(1/2)X'+Z
 =<Q(c,c),-Delta c>
 <=||c||_4||grad c||_4Z^(1/2).                            (17)
```

Apply (15) to the nine components of `grad c`. Fourierwise,

```text
X<=Z,                        ||grad_hgrad c||_2^2<=Z,
```

and hence

```text
||grad c||_4^2<=(2C_*NXZ)^(1/2).                          (18)
```

Substitute (18) into (17) and use the exact Young inequality

```text
aZ^(3/4)<=Z/2+(27/32)a^4.                                (19)
```

This gives

```text
X'+Z<=(27/8)C_*N||c||_4^4X.                              (20)
```

Equations (16), (20), and Gronwall produce the explicit fixed-band bound

```text
sup_(t>=0)||grad c(t)||_2^2
 <=||grad c_0||_2^2
   exp[(81/32)C_*^2(2K+1)^2||c_0||_2^4].                 (21)
```

The coefficient in the exponent is exactly `(81/32)C_*^2N^2`. It is finite
for fixed `K`, but (21) is numerically enormous for B56.

## 5. Noncircular construction, uniqueness, and smoothness

The preceding estimates close existence rather than assuming the desired
smooth solution. Project (2) additionally onto a horizontal Fourier box
`|k_1|,|k_2|<=J`. The resulting finite system is an ODE with a local smooth
solution. Its real orthogonal projection preserves (4), (8), and all
estimates (9)--(21), with constants independent of `J`.

On every finite time interval, (20) and Gronwall give a uniform
`L_infinity H1` bound, and the same inequality after time integration gives
a uniform `L2 H2` bound. Equation (16) gives `c in L4_tL4`. In the weak
form,

```text
|<Q(c,c),phi>|<=||c||_4^2||grad phi||_2,
```

so `Q(c,c) in L2_tH^(-1)` and equation (2) controls `c_t` in
`L2_tH^(-1)`. Aubin--Lions compactness on each finite time interval supplies
a subsequence converging strongly enough on the finite family of
two-dimensional grades to pass the quadratic term, producing

```text
c in L_infinity([0,T];H1) intersect L2([0,T];H2)          (22)
```

for every finite `T`.

For two such solutions with the same datum, put `d=c_1-c_2`. The means agree,
and skewness leaves the explicit difference bound

```text
|<Q(c_1,c_1)-Q(c_2,c_2),d>|
 <=||d||_4^2||grad c_1||_2.                              (22a)
```

Applying (15) to `d`, using Poincare, and then Young gives

```text
(1/2)d/dt||d||_2^2+(1/2)||grad d||_2^2
 <=C_K(||grad c_1||_2+||grad c_1||_2^2)||d||_2^2.        (22b)
```

The coefficient is `L1` on finite intervals by the energy identity (9), so
Gronwall gives uniqueness. The same estimates justify the energy equalities
for the limit.

The system (6) is a finite family of semilinear parabolic equations on `T2`.
Starting from smooth data, standard differentiation and parabolic smoothing
propagate every Sobolev order on each finite interval once (22) is known.
The global `H1` bound (21) rules out the only continuation failure. This
constructs the unique global smooth solution and completes the theorem
without assuming an unprojected trajectory.

## 6. Exact full-equation defect and correction

Define the conventional unprojected-equation defect and its opposite source:

```text
r_K=c_t-Delta c-Q(c,c)=-(I-E_K)Q(c,c),
g_K=-r_K=(I-E_K)Q(c,c).                                  (23)
```

Since `c=E_Kc`, vertical convolution gives grades only in `[-2K,2K]`, and
Leray does not change grade. Therefore

```text
supp_3 g_K(t) subset {n in Z: K<|n|<=2K}.                 (24)
```

This is an enclosure; equality with every listed grade is not asserted. If a
full Navier--Stokes solution is written `u=c+w`, symmetry of `Q` gives the
exact correction equation

```text
w_t=Delta w+DN(c)w+g_K+Q(w,w),              w(0)=0.       (25)
```

The prescribed source has a plus sign in (25), because it is the negative of
the conventional defect. Conversely, any sufficiently regular solution of
(25) glues algebraically to a full solution. No such correction solution or
bound is claimed here.

## 7. Exact B56 and B122 launch relation

For B56, exact reconstruction gives

```text
|supp U0|=44,
supp_3 U0={-2,-1,0,1,2},

||U0||_2^2
 =967008584927576231996621488774239040472640130
  /1282667061888222790430743663641849,

||partial_3U0||_2^2=194/81,

||grad U0||_2^2
 =53266068880745966350723601293617198348030597755416226
  /1282667061888222790430743663641849.                    (26)
```

The field digest is
`090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4`.
The exact field `Q(U0,U0)` has 622 modes, grade counts

```text
(-2,40),(-1,40),(0,462),(1,40),(2,40),                   (27)
```

and digest
`3991691cd02f9234fd6488e94e2f4a80672e29b925032e2512185956f82a3c5d`.
Thus `E_2Q(U0,U0)=Q(U0,U0)` and

```text
g_K(0)=0                         for every K>=2.           (28)
```

Write `U0=P0+S0` as in B122. Since `Q(S0,S0)=0`, the B122 triangular center
`p+b` and the `K=2` projected center have the same value and first derivative:

```text
c_2(0)=P0+S0,
c_2'(0)=Delta U0+Q(U0,U0)=p_t(0)+b_t(0).                 (29)
```

If `g_K=(I-E_K)Q(c_K,c_K)`, then at launch

```text
g_2'(0)
 =(I-E_2)DN(U0)c_2'(0)
 =(I-E_2)DN(S0)b_t(0)
 =(I-E_2)[d/dt Q(b,b)]_(t=0).                            (30)
```

Only the last term can have grade exceeding two. The full B122 derivative
has 360 modes, exactly 40 in each grade from `-4` through `4`, field digest
`e6ece0845ad482790abf20775a0219a223bb907b7254db0d9ae765cc0ecf9f68`,
and squared-norm digest
`4bd6b5d9d8d326a7e3f7ec873b2aefdd6513cfda7f63603911b58105685be1c5`.

The projected source-derivative oracles are:

| `K` | retained exterior grades | modes | exact `||g_K'(0)||_2^2` | field digest | squared-norm digest |
| ---: | --- | ---: | --- | --- | --- |
| 2 | `-4,-3,3,4` | 160 | `10867382194997192326656822679416570585861247909165488730077721796505592830965195659032630261404402207302985363463948629008208272133593600 / 11194416259074220380739863495977020427605458049806911273368369561796593956327169045698844357284823728555990639` | `3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508` | `c10bfbf00149c3d00341d76fb77b81e9328e0cd2021b3aff46d0988f00361b38` |
| 3 | `-4,4` | 80 | `2804382509913727589597881797188037636662214539502303326825698555010977582795895984718684949622103929600 / 236879573884623939044942436940222675388530967666313573359056630132525052724003` | `7bbc84e990456f82d69551025a471fac930133f675b4958e3baeb84619d7392a` | `491d90a4e1c5f9403cb4814f3b34ef1aeb8da67c0df4a5c146d5d48e10e66c64` |
| 4 | empty | 0 | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9` |

These are exact launch Taylor facts, not later-time source bounds. Increasing
`K` delays this particular source jet but enlarges the coupled center.

## 8. Exact obstruction to a uniform positive-norm argument

Let

```text
D_K(z)=sum_(n=-K)^Kexp(inz),                    N=2K+1,
v(x_h)=(sin x_2,0,0),
F_K(x)=D_K(z)v(x_h).
```

This is real, mean zero, divergence free, and belongs to `range(E_K)`. Exact
counting of pairs with the same sum gives

```text
||D_K||_2^2=N,
||D_K||_4^4=(2N^3+N)/3,
||D_K||_4^4/||D_K||_2^4=(2N+1/N)/3.                      (31)
```

Thus any positive inequality of the form (15), even restricted to
divergence-free fields, needs a constant at least proportional to `N`. The
coefficient in the exponent of (21) therefore grows like `N^2` in this proof,
and the bound grows like `exp(CN^2)`.

This is an obstruction to this unsigned norm argument, not proof that the
particular solutions `c_K` grow with `K`. Energy (9) is uniform in `K`, but
it yields only weak compactness. No strong continuation bound uniform in `K`
is available here, so taking `K` to infinity in (21) is invalid.

## Computational implication

The smallest containing experiment solves `K=2` as five coupled vertical
grades of nonlinear two-dimensional fields. It has no center vertical tail,
but it remains infinite in horizontal Fourier support. A rigorous computation
must therefore validate a horizontal core and complete horizontal tail, then
bound the exterior source in grades `+-3,+-4`, the nonautonomous linearized
correction, and `Q(w,w)` in (25).

Relative to B122, the projected center absorbs the retained-grade part of
`Q(b,b)` into a globally smooth nonlinear center and prescribes only the
outer vertical portal. The cost is replacing a triangular 2D3C-plus-linear
center by a coupled nonlinear five-grade 2D solve. This packet does not decide
which validation is cheaper.

## Truth boundary

B125 proves global existence, uniqueness, and smoothness only for the
**output-projected periodic equation** (2), at each fixed integer `K>=0`, for
smooth divergence-free data already in `range(E_K)`. It proves the exact
projection algebra, energy identity, fixed-band `L4` and `H1` estimates,
noncircular Galerkin construction, residual/correction signs and support,
B56/B122 launch relation, `K=2,3,4` source-derivative oracles, and the
Dirichlet-kernel obstruction to a uniform unsigned estimate.

It does not validate a numerical trajectory, bound `g_K` after launch, close
the correction equation, give a strong estimate uniform in `K`, identify a
projected solution with an unprojected solution, prove global regularity for
the B56 full trajectory or arbitrary three-dimensional data, prove a
singularity or blowup, or solve the Clay Millennium problem.
