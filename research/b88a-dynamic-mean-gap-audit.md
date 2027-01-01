# B88A dynamic-horizontal-mean and gap audit

## Verdict

The horizontal average gives one genuinely useful exact inequality: as long as the dynamic mean
shear has bounded slope below twice the horizontal gap, the complete non-horizontal part decays in
`L2`, independently of its amplitude.  For the frozen B56 datum the initial slope is only
`2.50314...`, versus `2*2197=4394`.

That observation does **not** close a global theorem.  The horizontal gap controls horizontal
oscillation but gives no vertical regularity with which to control the Reynolds-stress forcing of
the mean slope.  Refining the launch as an exact 2D3C planar solution plus the heat shear isolates
the real obstruction: every standard off-planar energy estimate contains the planar strain and
passive-scalar couplings.  At launch their exact sizes exceed the available gap scales by factors
at least `2.9331476e6` and `85.5281`, respectively.  The periodic Chemin--Gallagher large-data
theorem uses exactly this 2D-plus-heat decomposition, but retains a non-explicit constant and an
exponential stability loss; it therefore does not certify this datum either.

The verdict is:

- **NO-GO** for a proof using only the dynamic horizontal mean, the scalar gap `2197`, and standard
  coupled energy/enstrophy estimates;
- **GO as a falsifiable next route**, not a theorem, for a validated interaction layer around the
  exact 2D3C planar solution, using mode-dependent damping rather than the abstract gap, followed
  by the already audited explicit terminal basin.

No statement below proves continuation, global regularity, singularity, or a Clay result.

## Frozen inputs and scratch provenance

Repository root:

```text
.
```

| artifact | SHA-256 |
| --- | --- |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `research/b87-duhamel-normalization-and-lattice-audit.md` | `a8a925758e61ca53fb23895d244a7d6b1919f58fbfba5df40e13fed03a42b439` |
| `research/b87-thin-domain-applicability-audit.md` | `b9f9a1f09c43b90f4ad94367aa3c044490e8af68e460f38803000c2195217562` |
| `/tmp/b88a_dynamic_mean_gap_scout.py` | `075c08e9dbf52739b3f5135fc06c89723f6dfbeb9688b47c4e0559a8116d2c7d` |
| `/tmp/b88_root_first_picard.py` | `012aedbcdf004b8cd2192f469dd134d3028803d723e5eb087df3fc3b5fd3a639` |
| `/tmp/b88_root_cross_picard.py` | `cd8fd9af8b2a2e998b0148a2e5e8d6acb607cac76bc27619b87aa911589077b0` |

The exact scout took `1.26 s` wall, `3.14 s` user, `0.05 s` system, `252%` CPU,
`90,632 KiB` maximum RSS, and zero swaps.  It reconstructs the exact launch, rejects modes outside
the declared split, and uses rational arithmetic for every ledger value.  The two Picard scripts
are floating diagnostics only; neither controls a nonlinear remainder.

The primary comparison source is J.-Y. Chemin and I. Gallagher, *On the global wellposedness of
the 3-D Navier--Stokes equations with large initial data*, Ann. Sci. ENS 39 (2006), 679--698,
available from
`https://www.numdam.org/article/ASENS_2006_4_39_4_679_0.pdf`.

| local source artifact | SHA-256 |
| --- | --- |
| `/tmp/chemin-gallagher-2006.pdf` | `2a6d5b40821f5e0e818a3dee70dd34159d068a34112f18cd6188238a2dcb23b4` |
| `/tmp/chemin-gallagher-2006.txt` | `4e38cafc1dac6279a063d3dc87d5bc6cd0b06ca16b185f5ccf37f31cff8dc2b1` |

These `/tmp` hashes are provenance, not repository-owned theorem executables.

## Geometry and normalization

Use normalized average measure on the exact quotient cell.  Then Parseval is the repository's
coefficient sum.  Multiplying every squared norm by the cell volume

```text
V_cell=(2*pi)^3/2197
```

recovers volume-integrated physical norms; it does not change any energy ratio below.

The invariant horizontal lattice is

```text
Lambda=B Z^2,
B=[[-46,9],[9,46]],
B^T B=2197 I.
```

Consequently every field with zero horizontal average satisfies the sharp Poincare inequality

```text
||grad v||_2^2 >= ||grad_h v||_2^2 >= lambda_h ||v||_2^2,
lambda_h=2197.                                                (1)
```

The abstract value `2197` is the invariant gap.  The launch happens to occupy only modes with
`|k_h|^2>=48,268,090`, but nonlinear convolution can generate lower members of `Lambda`; the
larger launch value cannot be used globally without an additional support certificate.

## Exact dynamic-horizontal-mean equations

Write the unit-viscosity equation in conventional form

```text
partial_t u-Delta u+B(u,u)=0,
B(a,b)=P[(a dot grad)b].
```

Let `M=M_xy` be horizontal averaging and set

```text
h=Mu,                 v=(I-M)u.
```

Since `div u=0` and the total spatial mean is zero, `partial_z h_3=0` and hence
`h=(h_1(z),h_2(z),0)`.  Therefore `B(h,h)=0`.  Horizontal Fourier support also gives

```text
M B(h,v)=M B(v,h)=0.
```

For the horizontal components, Leray projection at a mode `(0,0,n)` is the identity.  With

```text
F(z)=M(v_3 v_h),
```

the exact split is

```text
partial_t h-partial_z^2 h = -partial_z F,                    (2)

partial_t v-Delta v
 +(I-M)[B(h,v)+B(v,h)+B(v,v)]=0.                             (3)
```

Define

```text
H=||h||_2^2,       V=||v||_2^2,
D_h=||partial_z h||_2^2,   D_v=||grad v||_2^2,
T=<F,partial_z h>=<B(v,h),v>.
```

Skew symmetry gives the exact exchange ledger

```text
(1/2)H'+D_h= T,
(1/2)V'+D_v=-T,
(1/2)(H+V)'+D_h+D_v=0.                                     (4)
```

No estimate has yet been used.

## The useful conditional gap inequality

Put `a(t)=||partial_z h(t)||_infinity`.  Pointwise Cauchy gives

```text
|T| <= a ||v_3||_2 ||v_h||_2 <= (a/2)V.
```

Combining this with (1) and (4), every strong solution satisfies

```text
V'+2D_v <= aV,
V(t) <= V(0) exp[-2lambda_h t+integral_0^t a(s)ds].          (5)
```

In particular, if a bootstrap proves `a(t)<=a_*<2lambda_h`, then

```text
V(t)<=V(0)exp[-(2lambda_h-a_*)t].                            (6)
```

This is amplitude-independent and is the genuine gain from the horizontal lattice.

At launch,

```text
h_0(z)=[2cos z+(4/9)cos(2z)]e_1,
H(0)=170/81,
D_h(0)=194/81,
||partial_z^2h_0||_2^2=290/81.
```

The exact maximum of the launch slope is obtained at

```text
x_*=cos z=(sqrt(593)-9)/32,
a(0)=sqrt[(1-x_*^2)(2+(16/9)x_*)^2]
    =2.5031396320094257... <26/9 <<4394.                    (7)
```

If one could retain the launch value in (6), the abstract gap alone would reduce `V` from its
launch value to one in about `0.00623`.  That is conditional arithmetic, not a bootstrap.

The companion mean-energy estimate is only

```text
H(t)<=H(0)+a_* V(0)/(2lambda_h-a_*).                         (8)
```

Even with `a_*=3`, its right side is about `5.15e8`.  More importantly, an `L2` bound on `h`
does not bound its slope, so (8) cannot return the premise of (6).

### Why energy plus the horizontal gap cannot close the slope

Equation (2) requires one vertical derivative of `F`; the slope equation requires two.  There is
no estimate of `||partial_z^2F||` from `V` and `lambda_h V` alone.  This is a functional, not merely
numerical, obstruction.

For example, let `b=(-46,9)`, `e=(9,46)`,

```text
p_N=(b,N),       q_N=(-b,N),
A_N=(-b/2197,1/N),       C_N=(e/sqrt(2197),0),
```

and include the Hermitian reverse modes.  Both coefficients are divergence free and the `L2`
norms remain bounded.  The pair `p_N+q_N=(0,0,2N)` contributes a horizontal Reynolds stress of
size proportional to `1/N`.  Thus `partial_z F` remains order one while
`partial_z^2F`, which drives `partial_z h_t`, grows like `N`.  Every member retains the same
horizontal gap.  Vertical regularity is indispensable.

### Correlation-blind enstrophy closure also fails

Let `X_v=||grad v||_2^2` and `P_v=||Delta v||_2^2`.  The exact Fourier constant

```text
C_h^2=sum_(m in Z^2\{0}, n in Z)
       [2197|m|^2+n^2]^(-2)
```

gives, by coefficient Cauchy--Schwarz,

```text
||v||_infinity<=C_h||Delta v||_2,
|<B(v,v),Delta v>|<=C_h sqrt(X_v) P_v.                    (E1)
```

The four primitive horizontal modes with `n=0` already imply `C_h>=2/2197`.  Thus the standard
absorption hypothesis `C_h sqrt(X_v)<1` fails at launch by at least

```text
(2/2197)||grad v_0||_2=5.866354325991154e6.                (E2)
```

The actual launch stretching is exactly zero, so (E1) is not evidence of growth.  It proves a
more limited but important point: a correlation-blind enstrophy estimate discards over six orders
of magnitude of structure before the dynamic-mean terms are even estimated.

## Exact frozen-datum ledger

The exact B56 launch digest is

```text
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4.
```

It contains four horizontal-mean shear modes and forty `k_z=0` planar modes.  The complete
non-horizontal launch has

```text
V(0)
=967008584924884214706238798967162171055120200
 /1282667061888222790430743663641849
=7.539045...e11,

D_v(0)
=17755356293581988782550511501138591954102527355729200
 /427555687296074263476914554547283
=4.152758...e19.
```

Consequently

```text
||v_0||_2=868276.7932117603...,
||grad v_0||_2=6.444190227101282e9,

D_v(0)/V(0)
=266330344403729831738257672517078879311537910335938
 /4835042924624421073531193994835810855275601
=5.5083346426426604e7.                                     (9)
```

The last number is an effective launch shell, not an invariant future gap.

The component ledger of the planar 2D3C field is

| component | `L2` norm | `H1` seminorm |
| --- | ---: | ---: |
| `a_1` | `274572.83557797584` | `2.0378115996004567e9` |
| `a_2` | `823718.4068391379` | `6.113434057406976e9` |
| `a_3` | `1527.6868659819743` | `2.8906631384271894e7` |

The exact fractions for all six entries are serialized by the scout under
`planar_component_{l2,h1}_squared`; their joint exact-values digest is

```text
1afabb7c9eeb54153c921af84abc8e6ca0a43a3e76c47e862e9dc44a79bc38d5.
```

At launch:

- `M B(v_0,v_0)=0` and the energy exchange `T(0)=0` exactly;
- the first off-planar forcing has 160 signed modes and digest
  `7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2`;
- its coefficient `L2` and `H1` norms are `8.856690265310022e9` and
  `7.523555938530562e13`;
- the stationary linear proxy `(-Delta)^(-1)F_cross` has coefficient `L2` and `H1` norms
  `168.7051030559033` and `1.1933322416580974e6`, only `1.94299e-4` and `1.85180e-4`
  of the corresponding planar launch norms.

The small proxy ratios are diagnostics.  The cross forcing is time-dependent, the planar solution
is nonlinear, and no remainder is included.

Horizontal-mean drift begins at second time order, not first.  After subtracting the pure heat
second derivative, the exact leakage has four signed modes, digest

```text
212784424ba740601013aa0de6053fb8794d112eb3c7c66cabfa51492b5d2a22,
```

and coefficient norms

```text
L2 =3.364556277434733e6,
H1 =5.129307590826226e6.                                   (10)
```

Thus its formal quadratic contribution at `t=1e-6` is small, but (10) is only a Taylor
coefficient.  It supplies no bound on degrees three and above.

## Exact 2D3C-plus-shear refinement

Let `a(t,x_h)` be the unique global 2D3C solution launched from the forty planar modes and let

```text
S(t,z)=e^(t partial_z^2)h_0(z).
```

The horizontal part `a_h` solves 2D Navier--Stokes and `a_3` is a passive scalar transported by
`a_h`.  Both are global.  The sum `a+S` is not a solution: its residual is

```text
Q(a,S)=B(a,S)+B(S,a).                                      (11)
```

This is precisely the decomposition used by Chemin--Gallagher, with their projector `M` taken as
the vertical average.  For this datum their heat fluctuation is `u_F=S`, its self-interaction and
mean forcing vanish, and their `u_2D` is the unforced `a` above.  Their Theorem 1, source text
lines 125--166, requires

```text
B exp[C_0 A^2(1+A log(e+A))^2] <= C_0^(-1),                (12)
```

and Theorem 4, source text lines 565--580, gives the underlying residual gate

```text
||R_0||+||F|| <= C_0^(-1)
 exp[-C_0||u^(0)||_(L2_t L-infinity_x)^2].                 (13)
```

Here `C_0` is not explicit.  Moreover `(H1)` already forces

```text
A>=||a_0||_2=868276.7932117603... .                         (14)
```

The paper therefore cannot be instantiated as a certificate for the frozen datum.

### Why the gap does not remove the exponential loss in a standard energy proof

Suppose `w` is a horizontally non-mean off-planar perturbation.  On the normalized horizontal
cell, an explicit two-dimensional Ladyzhenskaya inequality has the scaled form

```text
||w(z)||_(L4_h)^2
 <=(C_L/sqrt(lambda_h))||w(z)||_(L2_h)||grad_h w(z)||_(L2_h),       (15)
```

where the optimal dimensionless constant satisfies `C_L>=1` by testing one Fourier mode.

The horizontal planar-strain term obeys

```text
|<w_h dot grad_h a_h,w_h>|
 <=(C_L/sqrt(lambda_h))||grad_h a_h||_2
    ||w||_2||grad_h w||_2.                                 (16)
```

Direct absorption through `||w||_2<=lambda_h^(-1/2)||grad_h w||_2` would require

```text
C_L||grad_h a_h||_2 < lambda_h.                            (17)
```

The exact launch value is

```text
||grad_h a_h(0)||_2=6.44412539370004e9,
||grad_h a_h(0)||_2/lambda_h=2.933147653026873e6.           (18)
```

Since `C_L>=1`, (17) fails by at least the displayed factor.  A Young/Gronwall treatment instead
pays a coefficient proportional to
`C_L^2 lambda_h^(-1)||grad_h a_h||_2^2`; dropping favorable damping and using the 2D energy
identity produces the unusable factor

```text
exp[C_L^2||a_h(0)||_2^2/(2lambda_h)],
||a_h(0)||_2^2/(2lambda_h) approximately 1.71574875e8.      (19)
```

The vertical passive-scalar term has an equally explicit obstruction.  Divergence freedom and
periodicity give

```text
<w_h dot grad_h a_3,w_3>
 =-<a_3 w_h,grad_h w_3>,
```

because the term containing `partial_z(w_3^2)` integrates to zero.  Hence gap absorption would
require

```text
||a_3||_infinity < sqrt(lambda_h).                          (20)
```

At the spatial origin the exact launch scalar is

```text
a_3(0,0)=36080/9,
(36080/9)/sqrt(2197)=85.5281328196849... .                  (21)
```

The exact component-box Wiener upper bound is `43120/9`.  Thus (20) fails even using the rigorous
pointwise lower bound in (21), not merely a loose upper estimate.

Equations (18) and (21) are the sharp obstruction found by this audit: the scalar horizontal gap
does not dominate the actual 2D3C coefficients in a correlation-blind energy norm.  A proof must
retain the time-dependent, mode-dependent structure of the 2D base or introduce a genuinely
anisotropic/correlation-preserving metric.

## Floating interaction-layer diagnostics

The first cross-Picard scout integrates only the exact ordered planar--shear and shear--planar
pairs under the heat semigroup.  In physical `H1` it reports

```text
peak cross response  6.244488832176e6 at t=3e-8,
cross response       1.366391823497e2 at t=3e-7,
cross response       9.652905522756e-13 at t=1e-6.
```

The planar--planar first Picard contribution peaks near `2.4e11` but remains inside the global
2D3C base class.  These values suggest a short interaction layer ending near `1e-6`; they do not
prove that the true residual follows the first Picard iterate, and they do not control mean drift,
tail creation, or roundoff.

## Smallest falsifiable next experiment

A sound B88B experiment should avoid a full three-dimensional sparse march at the outset:

1. Validate the exact 2D3C base `a(t)` on the quotient through `t=1e-6`.  Use a 2D Fourier
   Galerkin enclosure, the exact 2D horizontal-vorticity identity, the passive-scalar maximum
   principle, and an explicit omitted-tail bound.
2. Evolve an interval enclosure for the off-planar residual around `a(t)+S(t)` with the exact
   mode-dependent heat factors.  Charge (11), base/residual coupling, residual self-interaction,
   pruning, time discretization, and roundoff separately.
3. Split every residual row into its dynamic horizontal mean and nonmean pieces.  Use (5) only on
   the latter, and enclose the mean Reynolds stress from (2); never assume that the mean remains
   the original heat shear.
4. At `t=1e-6`, reconstruct the total horizontal mean and residual in coefficient `H1`, then test
   either the explicit recentered heat-shear basin from the B87 audit or the correctly normalized
   coefficient small-data gate.
5. Fail closed if the off-planar radius grows, the mean-slope enclosure reaches `2lambda_h`, the
   2D tail fails, or the terminal gate does not pass.

This experiment is falsifiable and exploits the real geometry.  Passing it would certify only the
declared interaction interval and terminal handoff for the one frozen datum.  Until every row and
the terminal theorem validate, the current route remains **NO-GO as a proof**.

## Exact nonclaims

- The conditional decay estimate (5) is not a closed mean-slope bootstrap.
- The launch shell `48,268,090` is not asserted to remain a spectral gap.
- The exact second derivative and both Picard scouts are diagnostics, not Taylor or Duhamel
  remainder bounds.
- The Chemin--Gallagher theorem is not claimed applicable with unknown constants.
- No finite computation is identified with an infinite-dimensional solution without an explicit
  tail and compactness argument.
- No arbitrary-data continuation, global Navier--Stokes regularity, blowup, singularity, or Clay
  Millennium result is claimed.
