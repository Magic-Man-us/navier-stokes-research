# B122: exact 2D3C-linearized shear recenter route

Date: 2026-08-29

## Verdict

The strongest center found after B120 is not the heat center `H+D1` and not
the simpler sum of the exact planar solution and the heat shear.  It is the
triangular center

```text
c=p+b,
p_t=Delta p+Q(p,p),              p(0)=P0,
b_t=Delta b+DN(p)b,              b(0)=S0.                 (1)
```

Here `U0=P0+S0` is the exact B56 split, `p` is the global 2D3C solution, and
`b` is the exact linear response of the four shear grades about `p`.  This is
an exact infinite-dimensional definition, not a Galerkin approximation.

The vertical grades of `b` remain in `{-2,-1,1,2}` for all time.  Therefore
the conventional residual of `c` is exactly `-Q(b,b)`, and the correction
`w=u-c` has zero initial data and solves

```text
w_t=Delta w+DN(c)w+Q(b,b)+Q(w,w),        w(0)=0,          (2)
supp_3 Q(b,b) subset {-4,-3,...,3,4}.                    (3)
```

Thus the prescribed source vanishes above vertical grade four without using
a first-Picard approximation.  The center itself requires only one global
2D3C solve and two independent complex two-dimensional linear solves, for
positive grades one and two; reality supplies the negative grades.  This
counts three spatially two-dimensional evolution blocks for the triangular
center only; it does not count the source convolutions or the all-grade
correction and gain problem.

Equations (1)--(3) are the new structural reduction.  They do not bound the
nonautonomous propagator, validate `p` or `b` numerically, control the low-grade
correction, prove a graph radius, enter B106 or B95, construct a trajectory,
or imply arbitrary-data regularity or a Clay result.

## Frozen inputs

```text
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
  tests/test_b56_attenuated_two_scale_launch.py
1c8376a9b1d87905897fe755a074c451166cb4adfd1e0f497106a452680a2002
  research/b88a-dynamic-mean-gap-audit.md
29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e
  proofs/b95-lattice-shear-wiener-basin.md
c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4
  proofs/b96-first-picard-entry-frontier.md
dbf03b75ebc6f1c11b46fd68419421c68002ed3224ced536840f1ce156d03e4f
  proofs/b107-forced-critical-reachability.md
41ffe533d3ea261796962f23989725f024366e72f441c20fcc5b4dfd56e8024a
  research/b109-reachable-memory-kernel-route.md
5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81
  proofs/b119-nonlinear-projection-graph.md
```

The current B120 and B121 packets are intentionally not frozen here until
their permanent proof, test, and review bytes are sealed.

## 1. Exact B56 split

Let `E_n` be the physical Fourier projection onto vertical grade `k_3=n`.
The exact B56 datum has the disjoint decomposition

```text
U0=P0+S0,
P0=E_0 U0,                      |supp P0|=40,
S0=sum_(n in {+-1,+-2}) E_nU0,  |supp S0|=4.             (4)
```

The four nonzero coefficients are

```text
S0_(0,0,+-1)=(1,0,0),
S0_(0,0,+-2)=(2/9,0,0).                                  (5)
```

Consequently

```text
A(S0)=22/9,       D(S0)=26/9,       ||S0||_coeff,L2^2=170/81,
Q(S0,S0)=0.                                                (6)
```

For the last identity, the convective term `(S0 dot grad)S0` vanishes
pointwise.  Equivalently, the generally nonzero raw rotational vector
`S0 cross curl(S0)` is a pure gradient, so Leray removes it and the projected
repository nonlinearity satisfies `Q(S0,S0)=0`.  No smallness inference is
made from (6).

The grade-zero subspace is invariant under the Leray projector, Laplacian, and
quadratic convolution.  Hence `P0` launches the unique global 2D3C solution
`p`.  Its horizontal part solves two-dimensional Navier--Stokes, while its
third component is a passively advected diffusive scalar.

## 2. Vertical-grade invariance of the linearized shear

For every grade-zero field `p`, Fourier convolution and the diagonal Leray
projector give

```text
E_n DN(p)E_m=0                 whenever n!=m.              (7)
```

The Laplacian also preserves each `E_n`.  Therefore the four initial shear
grades in (5) evolve independently under (1), and

```text
b=sum_(n in {+-1,+-2}) b_n,    b_n=E_n b.                 (8)
```

Reality gives `b_(-n)(-k_h)=conj b_n(k_h)`, so only `n=1,2` need be stored.
Writing `p=(v,theta)` with `v=v(t,x_h)` divergence-free, the positive-grade
systems are the two-dimensional nonautonomous equations

```text
partial_t b_n
 =Delta_h b_n-n^2 b_n
  -P_n[(v dot grad_h+i n theta)b_n+(b_(n,h) dot grad_h)p],
div_h b_(n,h)+i n b_(n,3)=0,          n=1,2,              (9)
```

Equation (9) is exactly equivalent to the repository rotational formula
`DN(p)b=P_L[p cross curl(b)+b cross curl(p)]`, because Leray removes the
gradient in the paired vector identity.  A permanent executable must compare
both forms mode by mode as a mutation gate.

This reduction eliminates a three-dimensional grid from the center problem.
It does not make the two-dimensional nonautonomous gain small.

## 3. Exact residual identity

By (1), symmetry of `Q`, and `DN(p)b=2Q(p,b)`,

```text
c_t-Delta c-Q(c,c)
 =[Q(p,p)+2Q(p,b)]
  -[Q(p,p)+2Q(p,b)+Q(b,b)]
 =-Q(b,b).                                                (10)
```

Since `c(0)=P0+S0=U0`, substitution `u=c+w` gives (2).  From (8), every
vertical grade in the source is a sum of two elements of
`{-2,-1,1,2}`, proving (3).  Equation (6) also gives

```text
Q(b(0),b(0))=0.                                           (11)
```

This improves the old-center source architecture in two ways:

1. every planar nonlinear interaction and every planar--shear linear
   interaction belongs to the center, not to its defect; and
2. the remaining prescribed source has exact low vertical support for all
   time, rather than only because a finite Picard center has bandwidth two.

It does not prove that `Q(b,b)` is small.  That size and the signed response to
it must be certified.

## 4. Why the preceding positive majorants are ineligible

The B120-W heat-smoothed Wiener calculation and the independent B120-P
primitive-tree calculation reject ordinary absolute-value closure around
`H+D1`.  Their failures do not transfer into a lower bound for the new signed
center, but they impose two design rules:

1. do not replace the actual `p(t)` propagator by a scalar exponential of a
   launch norm; and
2. aggregate signed, mode-resolved transfers before taking norms.

B107 also proves that the full old-center Krylov chain reaches the selected
B85 critical coordinates at depth three.  The new center may not simply
delete the analogous return sector.  A signed finite core must include its
outgoing leakage and causal return, or prove an outward transfer bound.

## 5. Bounded candidate experiment design sketch

Before any theorem-bearing interval calculation, freeze and run one bounded
numerical preflight of the triangular system (1).  The structural fields below
form a design sketch, not yet an immutable run definition: the error
tolerances, complete rational checkpoint list, norm normalizations, resource
caps, deterministic output digest, and the `SignedCoreGainTooLarge` threshold
remain to be declared before execution.  Its purpose is to choose or reject a
signed storage architecture; a pass would not be a PDE certificate.

### State representation

Use the exact horizontal lattice

```text
k_h=a(-46,9)+b(9,46),       |k_h|^2=2197(a^2+b^2).        (12)
```

Evolve `p` in two-dimensional horizontal-vorticity/passive-scalar variables,
and evolve the two complex grade systems `b_1,b_2` with the physical
grade-dependent Leray projector.  Use strict componentwise dealiasing
`|a|,|b|<N/3` on predeclared grids `N=3200` and `N=4096`.

### Time and refinement contract

Use a cancellation-safe exponential integrator with embedded step doubling.
Every accepted common checkpoint must be produced from the same incoming
state by one step and two half steps.  No step may grow after a failure.  The
preflight terminates at

```text
T35=3.5e-7,       T4=4e-7.                               (13)
```

It must compare the two grids on a fixed common Fourier region and report the
outer retained annulus separately.  A relative coefficient threshold is not
an omitted-tail bound.

### Mandatory outputs

At fixed rational checkpoints record:

```text
||p||_(L2,H1,A1),
||b_n||_(L2,H1,A1),                       n=1,2,
||Q(b,b)||_(L2,H^-1,Y_s),
integral positive_strain(c),
grade-resolved forward/core/return transfers,
common-mode timestep and grid differences,
outer-annulus mass, Hermitian error, divergence error,
wall time, process-tree RSS/PSS, and swap.                 (14)
```

Initial kernels must be compared against exact Gaussian-rational convolution:
`Q(P0,P0)`, `DN(P0)E_nS0`, and `Q(S0,S0)=0`.  The full source must be checked
to occupy only grades `-4,...,4`.

### Candidate outcome vocabulary

After the missing gates above are frozen, the run should return exactly one of
the following fail-closed outcomes:

```text
KernelMismatch
EmbeddedStepFailure
SpatialRefinementFailure
OuterAnnulusFailure
SignedCoreGainTooLarge
CandidateLedgerComplete.                                  (15)
```

`CandidateLedgerComplete` means only that the bounded floating preflight
finished.  It cannot be renamed `TrajectoryCertified`.

## 6. The theorem-bearing successor if the preflight survives

A proof needs a coupled a posteriori enclosure, not independent error bars:

1. validate the global 2D3C center `p` on the finite interval using its exact
   2D energy/enstrophy and passive-scalar structure plus an explicit Fourier
   tail;
2. validate the two grade-preserving nonautonomous systems for `b_1,b_2` with
   a signed finite-core propagator and complete core/complement return;
3. bound `Q(b,b)` in the B119 `Y_s` source space;
4. rebuild the B117--B120 vertical ladder for the actual center `c=p+b`;
5. prove the complete linear `Y_s -> X_s` gain, including low grades and
   endpoint trace; and
6. close the B119 radii polynomial for `Q(w,w)` and then verify a B106 endpoint
   box and B95 handoff.

The exact triangular reduction removes an avoidable center defect and a full
three-dimensional center grid.  The remaining hard object is now sharply
identified: the signed nonautonomous gain around the actual 2D3C trajectory,
including low-grade storage and causal return.

## Truth boundary

B122 records exact algebraic identities and a successor design sketch.
It is not yet a permanent theorem packet with an executable certificate.  It
does not validate a numerical center, estimate `Q(b,b)`, prove a global graph
radius, establish a B106 or B95 antecedent, identify any finite computation
with the PDE solution, extend one datum to arbitrary data, prove global
regularity or blowup, or solve the Clay Millennium problem.
