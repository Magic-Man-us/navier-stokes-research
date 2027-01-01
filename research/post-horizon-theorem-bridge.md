# Post-horizon theorem bridge working record

Status: audited working record. The endpoint implications and kinematic
identities below are theorem-level conditional statements; the required
all-stage recurrence on one exact solution is unproved. This is not a Door-D
proof artifact.

Production source boundary:

- worktree: `/tmp/ns-g2-gate8a-impl`
- authorized commit: `ff2102cc8b6a2ff260d9fcc5db7d139e73336b7d`
- the original and exact public replay are complete;
- the scientific-negative checkpoint is ineligible for the pass-only E2 seal;
- the independent verifier also did not publish a successful artifact, which
  is retained as a separate limitation rather than the cause of that ceiling.

## 1. Correct current theorem boundary

The extension outside 2D3C is already proved locally. The explicit connected
rank-three datum in `proofs/certified-genuinely-3d-persistence.md` has no common
Fourier-support normal and has a unique continuum Navier--Stokes solution on
`0 <= t <= 1e-6` with

```text
E > 0,  Q = E E'' - 2(E')^2 > 10,  A > 0,  A_dot > 0.
```

`proofs/open-rank-three-neighborhood.md` extends this to an explicit closed
`H5` ball separated from every rotated planar/2D3C Fourier-support subspace.
This proves that the short-time critical-efficiency mechanism is genuinely 3D.
It proves neither blowup nor global regularity and applies to no Clay case.

## 2. Conditional one-trajectory cascade lemma

Work on the periodic cube of side length `L` with unnormalized Lebesgue measure
and viscosity `nu > 0`. For a
maximal smooth unforced solution `u`, fix `kappa_0 > 0`, set

```text
kappa_j = 2^j kappa_0,
B_j = {k : 2^(-1/2) kappa_j <= |(2pi/L)k| < 2^(1/2) kappa_j},
K_j(t) = (L^3/2) sum_(k in B_j) |u_hat_k(t)|^2.
```

Write the total enstrophy in this section as

```text
E_omega(t)
 = (L^3/2) sum_k |(2pi/L)k|^2 |u_hat_k(t)|^2.
```

General candidate conditional theorem. Suppose there are `K_* > 0`, positive
stage efficiencies `eta_j`, positive normalized durations `tau_j`, and
strictly increasing times `t_j` on this one trajectory such that

```text
K_0(t_0) >= K_*,
K_(j+1)(t_(j+1)) >= eta_j K_j(t_j),
t_(j+1) - t_j <= tau_j (2pi/kappa_j)^2 / nu,
limsup_(j->infinity)
  [kappa_j^2 product_(i=0)^(j-1) eta_i] = infinity,
sum_j tau_j 4^(-j) < infinity
```

for every `j >= 0`. Then the maximal smooth solution has finite lifespan.

Proof skeleton. Iteration gives

```text
K_j(t_j) >= K_* product_(i=0)^(j-1) eta_i.
```

The lower edge of `B_j` yields

```text
E_omega(t_j) >= (kappa_j^2/2) K_j(t_j)
              >= (K_*/2) kappa_j^2 product_(i=0)^(j-1) eta_i
```

The last quantity is unbounded along a subsequence by hypothesis.

Also

```text
sum_j (t_(j+1)-t_j)
 <= (2pi/kappa_0)^2 nu^(-1) sum_j tau_j 4^(-j) < infinity.
```

Thus `t_j` converges to a finite time `T_*`. A smooth continuation through
`T_*` would keep `E_omega` finite in a neighborhood of `T_*`, contradicting the
displayed divergence. With one admissible smooth periodic datum and all
hypotheses proved, this would imply Clay door D.

The theorem is conditional because the infinite family of stage inequalities
is the hard missing statement. A finite DNS prefix cannot establish it.

Uniform corollary. The product and time hypotheses follow if there are
constants `eta_* > 1/4` and `tau_* < infinity` with

```text
eta_j >= eta_* and tau_j <= tau_* for every j.
```

More generally, the enstrophy condition holds whenever the asymptotic geometric
mean of the efficiencies is strictly greater than `1/4`; isolated inefficient
stages are allowed. This is why the generation-by-generation trend matters
more than one favorable stage.

Scale-ratio generalization. Doubling is a protocol choice, not a mathematical
necessity. For any fixed `lambda > 1`, set

```text
kappa_j = lambda^j kappa_0,
B_j(lambda) = {k : lambda^(-1/2) kappa_j
                    <= |(2pi/L)k|
                    < lambda^(1/2) kappa_j}.
```

The identical proof replaces `4^j` by `lambda^(2j)`. A uniform cascade is
sufficient when

```text
eta_j >= eta_* > lambda^(-2),
tau_j <= tau_* < infinity.
```

The general duration condition becomes
`sum_j tau_j lambda^(-2j) < infinity`. Searching over `lambda` may reveal a
smaller scale jump with higher transfer efficiency. Any such search performed
after seeing the dyadic result is exploratory and must be labeled E1 until a
new scale ratio and all band boundaries are preregistered and independently
replayed.

Periodic-lattice boundary. The conditional band theorem is valid for arbitrary
real `lambda > 1`, but an exact isotropic self-return on the fixed torus is much
more rigid. If an integer Fourier-lattice map `M` implements an isotropic
rescaling, then

```text
M in Mat_(3x3)(Z),
M^T M = lambda^2 I.
```

Put `m=lambda^2`. A diagonal entry of `M^T M` shows `m` is an integer, while

```text
det(M)^2 = det(M^T M) = m^3.
```

Since `det(M)` is an integer, every prime exponent in `m` is even; hence `m`
is a perfect square and `lambda` is an integer. Therefore the smallest exact
expanding isotropic torus endomorphism has `lambda=2`. A smaller real scale
ratio can still describe migration between spectral bands, but it cannot be
used as the exact same-profile map `u(x) -> lambda u(lambda x)` on `T3`.
Turning such a ratio into a recurrence theorem requires either an anisotropic
integer lattice map or a localized approximate dilation with its seam and tail
errors included in the return tube. An anisotropic lattice map is not an exact
symmetry of the isotropic Navier--Stokes equation: under pullback, the scalar
Laplacian becomes a constant-coefficient elliptic operator with a non-scalar
metric unless `M^T M` is proportional to `I`. It therefore needs an operator
cocycle, not merely a profile-return estimate. Accordingly, dyadic scaling
remains the cleanest exact-isotropic CAP target even if exploratory band
diagnostics favor a smaller ratio.

### Existing global periodic scale-return no-go

The following obstruction is already proved in
`proofs/b55-periodic-dilation-recurrence-obstruction.md`; it is restated here
because it fixes the allowable return-map geometry. For an integer `m>1`,
translation `x_0`, and a torus field `v`, write

```text
(D_(g,m,x_0) v)(x) = g v(m(x-x_0)).
```

The covering map `x -> mx` preserves normalized torus averages, so

```text
||D_(g,m,x_0) v||_L2^2 = g^2 ||v||_L2^2.
```

If `v` solves Navier--Stokes with viscosity `nu`, the rescaled spacetime field

```text
w(x,t) = g v(mx, g m t)
```

solves with viscosity `nu_new=g nu/m`. Thus this dilation defines an exact
same-viscosity spacetime covariance only when `g=m`. An exact nonzero
recurrence generated by that covariance,

```text
u(t_(j+1)) = D_(m,m,x_j) u(t_j)
```

would therefore give

```text
||u(t_(j+1))||_L2^2 = m^2 ||u(t_j)||_L2^2,
```

contradicting the unforced energy inequality. Hence no nonzero smooth periodic
trajectory has this exact global fixed-viscosity expanding scale return. More
directly, the energy inequality forbids even an accidental endpoint identity
`u(t_1)=D_(g,m,x_0)u(t_0)` whenever `g>1`; it does not exclude every possible
identity with `0<g<=1`. The obstruction is the `m^3`-fold torus tiling: unlike
one localized child, the global map fills the box with all copies. A CAP based
on the localized geometric-copy strategy must therefore certify a localized
child plus controlled exterior/background and seam errors; it cannot close by
an exact global torus self-similarity ansatz.

## 2a. Exact child-count and Reynolds scaling for an idealized localized copy

The enstrophy threshold `eta > m^(-2)` is not by itself the
viscosity-beating threshold. This distinction can be made exact for an
idealized collection of disjoint geometrically similar children.

Let one parent profile have velocity scale `U` and length scale `ell`. Suppose
the next stage consists of `b` disjoint equal copies, each with length
`ell/m` and velocity amplitude `g U`. Let `eta` be their combined kinetic
energy divided by the parent's kinetic energy. Three-dimensional volume
scaling gives

```text
eta = b g^2 / m^3.
```

The combined child enstrophy ratio and each child's Reynolds-number ratio are

```text
E_children/E_parent = b g^2/m = eta m^2,
Re_child/Re_parent = (g U)(ell/m)/(U ell) = g/m,
(Re_child/Re_parent)^2 = eta m/b.
```

This ratio also follows directly from the rescaled PDE. Write one child
locally as

```text
u(t,x) = g v(s,y),  y=m(x-x_0),  s=gm(t-t_0).
```

After division by the common nonlinear factor `g^2 m`, the equation for `v`
has effective viscosity

```text
nu_eff = nu m/g.
```

Thus `eta=b/m` keeps relative viscous strength unchanged, `eta>b/m`
decreases it, and `eta<b/m` makes viscosity progressively stronger.

Consequently:

- combined enstrophy grows exactly when `eta > m^(-2)`;
- each equal child's Reynolds number grows, equivalently its rescaled
  viscosity decreases, exactly when `eta > b/m`;
- the critical case `eta=b/m` keeps a finite rescaled viscosity unchanged and
  is not excluded by coefficient scaling alone;
- if the parent packet is the entire kinetic-energy budget, or if the children
  receive no net energy from a background, kinetic-energy monotonicity gives
  `eta <= 1`, and then a viscosity-beating equal-child replicator requires
  `b < m`.

More generally, if the parent packet contains a fraction `theta` of the total
kinetic energy at the parent time, global energy monotonicity gives only

```text
eta <= 1/theta,
```

so strict improvement requires `b < m/theta`. For a packet-dominated state
(`theta=1`) and dyadic scaling (`m=2`), positive viscous dissipation rules out
the energy-equality case needed by two critical equal children. Thus only one
non-degrading dominant child can persist in the closed budget. It must receive
at least one half of the parent's kinetic energy to keep rescaled viscosity
from increasing, and more than one half to decrease it. A full torus tiling
has `b=m^3`; in the closed packet budget its rescaled viscosity necessarily
grows, so it cannot be a fixed-viscosity return object even though its total
enstrophy may temporarily grow.

This is an exact kinematic scaling lemma for the disjoint-copy ansatz, not a
proof that true Navier--Stokes cannot exploit unequal children, background
strain or energy donation, nonlocal pressure, or a non-copying cascade. For
unequal children, any single geometrically similar lineage intended to avoid
increasing its rescaled viscosity must itself receive at least `1/m` of its
parent packet's kinetic energy at each idealized stage; strict improvement
requires more than `1/m`. Thus the CAP target must track the parent's share of
total energy, background-to-child transfer, and the energy of one coherent
dominant lineage, not only total energy arriving anywhere in the next Fourier
band.

### Critical `L3` filter

Disjoint support also makes the critical norm scale exactly. The combined
children satisfy

```text
||u_children||_L3^3 / ||u_parent||_L3^3
  = b g^3/m^3
  = eta^(3/2) m^(3/2) b^(-1/2),

||u_children||_L3 / ||u_parent||_L3
  = sqrt(eta m) b^(-1/6).
```

For one child this ratio is `sqrt(eta m)`. Thus the critical case
`eta=1/m` preserves `L3`, while `eta>1/m` grows it. The endpoint regularity
theorem of Escauriaza--Seregin--Sverak says that bounded
`L_infinity(time;L3(space))` prevents a three-dimensional Navier--Stokes
singularity. Therefore a single-child fixed or compact normalized-profile tube
at exactly `eta=1/m` cannot be the terminal blowup mechanism if it also keeps
the full solution's `L3` norm bounded. It is kinematically scale-invariant but
analytically regular.

For the dyadic single-child program this restores the strict target
`eta>1/2`, now for a theorem-level reason rather than only a turnover-time
heuristic. A candidate can evade this filter only by producing strict
cumulative `L3` growth, by allowing normalized profile deformation whose `L3`
norm escapes every compact bound, or by proving that other children/background
components make the full `L3` norm grow. A merely periodic fixed profile in
renormalized time also encounters published nonexistence results for locally
asymptotically discretely self-similar blowup under `L3` profile hypotheses
(Chae 2013, arXiv:1306.0305). The return object cannot be an unexamined exact
fixed profile. Nor is an arbitrary trapping set enough: as recorded below, a
self-cover that forces a Chae-eligible periodic endpoint is also impossible.

Writing the child velocity gain as `g=m^alpha` makes the boundary transparent.
For one child,

```text
eta = m^(2 alpha-3).
```

The strict critical-norm requirement `eta>1/m` is exactly `alpha>1`, whereas
the closed kinetic-energy budget `eta<=1` gives `alpha<=3/2`. Thus the viable
idealized one-child window is

```text
1 < alpha <= 3/2.
```

The endpoint `alpha=1` is the parabolic Type-I velocity scaling; `alpha>1` is
Type-II amplification in this discrete-copy model. For `b` equal children the
energy ceiling becomes

```text
alpha <= (3-log_m(b))/2,
```

so a nonempty strict Type-II window again requires `b<m` in a closed packet
budget.

For variable gains there need not be one similarity exponent. Define

```text
alpha_j = log_m(g_j),
alpha_bar_n = (1/n) sum_(j=0)^(n-1) alpha_j
            = log(U_n/U_0)/log(ell_0/ell_n).
```

Only when `alpha_bar_n` converges does its limit play the role of the
Seregin/Chae power exponent. The exact cumulative relations are

```text
epsilon_n = epsilon_0 m^n/product_(j<n) g_j,
U_n ell_n = U_0 ell_0 product_(j<n)(g_j/m).
```

Thus cumulative divergence of `product(g_j/m)`, rather than the pointwise
condition `g_j>m`, is the general critical-growth/viscosity-decay condition.
A uniform `g_->m` is only a clean sufficient CAP margin. With a positive
normalized core-energy floor, the energy inequality yields the cumulative
ceiling `limsup alpha_bar_n<=3/2`; it does not bound every individual
`alpha_j`.

Current Type-II literature gate. Seregin,
[*On potential Type II blowups for the Navier--Stokes equations*](https://arxiv.org/abs/2606.29468)
(2026), uses the Euler zoom

```text
v^lambda(y,tau) = lambda f(lambda) v(x,t),
x=lambda y,
t=lambda^2 f(lambda) tau.
```

For the family `f(lambda)=lambda^(alpha-1)/log^gamma(e/lambda)` with
`1<alpha<2`, the normalization has

```text
U(lambda) approximately lambda^(-alpha) log^gamma(e/lambda),
epsilon(lambda) approximately nu f(lambda).
```

Thus `alpha` is the same asymptotic power exponent as `alpha_bar_n`. The
corresponding discrete gains approach `m^alpha`; exactly constant
`g=m^alpha` is the `gamma=0` power case and is not literally the paper's
displayed `gamma!=0` example. Seregin's auxiliary function also named `g(r)`
is unrelated to the velocity gain used here.

Under the paper's suitable-weak-solution assumption, all-scale weighted
kinetic/dissipation/pressure bound (1.7), mixed-norm nontriviality condition
(3.1), the inherited monotonicity, vanishing, and regular-variation conditions
on `f` including `F(a)>0`, the stated restrictions on `s,l,eta`, and
compatibility limit (3.3), Theorem 3.1 and equations (3.9)--(3.11) exclude that particular nontrivial Euler-limit scenario
when `2alpha-3>0`. Equality is not excluded. This conditional analysis again
leaves `alpha<=3/2`, matching the kinetic-energy ceiling above, but the current
CAP gates do not yet imply Seregin's hypotheses. It neither proves recurrence
nor excludes the strict window `1<alpha<3/2`.

Chae endpoint gate. Chae,
[*Remarks on the asymptotically discretely self-similar solutions of the
Navier--Stokes and the Euler equations*](https://arxiv.org/abs/1306.0305)
(2013), Theorems 1.3--1.4, rules out a time-periodic Euler similarity
profile in several localization classes. In particular, the conclusion is
zero vorticity when a `C_y^2 C_s^1` periodic profile has vorticity in

```text
union_(r>0) intersection_(0<q<r) L^q(R3 x [0,S_0]),
```

or when `grad V` vanishes uniformly at infinity and
`Omega in L^q` for `0<q<3/(1+alpha)`, with a further weighted extension in
Theorem 1.4. Smooth compactly supported or Schwartz vorticity satisfies the
first low-`q` localization gate, so no nontrivial vortical periodic endpoint
in that class exists throughout `1<alpha<=3/2`. With velocity decay at
infinity, zero vorticity also forces the velocity to vanish. Chae's
Navier--Stokes discrete-similarity theorem is
parabolic (`alpha=1`) and does not directly exclude this Type-II endpoint.

Accordingly, replacing a fixed profile with an arbitrary self-cover is not by
itself an escape. At `(r,epsilon)=(0,0)`, a compact convex strict self-map can
force a fixed point, and a closed h-set covering chain can force a periodic
point. For a fixed point or repeating finite cycle, the accumulated lattice
rotation is a fixed element of the finite group `O(3,Z)` and becomes the
identity after a finite iterate. If the resulting periodic Euler profile satisfies Chae's
localization hypotheses, the proposed certificate is contradictory. The
endpoint architecture must instead certify one of:

```text
a genuinely aperiodic orbit with no forced periodic point,
a proof that every forced periodic point fails Chae's far-field hypotheses,
or a profile-tree boundary with no single periodic similarity profile.
```

Fourier analyticity on each finite torus does not imply the required low-`q`
spatial integrability in the expanding-domain limit; that boundary property
must be proved or refuted explicitly.

For varying one-child efficiencies, the normalized child `L3` factor at stage
`j` is `sqrt(m eta_j)`. A compact normalized-profile return can make the
selected event-time profiles witness a singularity only if

```text
limsup_(j->infinity) product_(i=0)^(j-1) (m eta_i) = infinity
```

along a subsequence. If the product remains bounded, only the selected
event-time profiles are controlled. A negative conclusion additionally needs
a uniform whole-torus `L3` enclosure throughout every inter-event interval;
without it, the norm may spike between `t_j` and `t_(j+1)`. The uniform
sufficient positive version is `eta_*>1/m`.
This is a stronger construction gate than the shell-enstrophy threshold
`eta_*>1/m^2`.

Tube-shape robustness. The preceding product is not restricted to an exactly
fixed profile. Write the selected localized lineage at stage `j` as

```text
u_j(x) = U_j v_j(m^j(x-x_j)),
```

and define `eta_j=K_(j+1)/K_j` for that selected child and parent. Exact change
of variables gives

```text
eta_j
 = (U_(j+1)/U_j)^2 m^(-3)
   ||v_(j+1)||_L2^2/||v_j||_L2^2,

||u_(j+1)||_L3/||u_j||_L3
 = sqrt(m eta_j)
   (||v_j||_L2/||v_(j+1)||_L2)
   (||v_(j+1)||_L3/||v_j||_L3).
```

Multiplication through generation `J` telescopes the shape factors:

```text
||u_J||_L3/||u_0||_L3
 = sqrt(product_(j=0)^(J-1)(m eta_j))
   (||v_0||_L2/||v_J||_L2)
   (||v_J||_L3/||v_0||_L3).
```

Therefore a compact return tube with `L2` and `L3` norms bounded above and
bounded away from zero preserves the cumulative threshold up to one uniform
endpoint constant; there is no exponentially accumulating shape penalty.
This formula requires `eta_j` for one coherently selected spatial lineage, not
total next-band energy. To infer growth of the full solution's `L3` norm, the
CAP must additionally enclose the background in `L3` or spatially isolate the
child so cancellation cannot hide it.

### Executable nested-window observation theorem

The concise proof artifact for this implication is
[`nested-window-door-d-criterion.md`](../proofs/nested-window-door-d-criterion.md).
The longer derivation here records its construction context and alternative
gauges.

A more robust positive criterion avoids a nonunique decomposition into child
and background. Let `u` be the unique maximal smooth solution on
`[0,T_max)` arising from one smooth, mean-zero, divergence-free periodic datum.
Fix once and for all a nonzero smooth radial reference window `chi` satisfying
`0<=chi<=1`, supported in the unit ball, and require `ell_0<L/2`. On the torus
use the periodization

```text
chi_(ell,x_0)(x)
  = sum_(n in Z3) chi((x-x_0+nL)/ell).
```

Put `A_chi=integral_(R3) chi>0`. All integrals and norms below use
unnormalized Lebesgue measure. At these radii the lifted supports do not
overlap, `0<=chi_(ell,x_0)<=1`, and its torus integral is `ell^3 A_chi`.
Fix `m>1`. Suppose there are
strictly increasing times `t_j in [0,T_max)` and centers `x_j in T3`. Let

```text
ell_j = ell_0 m^(-j),
chi_j(x) = chi_(ell_j,x_j)(x),
K_j = (1/2) integral chi_j |u(t_j)|^2 > 0,
C_j^3 = integral chi_j |u(t_j)|^3.
```

For the replicator interpretation it is useful for the centers to form nested
observation regions. A sufficient ball-containment gate is

```text
dist_T3(x_(j+1),x_j) + ell_(j+1) <= ell_j.
```

Exploration may locate centers by a deterministic maximization and tie-break
rule, while a confirmation/CAP must freeze and enclose the allowed center map.
This condition nests the containing balls, not necessarily the supports of an
arbitrary cutoff. Because the balls are sampled at different times, it also
does not by itself identify a material parent--child lineage; that stronger
claim requires a Lagrangian or return-map condition. Nesting is not needed for
the norm implication itself.

Normalize the total field in the window by

```text
U_j = sqrt(2K_j/ell_j^3),
v_j(y) = u(t_j,x_j+ell_j y)/U_j.
```

Here `u` is evaluated through its periodic lift. Then
`integral chi |v_j|^2=1`. If `eta_j=K_(j+1)/K_j` and

```text
q_j = (integral chi |v_j|^3)^(1/3),
```

an exact change of variables gives

```text
C_j = sqrt(2K_j) ell_j^(-1/2) q_j,
C_(j+1)/C_j = sqrt(m eta_j) q_(j+1)/q_j,
C_J/C_0 = sqrt(product_(j=0)^(J-1)(m eta_j)) q_J/q_0.
```

Weighted Hölder gives a universal shape lower bound:

```text
1 = integral chi |v_j|^2
  <= (integral chi |v_j|^3)^(2/3) (integral chi)^(1/3),

q_j >= (integral chi)^(-1/6).
```

Because `0<=chi_j<=1`, the global norm also obeys

```text
||u(t_j)||_L3 >= C_j.
```

Consequently there is no profile-shape hypothesis in the positive norm gate:

```text
C_j >= sqrt(2) (integral chi)^(-1/6) sqrt(K_j/ell_j).
```

There is also an exact Reynolds-number interpretation. Define the local
amplitude and Reynolds number by

```text
U_j = sqrt(2K_j/ell_j^3),
Re_j = U_j ell_j/nu = sqrt(2K_j/ell_j)/nu.
```

Then

```text
Re_(j+1)/Re_j = sqrt(m eta_j),
C_j = nu Re_j q_j.
```

Thus the cumulative product `product(m eta_j)` is exactly
`(Re_J/Re_0)^2`. The nested-window blowup gate says that the selected shrinking
observation regions reach unbounded local Reynolds number, and weighted Hölder
then converts that fact into an unbounded global critical `L3` norm. In
particular, a uniform window-energy ratio `eta_j>=eta_*>1/m` makes `Re_j` grow
geometrically. For dyadic shrinkage this is the stronger threshold
`eta_*>1/2`, rather than the spectral-enstrophy threshold `eta_*>1/4`.

It follows directly that if `t_j` has a finite accumulation time and
`limsup K_j/ell_j=infinity`, then the global `L3` norm is unbounded along a
subsequence. For exact ratios `eta_j=K_(j+1)/K_j`, one has

```text
K_J/ell_J = (K_0/ell_0) product_(i=0)^(J-1)(m eta_i).
```

Hence the latter condition is equivalent to

```text
limsup_(j->infinity) product_(i=0)^(j-1)(m eta_i) = infinity.
```

The timing side is equally data-native. Define the measured normalized stage
duration

```text
tau_j = nu (t_(j+1)-t_j)/ell_j^2.
```

If instead the recurrence map measures the stage duration in local turnover
units, define

```text
s_j = U_j (t_(j+1)-t_j)/ell_j = Re_j tau_j.
```

The corresponding exact physical-time identity is

```text
t_(j+1)-t_j = (ell_0^2/nu) s_j m^(-2j)/Re_j.
```

Since `ell_j=ell_0 m^(-j)`, this is the exact identity

```text
t_(j+1)-t_j = (ell_0^2/nu) tau_j m^(-2j).
```

Because `tau_j` is the exact normalized duration and the times are strictly
increasing, finite accumulation is equivalent to

```text
sum_j tau_j m^(-2j) < infinity.
```

A uniform bound on `tau_j` is sufficient but not necessary. The sharp
nested-window conditional criterion is therefore the pair

```text
limsup_J product_(j=0)^(J-1)(m eta_j) = infinity,
sum_j tau_j m^(-2j) < infinity.
```

Proof of the endpoint implication. The duration condition gives a finite limit
`T_infinity=lim_j t_j<=T_max`. The product condition and the weighted Hölder
bound give `limsup_j ||u(t_j)||_L3=infinity`. If `T_infinity<T_max`, smoothness
and continuity into `L3(T3)` on a compact neighborhood of `T_infinity` give a
finite uniform bound, a contradiction. Hence `T_infinity=T_max<infinity`.
The smooth unforced datum therefore has no global smooth continuation, which
is Clay door D. The unproved content is producing the infinite sequence on one
exact trajectory, not this endpoint implication.

Uniform CAP corollary. If one verified return tube forces, for every stage,

```text
Re_(j+1) >= rho Re_j with rho>1,
s_j <= s_* < infinity,
```

then `Re_j>=Re_0 rho^j`, so `C_j` is unbounded and

```text
sum_j (t_(j+1)-t_j)
 <= (ell_0^2 s_*/(nu Re_0))
    sum_j (m^(-2) rho^(-1))^j
 < infinity.
```

Together with one return for every `j`, reconstruction of the same exact
physical trajectory, `0<s_j<=s_*`, the fixed amplitude/window normalization,
and one compact initial set of smooth periodic data, these inequalities imply
door D. Under that normalization the first gate is exactly
`eta_j>=rho^2/m`; it simultaneously supplies critical-norm growth and makes
the turnover-normalized stage times summable. These are simple uniform
numerical margins inside the larger topological recurrence certificate; the
cumulative criterion above is more general.

This is a positive blowup implication without profile similarity or any
child/background cancellation assumption. Profile recurrence is needed only
to prove the infinite sequence of energy and timing inequalities. To use
bounded `C_j` as negative evidence, however, one must control both the
whole-torus `L3` norm outside the window and its values throughout each
inter-event interval; the singular behavior could be elsewhere or between
sampled times.

The numerical first pass should therefore report the frozen window, center
selector, `ell_j`, `K_j`, `C_j`, `q_j`, `eta_j`, containment/nesting margin,
and the exterior `L3` budget separately. A Fourier-band efficiency alone does
not identify a coherent spatial child.

## 3. Induction object actually required

For the localized geometric-copy strategy, the same-torus dilation no-go fixes
the required recurrence geometry: a changing-domain, variable-shape skew
product carrying the complete exterior field. It does not exclude spectral
product criteria, non-copying cascades, anisotropic/noncompact inductions, or a
direct differential inequality.

At stage `n`, choose center `x_n`, length `ell_n`, amplitude `U_n`, and an
orientation `A_n in O(3,Z)`, and set

```text
R_n = L/ell_n,
epsilon_n = nu/(U_n ell_n),
v_n(y)
 = U_n^(-1) A_n^T u(t_n,x_n+ell_n A_n y),  y in T3_(R_n).
```

In inertial time `s=U_n(t-t_n)/ell_n`, the full field solves exactly

```text
partial_s v = -P_(R_n)(v.grad v) + epsilon_n Delta v.
```

Let `Phi^(theta)_(R,epsilon)` denote this flow. Fix the amplitude gauge

```text
integral chi |v_n|^2 = 1.
```

A deterministic event and gauge select a duration `theta(v)`, offset `a(v)`,
signed-permutation lattice rotation `Q(v) in O(3,Z)`, and the unique positive
velocity gain `g(v)` that restores this normalization after the return. Since
`Q` is discrete, it must be frozen on each connected chart or treated as one
of finitely many separate branches. For a fixed integer spatial ratio `m>1`,
define

```text
P(R,epsilon,v) = (mR, (m/g(v))epsilon, v_new),

v_new(y)
 = g(v)^(-1) Q(v)^T [Phi^(theta(v))_(R,epsilon) v]
     (a(v) + Q(v)y/m).
```

This corresponds to the physical updates

```text
ell_(n+1) = ell_n/m,
U_(n+1) = g_n U_n,
A_(n+1) = A_n Q_n,
x_(n+1) = x_n + ell_n A_n a_n  (mod L),
t_(n+1) = t_n + (ell_n/U_n) theta_n.
```

With this fixed normalization, the window-energy ratio and gain obey exactly

```text
eta_n = K_(n+1)/K_n = g_n^2/m^3,
Re_(n+1)/Re_n = g_n/m = sqrt(m eta_n).
```

The argument map from `T3_(mR)` to `T3_R` is one-to-one, so `P` retains the
entire physical torus as an expanding normalized domain. It is not the
forbidden covering dilation on one fixed torus.

One simple uniform CAP design window for one localized child is

```text
m < g_- <= g_n <= g_+ < m^(3/2).
```

The lower inequality gives

```text
epsilon_n <= epsilon_0 (m/g_-)^n -> 0,
t_* - t_0
 <= (ell_0 theta_+/U_0) sum_n (m g_-)^(-n) < infinity.
```

If the return tube has a uniform positive normalized core `L3` or enstrophy
floor, then respectively the critical `L3` norm or the enstrophy grows without
bound along `t_n` increasing to `t_*`, since their physical scaling factors are `U_n ell_n` and
`U_n^2 ell_n`. Either contradicts smooth continuation. The lower inequality
`g_->m` is the load-bearing Door-D gate.

The upper inequality is a convenient strict energy-compatible design margin,
not a necessary pointwise law. If `k_n` is the normalized core kinetic energy,
then the exact physical core-energy ratio is

```text
E_core,n/E_core,0
 = product_(j=0)^(n-1)(g_j^2/m^3) (k_n/k_0).
```

The global energy inequality forces this product to remain bounded. With an
amplitude gauge fixing `k_n`, a uniform lower bound `g_j>=g_->m^(3/2)` is
impossible, while isolated gains above `m^(3/2)` and the equality endpoint are
not excluded. Requiring `g_+<m^(3/2)` simply keeps every certified stage inside
the open super-viscous, core-energy-decreasing window.

The limit `epsilon_n->0` is load-bearing. Any all-stage CAP based on this
continuously compactified `(r,epsilon)` bundle must close its estimates at an
Euler endpoint; a tail inverse that relies on positive heat damping cannot be
uniform enough for that strategy. This does not rule out a direct
positive-viscosity induction that never extracts such a limit.

Euler-endpoint extraction. Suppose the parameterized state bundle, solution
maps, gauges, pressure/Leray operators, and return map have been proved to
extend continuously and strongly to the compactified corner
`(r,epsilon)=(0,0)`, where `r=1/R`. This requires local strong compactness
sufficient to pass the quadratic nonlinearity, uniform existence and event
transversality, convergence of periodic pressure images, and control of every
escaping-energy defect. If the proposed trapping or covering inequalities are
also uniform and strict up to that corner, boundary restriction removes the
Laplacian term and gives the corresponding Euler, or Euler-plus-far-field-germ,
covering relation. The limiting field need not be a decaying finite-energy
Euler field; global normalized `L2` can diverge. Under these premises, failure
of the candidate tube at `(0,0)` prevents this particular compactified CAP from
proving infinite recurrence. It does not rule out every conceivable viscous
blowup argument. The efficient search order for this strategy is therefore:

```text
Euler endpoint at (R,epsilon)=(infinity,0),
then large finite R at epsilon=0,
then a uniform wedge 0<=epsilon<=epsilon_0,
then one finite-epsilon smooth periodic launch.
```

This is a route reduction, not an Euler-to-Navier--Stokes implication: success
at the first two lines remains Euler evidence until the uniform viscous wedge
and the one-datum covering argument are proved.

At each finite `R`, one exact algebraic split of the full normalized field is

```text
c = Pi_<=Lambda P_R(chi v),
b = Pi_<=Lambda P_R((1-chi)v),
h = (I-Pi_<=Lambda)v,
c+b+h = v.
```

Here `c` and `b` are resolved projected window and complement contributions;
because `P_R` is nonlocal, they are not spatially supported core and exterior
fields. The pressure and Leray projection must always be evaluated on `c+b+h`.
A fixed normalized physical-frequency cutoff contains `O(R^3)` Fourier modes,
so this split is not a uniformly finite-dimensional representation as
`R->infinity`; a local basis or another uniform analytic representation is
still required.
No uniform global normalized `L2` exterior bound follows from the physical
energy inequality when `g<m^(3/2)`: any nonvanishing physical background
reservoir is divided by the shrinking factor `U_n^2 ell_n^3`. A tube could
obtain such a bound only by proving matching background decay, not by assuming
it. A proposed general compactification must instead retain a scale-weighted
physical-energy reservoir, local background germs, and profile/defect measures
for mass escaping to normalized infinity or other relative scales. To call the
far-field pressure contribution harmonic, introduce nested inner and outer
cutoffs with a separating annulus; only pressure sources outside the outer
cutoff are harmonic on the inner core. Their full harmonic Taylor germ, or
finite jets with a proved remainder, must be retained. None of these proposed
coordinates is yet proved to furnish the required compact state space. This is
the profile-tree boundary already isolated in
`proofs/b158-bubble-tree-atlas-boundary.md`.

For a finite-global-`L2` Euler endpoint this noncompactness is exact. Euler flow
conserves normalized kinetic energy on `T3_R`, while the return-map change of
variables gives

```text
||v_new||_L2(T3_(mR))^2
 = (m^3/g(v)^2) ||v||_L2(T3_R)^2.
```

Consequently, if `g(v)<=g_+<m^(3/2)` on every stage, every nonzero endpoint
orbit has exponentially growing global normalized `L2` norm. No trapping set
uniformly bounded in that norm can exist, and a nonzero fixed profile would
force the boundary value `g=m^(3/2)`. This proves that local/profile-tree
compactness is necessary throughout the open core-energy-decreasing window;
it is not merely a conservative numerical design choice.

Alternative full-energy gauge. One may instead normalize
`||v_n||_L2(T3_(R_n))=1`. Put

```text
d_n = ||Phi^(theta_n)_(R_n,epsilon_n) v_n||_L2^2
      / ||v_n||_L2^2.
```

The normalized energy identity gives `0<=d_n<=1`; the intended nonzero smooth
return has `d_n>0`. Restoring the full-energy gauge after the domain rescaling
forces the exact gain

```text
g_n = m^(3/2) sqrt(d_n).
```

More explicitly, for a smooth stage,

```text
1-d_n
 = 2 epsilon_n integral_0^theta_n
       ||grad Phi^(s)_(R_n,epsilon_n) v_n||_L2^2 ds.
```

At a strongly attained smooth Euler endpoint `d_n=1`, so
`g_n=m^(3/2)` and the global normalized `L2` expansion disappears. A weak
corner limit is not allowed to inherit this equality unless the CAP has
already excluded an energy defect.

Put

```text
D_N = product_(j=0)^(N-1) d_j,
M_N = product_(j=0)^(N-1) (m d_j) = m^N D_N.
```

Then the exact full-energy-gauge identities are

```text
K_tot(t_N)/K_tot(t_0) = D_N,
U_N = U_0 m^(3N/2) sqrt(D_N),
U_N ell_N = U_0 ell_0 sqrt(M_N),
epsilon_N = epsilon_0/sqrt(M_N),
t_(n+1)-t_n
 = (ell_0/U_0) theta_n m^(-2n) M_n^(-1/2).
```

For total kinetic energy `K_tot=(1/2)||u||_L2^2`, the first identity is
equivalently

```text
D_N
 = 1 - (nu/K_tot(t_0)) integral_(t_0)^(t_N) ||grad u(t)||_L2^2 dt.
```

Thus `g_n>m` is algebraically equivalent to `d_n>1/m`, but the pointwise
strict inequality alone does not force unbounded amplification: the factors
`m d_n` may approach one with summable excess. Unbounded amplification of the
chart factor `U_N ell_N`, equivalently viscosity decay along a subsequence,
requires at least `limsup M_N=infinity`. Divergence of the localized quantity
`C_N` instead has the exact condition `limsup M_N q_N^2=infinity`; either
factor may carry the growth. Because `C_N<=||u(t_N)||_L3`, this is sufficient,
not necessary, for divergence of the whole-torus `L3` norm. Finite-time
accumulation separately requires

```text
sum_n theta_n m^(-2n) M_n^(-1/2) < infinity.
```

A uniform margin `d_n>=d_->1/m` with bounded `theta_n` is sufficient for
`M_N->infinity` and finite-time accumulation. It is not sufficient for Door D
without the local `k_n` or `q_n` factor below.

This gauge does not itself measure concentration. Define

```text
k_n = integral chi |v_n|^2,
q_n^3 = integral chi |v_n|^3,
```

and require `k_n>0` at every stage under consideration. Then

```text
eta_n = K_(n+1)/K_n = d_n k_(n+1)/k_n,
q_n >= sqrt(k_n) (integral chi)^(-1/6),
C_n = U_0 ell_0 sqrt(M_n) q_n.
```

Consequently, the sharp universal sufficient condition available from this
window-energy-only lower bound is
`limsup M_n k_n=infinity`, together with finite-time accumulation. It is not a
necessary condition, because shape concentration can make `q_n` diverge while
`M_n k_n` stays bounded. A
convenient stronger condition is `inf_n k_n>0` and
`limsup M_n=infinity`. Total-energy retention without this local factor has a
decisive false positive: the globally smooth mean-zero periodic shear

```text
u(t,x) = exp(-nu kappa^2 t) (sin(kappa x_2),0,0),
kappa = 2pi k/L for a nonzero integer k,
```

has `D_N=K_tot(t_N)/K_tot(t_0)` bounded away from zero for any chosen
`t_N` increasing to a finite time, hence `M_N=m^N D_N->infinity` along
arbitrary shrinking charts. Yet its energy in every fixed normalized core
satisfies `k_n=O(ell_n^3)`, so `M_n k_n->0` for `m>1`. The apparent
gain is global normalization, not physical concentration.

This is exactly the earlier spatial-window criterion in a different gauge. If
`K_n=(1/2) integral chi_n |u(t_n)|^2` and
`K_tot(t_n)=(1/2)||u(t_n)||_L2^2`, then

```text
K_n = K_tot(t_n) k_n,
M_n k_n = (ell_0/K_tot(t_0)) K_n/ell_n.
```

Thus the full-energy gauge reveals useful dissipation bookkeeping but creates
no independent route around the required localized-energy concentration.

The full-energy gauge therefore improves bookkeeping and supplies a uniform
normalized `L2` bound, but it only relocates the profile-tree defect. Even weak
compactness across the changing domains needs an explicit common embedding or
restriction topology. Strong compactness still requires local tightness,
frequency control, translation and relative-scale control, and the complete exterior pressure data. The
local-window and full-energy gauges are alternatives; the identity
`eta_n=g_n^2/m^3` applies only to the former fixed-window gauge.

After compactifying `r=1/R`, a stable-profile version would require the
pointwise strict fiber condition

```text
for every v in K_(r,epsilon):
  P(r,epsilon,v)
    lies in interior K_(r/m,(m/g(r,epsilon,v))epsilon).
```

For an unstable profile this must be an h-set covering relation: stable and
tail coordinates enter strictly, unstable exit faces are avoided, and the
unstable projection has nonzero Brouwer degree. Compact nested finite-stage
preimages would then select one initial state whose one physical trajectory
survives every generation.

The last selection step is elementary once the CAP topology is honest. Let
`K_0` be compact in a state topology whose tail envelope embeds into smooth
periodic data, and define

```text
S_N = {z in K_0 : P^j(z) is defined and lies in K_j for 0<=j<=N}.
```

If the finite covering calculation proves every `S_N` is nonempty and closed,
then `S_(N+1) subset S_N`. Compactness of `K_0` and the finite-intersection
property give

```text
intersection_(N>=0) S_N is nonempty.
```

Every state in this intersection generates all stages of one orbit. Thus the
CAP may not substitute a different optimizer or datum at each `N`: it must
certify the closed nested sets in one fixed compact initial h-set. General
bounded balls in infinite-dimensional spaces are not strongly compact, so the
analytic tail envelope and profile-defect coordinates are part of this
topological premise, not implementation details.

The quantifiers must also be horizon-independent: one parameterized family
`K(r,epsilon)`, one event/gauge rule, one return map, and one collection of
error bounds must generate every `S_N`. None may be reoptimized after choosing
the horizon `N`; otherwise the sets need not be nested and compact
intersection does not select one infinite trajectory.

A convenient rectangular proof domain is `R>=R_0` and
`0<=epsilon<=epsilon_0`; an orbit-adapted cusp or wedge reaching `(0,0)` could
also suffice. Minimum CAP gates on the chosen domain are:

1. A full core/background/tail residual radii inequality.
2. An analytic tail inequality that remains valid at `epsilon=0`.
3. Bracketed existence, uniqueness, and transversality of the return event.
4. Directed invertibility of translation, phase, center, rotation, and
   amplitude gauges.
5. A uniform lower gain `g_->m`. In a local-window gauge, add either the
   convenient strict upper margin `g_+<m^(3/2)` or an exact cumulative
   core-energy compatibility bound. In the full-energy gauge, use the
   cumulative-energy alternative: strong attainment of the Euler boundary
   forces `g=m^(3/2)` there and forbids the strict upper option on any proof
   domain containing `epsilon=0`.
6. Strict output bounds for the core, physical exterior reservoir, harmonic
   germs with remainders, profile defects, and analytic tail.
7. Bounded offsets `|a_n|<=a_*`; then `sum ell_n<infinity` makes the physical
   centers converge to one point.
8. A positive core critical-norm floor, persistent separation from every
   planar/2D3C class, and nonzero vortex stretching.
9. Periodic-to-Euclidean pressure/Leray image bounds uniform as `R->infinity`.
10. A trapping or covering-degree argument selecting one smooth initial datum
    and identifying every stage with that same exact physical trajectory.
11. At the Euler boundary, either an aperiodic topology that does not force a
    periodic point, or a rigorous enclosure showing why every forced periodic
    point lies outside all applicable Chae localization/Liouville classes.

For a proposed uniform localized dyadic tube centered on an observed stage, a
rigorous local upper bound `eta<=1/2` (equivalently `g<=2` under the fixed
normalization) rejects that tube. It does not rule out a transient sequence
whose later cumulative gains are larger. Other immediate failures are a
nonuniform Euler endpoint, a forced Chae-eligible periodic point, loss of the
return tube, unbounded center offsets, failure of the exterior/tail enclosure,
retuning the datum between stages, or loss of genuine three-dimensional
stretching. Separately, a first dyadic spectral band ratio
`eta_band,0<=1/4` rejects that proposed first passage, or a uniform return tube
whose frozen gate demands `eta_band,j>1/4` from that stage. It cannot reject
the general cumulative product criterion, because later stages could
compensate. It also does not establish the spatial-window bound. Failure of either cascade route does
not imply regularity.

## 4. Post-horizon discriminator using already retained states

Evidence boundary. None of the diagnostics in this section belong to the
frozen post-horizon campaign. They were specified while that campaign was
already in progress and after earlier `T=0.015` results were known. Their first
application to the retained states is therefore exploratory E1, even if the
arithmetic is deterministic and replayed. A favorable choice of time window,
band origin, scale ratio, or child selector may not be promoted by reusing the
same trajectory. Promotion requires a new preregistered confirmation campaign
whose data were not used to choose those quantities.

Let

```text
x(t) = P(t)/(2E(t)),
```

where `P` is palinstrophy in the B198 convention. B198 proves that a rise
`x(b) = q x(a)` costs centered Fisher action at least `8 log q`. A scale
doubling requires `q=4`, so its exact toll is `16 log 2`.

After the original and public-replay evidence closes, perform an exploratory
postprocessing pass over the accepted `N96/h2` retained trajectory without
reintegration. The independent-verifier limitation remains part of the input
record and caps this postprocessing at E1:

1. Recompute `x(t)` directly at every retained state.
2. Locate the first crossing of `x(t)=4x(0)`, if one exists.
3. Recompute the B198 spectral current and Fisher action through that crossing;
   require the exact lower bound `16 log 2` under refinement.
4. Before inspecting band energies, freeze `kappa_0`, the dyadic band
   boundaries, endpoint selector, and tie rules in a separate exploratory
   record. Then compute fixed dyadic-band kinetic energies and the first
   spectral ratio `eta_band,0`. This working record does not itself choose
   `kappa_0`.
5. If a refined upper enclosure gives `eta_band,0 <= 1/4`, reject only the
   proposed first band passage, or a uniform tube whose frozen gate requires
   `eta_band,j>1/4` beginning there. Do not reject the general cumulative
   product criterion, whose later gains may compensate.
6. Independently compute the frozen nested-window quantities. A localized
   dyadic return candidate must have `eta_window,0>1/2` (equivalently `g>2`
   under the fixed core normalization), bounded turnover time, a stable child,
   and a controlled exterior. Only after both discriminators are reported may
   a new confirmatory trajectory or two-stage CAP experiment be preregistered.

B198 is bookkeeping, not a regularity estimate: it supplies a necessary toll
but no true-NS-specific upper bound on total action. Its argument is compatible
with Tao's averaged equation having infinite total action. A global factor-four
rise in `x` is a sufficient whole-spectrum scale-doubling signature, not a
necessary signature of a localized child whose energy is diluted by a broad
background. Failure to reach it rejects only that global-centroid model; the
fixed-band `eta_band,0` calculation directly tests only the proposed first
spectral passage, while `eta_window,0` tests the distinct localized return
gate.

## 5. Pressure--Riccati route elimination sealed

For

```text
E = (1/2) integral |omega|^2,
R = integral omega^T S omega,
P = integral |grad omega|^2,
r = R/E,
Q_p = integral omega^T (S^2 - Hess p) omega,
Q_nu = 2 integral Delta omega . S omega
       + integral omega^T (Delta S) omega,
```

the exact material identities give

```text
r' = [(Q_p + nu Q_nu)/E + nu r P/E] - r^2.
```

The natural statewise depletion proposal

```text
[(Q_p + nu Q_nu)/E + nu r P/E]
  <= theta r_+^2 + C_0 nu^2 lambda_1^2,  theta < 1,
```

would imply an all-data enstrophy bound. Independent exact sparse convolution
on the existing connected rank-three pressure witness now certifies the
following values after division by the torus volume `V=(2pi)^3`:

```text
E(v)=18,  P(v)=60,  R(v)=4,
DR(v)[N(v)]=536/3,  DR(v)[Delta v]=-16.
```

For `u=a v` this gives

```text
r(a v) = 2a/9,
Qcal_nu(a v) = (268/27)a^2 - (4/27)nu a,
lim_(a->infinity) Qcal_nu(a v)/r(a v)^2 = 201.
```

Therefore every such bound with `theta < 201`, including the required
`theta < 1`, fails at large positive amplitude. The literal all-state proposal
is weaker still: for `u=-A v`, `A>0`,

```text
r(-A v) = -2A/9,
r_+(-A v)^2 = 0,
Qcal_nu(-A v) = (268/27)A^2 + (4/27)nu A.
```

It therefore fails for every finite `theta` and `C_0`, not only below `201`.
The [pressure--Riccati no-go is sealed](../proofs/pressure-riccati-depletion-no-go.md)
by two independent exact routes, strict validation, canonical JSON, artifact
hashes, and copied-root replay. It refutes this instantaneous scalar Riccati
inequality, not every pressure-Hessian or history-dependent regularity
mechanism. The surviving target is a trajectory-dependent or time-integrated
signed pressure corrector with a named true-Navier--Stokes feature that fails
the Tao averaged-equation oracle.

The [turnover-window pressure--Riccati no-go is sealed](../proofs/pressure-riccati-turnover-window-no-go.md).
For \(u_A(t)=A U^{\nu/A}(At)\), exact covariance gives
\(r(u_A)=A r(U)\) and
\(\mathcal Q_\nu(u_A)=A^2\mathcal Q_{\nu/A}(U)\). Standard local Euler/NS
inviscid-limit continuity propagates each strict exact initial margin over a
fixed rescaled interval. Therefore the same pointwise bound and its
unweighted integral fail throughout \([0,c/A]\); the adverse integral is
order \(A\) and the integrated constant is order \(A^{-1}\).

This closes only the unweighted-integration escape. It does not close an
order-\(A\) endpoint/storage corrector, a degenerating time weight, a fixed
physical-horizon estimate, or any genuinely different trajectory mechanism.
The next exact gate is to formulate and test such a scale-critical corrector,
including the mandatory Tao negative oracle.

The [kinetic-ball storage no-go is sealed](../proofs/pressure-riccati-kinetic-storage-no-go.md).
It resolves the bounded endpoint part of that next gate by separating physical
amplitude from integer frequency. For

```text
u_(a,n)(t,x)=a V^[a/(nu n)](nu n^2 t,nx),
```

the exact negative-source values are `r=-2/9`, `H=268/27`, and
`G=4/27>0`. Uniform convergence to the heat flow preserves these signs on a
fixed rescaled interval. The physical adverse integral is bounded below by

```text
c a^2 h/nu + c a g n - C0 c nu lambda1^2/n^2,
```

whereas the kinetic-energy identity confines every endpoint to the same
`L2` ball, independently of `n`. Thus either endpoint orientation fails for
every fixed storage functional uniformly bounded on that whole ball. No
continuity or differentiability of the storage is used.

The negative branch lies outside the dangerous region, and the physical
interval shrinks like `n^-2`. Therefore this theorem does not exclude a
corrector used only for `r>=0`, a derivative/frequency-sensitive storage term
unbounded on fixed kinetic balls, a history term, or a fixed-horizon estimate.
Those are the surviving exact gates; a Clay-facing positive result would still
have to control a named continuation norm and pass the Tao negative oracle.

The [dangerous-region subquadratic storage no-go is sealed](../proofs/pressure-riccati-dangerous-subquadratic-storage-no-go.md).
For each `theta<201`, choose one fixed `eta>3/(201-theta)` and set

```text
b_n=nu eta n,
u_n(t,x)=b_n V^eta(nu n^2 t,nx).
```

The positive witness has `r=2/9`, `H=268/27`, and `G=-4/27`, so the exact
normalized margin at rescaled time zero is
`(4/81)[201-theta-3/eta]>0`. Fixed-eta local continuity preserves positive
`r` and a positive margin on a fixed rescaled interval. The resulting adverse
integral is order `n^2`; the endpoint radius is order `n`. Hence either
endpoint orientation fails for every fixed whole-ball envelope
`M_Z(R)=o(R^2)`.

The orders tie at `M_Z(R)=O(R^2)`, so that global-cover family alone does not
refute the quadratic boundary.

The [localized dangerous-storage no-go is sealed](../proofs/pressure-riccati-localized-dangerous-storage-no-go.md).
First freeze one compact Euclidean witness obtained from a Følner cutoff of
the strict periodic source. The pressure-Poisson source has zero mean, which
allows the nonlocal Hessian-pressure multiplier to pass to the Euclidean
large-cube limit. Periodize that fixed witness once on each expanding torus,
then use the exact diffeomorphism back to the fixed torus:

```text
b_n=nu eta n,
u_n(t,x)=b_n V_n(nu n^2 t,n(x-x_0)).
```

The map has Jacobian `n^-3`. Hence `K(u_n)=O(n^-1)` while the dangerous
pressure--Riccati integral is `Omega(n^2)`. Energy keeps both endpoints in a
shrinking `L2` ball, so either endpoint orientation fails for every single
storage uniformly bounded on one whole local `L2` ball. This includes
arbitrary locally bounded quadratic coefficients and requires neither
continuity nor differentiability of storage.

The compact witness and common rescaled interval are existential analytic
objects, not numerically enclosed. The physical interval still shrinks like
`n^-2`, and derivative/frequency-sensitive storage unbounded on every `L2`
ball and genuine histories survive. The next admissible pressure gate must use
one of those stronger topologies and identify a named true-pressure term that
fails under Tao averaging.

The [Sobolev-storage no-go below H5/2 is sealed](../proofs/pressure-riccati-hs-storage-no-go.md).
The exact two-scale periodic source

```text
w=v-(1/6)v(3x)
```

has `r=7/45>0` and `G=194/135>0`. After one frozen compact localization,
take `eta_n=n^-alpha` and the same expanding-torus pullback. For every fixed
finite `theta` and `0<=s<5/2`, the interval

```text
max(0,s-1/2)<alpha<2
```

is nonempty. The adverse integral grows like `n^(2-alpha)`, while both
endpoint `H^s` norms decay like `n^(s-1/2-alpha)`. Thus either endpoint
orientation fails for every one n-independent functional uniformly bounded on
one whole local `H^s` ball. This covers derivative- and frequency-sensitive
functionals whenever they are locally bounded in that topology, including
energy, enstrophy, palinstrophy, and their finite combinations.

The exponent window closes exactly at strong `H^(5/2)`. The compact witness
and common interval remain analytic existentials; the exact source and
rational exponent algebra are machine replayed. The leading positive sign is
the viscous heat derivative `G`, not a pressure-Poisson feature destroyed by
Tao averaging. This remains route elimination, not an A/B mechanism.

The [strong-H5/2 sharpness theorem is also sealed](../proofs/pressure-riccati-hfivehalf-sharpness.md).
A direct `L3` Sobolev interpolation proves

```text
|r(u)|<=C_* ||u||_(H^(5/2)),
```

while the exact quotient identity is `r'=Qcal_nu-r^2`. Thus `Z=r` closes the
endpoint inequality on every `r>=0` interval when `theta>=1`; at `theta=1`
and zero constant subtraction it is equality. This is the wrong coefficient
range for regularity. When `theta<1` and `C0=0`, the exact surviving term is
the positive history `(1-theta) integral r_+^2 dt`; for `C0>=0`, it is the
only positive nonconstant residual. Endpoint scaling is no longer the main
unknown.

## 5A. Exact pressure-Hessian maximum-strain discriminator

The [maximum-strain discriminator is sealed](../proofs/pressure-hessian-maximum-strain-discriminator.md).
For `A_ij=partial_j u_i`, `Q=-tr(A^2)/2`, and
`R_A=-tr(A^3)/3`, it reconstructs the true pressure law
`Delta p=2Q`, the deviatoric Hessian and its structured curl, and the exact
material identities for `Q`, `R_A`, `V=4Q^3+27R_A^2`, and
`X=|S|^2/2`.  In particular,

```text
D_t X=B-Pi+nu Delta X-nu|grad S|^2,
B=-tr(S^3)-(1/4)omega^T S omega,
Pi=S:Hdev.
```

The six-mode control has an analytically certified global maximum `X=18` and
all coefficientwise residual supports are empty.  The independent shear guard
has arbitrarily large strain while `Q=R_A=V=Hdev=B=Pi=0`, preventing a false
promotion from restricted-Euler invariants to a continuation norm.

The exact surviving theorem is conditional.  If every maximizer of `X` obeys

```text
[B-Pi]_+ <= a(t) Phi(max X)
```

with a noncircular `a in L1` and an Osgood modulus `Phi`, then the maximum Dini
lemma bounds `max X`; the resulting `L1_t Linfinity_x` strain bound continues
the solution.  No such all-data inequality is proved, and no averaged or Tao
operator is present.  The certificate is therefore a true-NS machine
prefilter and an exact statement of the missing implication, not regularity.

Claim: true pressure closure, material invariants, and the maximum-strain
identity are replayed exactly; the all-maximizer Osgood hypothesis is a valid
conditional continuation criterion.  Status/evidence: E3 prefilter plus
analytic conditional theorem, with 14 focused and 179 pressure-lineage tests
passing and a clean hostile review.  Clay door: none.  Falsifier: any exact
sign, coefficient, residual, hash, clean-copy, maximum-Dini, Osgood, or
continuation error.  Next gate: test the maximum-point pressure sign and every
data-independent Osgood coefficient on an actual global strain maximizer,
then retain only dissipation-aware or time-integrated survivors.

## 6. Decision after the current campaign

- The frozen campaign failed scientifically because no accepted-field peak was
  reached by `T=0.12`. Every instantiated run-level numerical and resolution
  gate passed; event-dependent aggregate refinement gates were not
  instantiated. Its exact public replay is E1 evidence, while the unsuccessful
  independent supplement is retained as a limitation. No E2 seal is eligible.
- In exploratory retained-state postprocessing, if `eta_band,0 <= 1/4`, reject
  only the proposed first passage, or a uniform tube whose frozen gate requires
  `eta_band,j>1/4` beginning at that stage. Do not reject the general cumulative
  product cascade. This says nothing about the nested-window ratio. If only
  `x` fails to approach `4x(0)`, reject the
  whole-spectrum scale-doubling interpretation but retain separately supported
  localized hypotheses.
- Build a localized return-map CAP around this field only if the independent
  spatial diagnostic has `eta_window,0>1/2`, `g>2`, a bounded turnover time,
  and stable exterior/tail behavior. A two-stage same-datum certificate remains
  finite-stage evidence until a uniform return theorem closes every generation.
- The factor-201, kinetic-ball endpoint, dangerous-region subquadratic,
  localized locally-L2-bounded, and below-`H^(5/2)` pressure--Riccati no-gos
  are sealed, and the strong-`H^(5/2)` boundary has the explicit critical
  corrector `Z=r` for the non-damping range `theta>=1`. Restrict future
  pressure searches to control of the `theta<1` positive history by a named
  continuation norm and true Navier--Stokes structure absent from Tao
  averaging.
