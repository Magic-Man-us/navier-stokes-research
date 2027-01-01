# Joint-Gram parameter window for a genuinely three-dimensional fixed datum

## Exact result and boundary

Let `c_0` be the normalized 44-mode B56/B57 datum at common dilation `L_c=4394`, and
let `c_1` be its exact first normalized Navier--Stokes Taylor coefficient.  This packet keeps the
B73 first-exit argument and the formulas and constants for every degree-two, degree-three,
analytic-tail, flux, and generic transfer.  It changes the parameter and the estimate of the two
lowest stretching covectors, then rebuilds every radius-dependent value exactly: instead of
adding the two separate norm ceilings, it retains their exact signed adapted Gram matrix.

With

```text
beta=6093/20000,
lambda=10000/6093,
alpha=137,124,649/121,860,000,
```

the exact two-chart certificate extends the B73 common interval to

```text
1/500,000,000 <= s <= 12,280,647,058,036,572/10^21.     (1)
```

Both cutoff charts pass all eight required gates and all 32 B65 corner inequalities on each of
three gap-free rational slabs.  The next `10^-21` grid point fails the positive-dissipation radius
cap before any diagnostic enclosure is constructed.

This is a short-time, fixed-datum, fixed-parameter, rational-grid theorem.  It proves no crossing,
recurrence, open-ball, P1, arbitrary-data continuation, blowup exclusion, or continuum-optimal
endpoint.  In particular, it proves no global regularity theorem.  It proves no Clay Millennium problem solution.

## Exact datum and the invariant subclasses it excludes

The normalized initial field has 44 signed Fourier modes and digest

```text
2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608. (2)
```

It is mean-zero, Hermitian, and divergence-free by exact coefficient checks.  Its support contains

```text
p_-=(-6591,-2197,0),
p_+=(-6591, 2197,0),
k_3=(0,0,1),
det[p_-,p_+,k_3]=-28,960,854 != 0.                       (3)
```

Consequently the support has no common normal.  Complete enumeration of normals arising from
pairs of support modes gives the positive relative adapted squared distance
`dist_B(c_0, union)^2/||c_0||_B^2` from the union of planar Fourier-support spaces

```text
501750843173333297491928089608389569823358040081
/
3130530949102546519460145354933357500964402246318643552213281 > 0. (4)
```

Thus the datum is outside every rotated spatially 2D/2D3C Fourier-support subspace.

There is also an exact helicity obstruction.  At `k=(0,0,1)`,

```text
c_0(k)=(1/4394,0,0),
i k cross c_0(k)=(0,i/4394,0).                           (5)
```

These vectors are not collinear, so this coefficient is neither curl eigensign.  Hence the datum
is not Beltrami and is not modewise pure-helical.  Its six distinct Fourier shells give a separate
single-shell obstruction.

Finally, direct exact convolution gives 622 total nonlinear output modes, 614 of them outside the
44-mode launch support, so this is not zero-nonlinearity shear data.  More specifically, split
`c_0=u_low+u_high` into its two disjoint 22-mode scale packets.  The cross-scale field
`N(c_0)-N(u_low)-N(u_high)` has 358 nonzero modes and digest
`ce3b12c9871c32918473ed11d9ff3bf01f0f74f8e03497428883149de0448df6`.
Its coefficient at `(-42081,-4901,0)` is

```text
i(0,0,22208578908880000/11938113855715431) != 0.         (6)
```

The two scale packets are therefore dynamically coupled, not a sum of independently evolved
solutions or a zero-nonlinearity shear.

These are deliberately enumerated exclusions.  The result makes no classification against every perturbative or symmetry-based regularity class, and no claim that the datum lies outside every
known globally regular special class.

## Compatible adapted Riesz representers

On the real Hilbert space of mean-zero, Hermitian, divergence-free Fourier fields, set

```text
W=I+Lambda/L_c^2,
||e||_B=||We||_2.                                       (7)
```

The B60 functional is represented first in the enstrophy pairing.  If `grad_E S(c_0)` is that
gradient, then

```text
l_0(e)=DS(c_0)[e]
      =<Lambda grad_E S(c_0),e>_2
      =<u_0,We>_2,
u_0(k)=L_c^2 |k|^2/(L_c^2+|k|^2) grad_E S(c_0)(k).       (8)
```

The B63 six-placement construction already gives the direct L2 covector `g_1` for
`D^2S(c_0)[c_1,e]`.  Its compatible representer is therefore

```text
l_1(e)=D^2S(c_0)[c_1,e]=<u_1,We>_2,
u_1(k)=L_c^2/(L_c^2+|k|^2) g_1(k).                      (9)
```

The different multipliers in (8) and (9) are required by the different starting pairings.  The
executable proof reconstructs both multipliers from the unweighted covectors.  All inner products
sum the full signed Hermitian support, so there is no extra representative-mode factor of two or
one half.

For every perturbation with `||We||_2<=Y`, Cauchy--Schwarz now gives

```text
|l_0(e)+s l_1(e)| <= sqrt(q(s)) Y,
q(s)=n_0+2cs+n_1s^2,                                   (10)
n_0=||u_0||_2^2,
c=<u_0,u_1>_2,
n_1=||u_1||_2^2.
```

## Exact signed Gram matrix

The three rational entries have fingerprints

| entry | exact SHA-256 fingerprint |
| --- | --- |
| `n_0` | `80a9108b329453ce87c9c0b41397a2657031ab366ecaec5e2cb60227cdcacc76` |
| `c` | `0ec3cc03ef09bbf44b2f387930acb383fc3c3fb41a4d81f63b918ba181123fba` |
| `n_1` | `937b0ac0d1fc7d0a2098e4e1089e60a8bfa7706b4fa4da8ef4bd3dd8c7cb787c` |

Their ordered triple has digest
`12f7870fc7371a0e01461ded07ada4610e25abe61bbb6121f1a276500c86c09f`.
The cross term is strictly negative.  It is reconstructed in two ways:

1. build the complete 9,634-mode B63 covector, apply (9), and take its full exact L2 inner
   product with the 606-mode `u_0`;
2. apply the six-placement B63 Hessian action directly to `W^-1u_0`.

Both routes equal the frozen 596-digit-over-569-digit rational `c`.  The Gram determinant is
strictly positive and has digest
`d2e4eb6bddb642e9d3bc2b5ee032d171c2a3ef7a9187ebe9160dd5c4f8bf8bff`.
Thus (10) is a genuine positive-definite two-vector Gram identity, not cancellation from a
normalization error.

Since

```text
-c/n_1 = 3.8665949034333194...e-4,                      (11)
```

and every B74 endpoint is smaller than (11), `c+n_1s<0` throughout the extension.  More
generally, convexity gives

```text
sup_[a,b] q(s)=max(q(a),q(b)).                           (12)
```

The exact derivative check specializes (12) to `q(a)` on each B74 slab.  Strict rational square
brackets give the left-endpoint ceilings

```text
7096087710390,
7096087084441,
7096086959876.                                           (13)
```

Using the right endpoint in (13) would be unsound even though `q` is decreasing; the proof uses
the left endpoint and checks `(U-1)^2<q(a)<=U^2` exactly.

## Transfer accounting

Only the B73 triangle term `K_0+sK_1` is replaced.  On a slab `[a,b]`, the center-center-tail
stretching transfer is bounded by

```text
L_c^3 [ceil(sqrt(q(a)))+b^2 K_2+b^3 K_3] R(b).           (14)
```

The terms `b^2K_2` and `b^3K_3` are retained.  The analytic and multi-tail contribution remains

```text
L_c^6 [ (1/2)Q_>3(b)R(b)
       +(1/2)P(b)R(b)^2
       +C_lat R(b)^3 ].                                 (15)
```

There is no Taylor double counting: `u_0,u_1`, `K_2`, and `K_3` cover the one-tail center degrees
zero through three, while `Q_>3` contains only pairs whose total center degree is greater than
three.  The two-tail and three-tail terms in (15) remain disjoint from them.  The flux and the
first three generic primitive transfers are rebuilt at the new radius without changing their
previous formulas.

## Parameterized coercivity and compactness

The selected rational parameter obeys

```text
beta=1/(2lambda),
alpha=(lambda+lambda^-1)/2=beta+1/(4beta).               (16)
```

Coefficientwise expansion proves

```text
(alpha Y+beta Z^2/Y)^2-(Y^2+Z^2)
=beta^2 Y^2 (Z^2/Y^2-(lambda^2-1))^2 >=0.               (17)
```

Consequently B73's regularized first-exit argument applies with

```text
p_(H,beta)(R)
=F(H)-[1-I_mu(H)]R+C_N^* alpha H R^2,                   (18)
R < 1/(C_N^* beta).                                      (19)
```

The certificate brackets the low root of (18) by 256 exact bisections.  At (1), the upper
bracket satisfies (18) strictly, lies below (19), and retains the exact positive dissipation

```text
1-C_N^* beta R >0,                                       (20)
```

whose fraction digest is
`60391d02415afb249b846d335bc9229af7285a76ced61d12cb8bafb88dc5aac0`.
Although the margin is approximately `2.97476e-17`, positivity is decided by the exact fraction.
It is independent of Galerkin dimension.  Therefore the existing regularized uniform bound, weak
compactness, lower semicontinuity, and finite-mode strong-convergence passage remain applicable.

## Three-slab schedule and adjacent boundary

The gap-free extension slabs, in units of `10^-21`, are

```text
[12278119742045931,12280180000000000],
[12280180000000000,12280590000000000],
[12280590000000000,12280647058036572].                  (21)
```

On both high and low cutoff charts, exact interval arithmetic proves positivity of
`X,P,T,G,H_gamma,P2,D,-F` and all 32 vertex values on every slab.  The ordered margin and corner
digests are

```text
45be5a92c97c9fa9f392314f0b644899ae3131780545cca60b7f9c6fc0b926df,
f82e6f1b02063fa3a77ffa5923de4b4f9b1d01f38d47de5019a20228e5778824. (22)
```

At the adjacent grid point `12,280,647,058,036,573/10^21`, exact evaluation gives

```text
I_mu<1,
R_cap<R_vertex,
p_(H,beta)(R_vertex)<0<p_(H,beta)(R_cap).                (23)
```

The positive cap value has digest
`900bb75e7e3c85c216be1d58825925066a86e7548b4585eaccc8b3288e76ec9d`.
Thus no negative-polynomial radius lies below the positive-dissipation cap at that fixed beta.
This is only an adjacent rational-grid scalar boundary.  Diagnostics are not evaluated there, so
(23) is not an opposite-sign theorem, a continuum maximum, or a parameter optimum.

## Executable evidence and fail-closed boundary

The executable certificate is
[test_b74_joint_gram_parameter_window.py](../tests/test_b74_joint_gram_parameter_window.py).
It source-locks the B55, B56, B60, B63, and B73 proof/test bytes; reconstructs the exact datum geometry,
both Gram routes, parameter identity, low-root radius, three-slab schedule, endpoint, and adjacent
failure; and rejects coordinated geometry, Gram, parameter, schedule, boundary, and scope
forgeries through frozen Pydantic models.  The final deferred test replays the complete B73
transitive source certificate.
