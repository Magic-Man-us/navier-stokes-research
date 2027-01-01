# Periodic dilation family and recurrence obstruction for the B55 passage

## Exact result and boundary

Breakthrough 55 is covariant under every integer covering dilation of the three-torus. This gives
an infinite exact family of distinct smooth data whose `Gamma=1` passages occur on successively
shorter physical intervals. It does not concatenate those passages along one solution.

The obstruction is elementary but decisive. A critical dilation by an integer `m>1` multiplies
kinetic energy by `m^2`. The viscous energy identity forbids a nonzero solution from returning at a
later time to its accelerated dilate. More generally, one finite-energy solution cannot enter the
dilated B55 launch balls at unbounded integer scales.

There is a second boundary that must not be hidden. Dilation maps the original open ball onto a
relative ball in the proper closed subspace supported on `m Z^3`. It is not a full-phase-space open ball.
Arbitrary off-sublattice perturbations require a new scale-dependent lattice-algebra ledger.

This theorem proves no temporal recurrence, no P1 or critical Morrey estimate, no long-time
persistence, no arbitrary-data continuation, no singularity or blowup statement, no global continuation or
regularity, and no solution of the Clay problem.

## Same-torus integer covariance

Work on the normalized periodic cube and at unit viscosity. If `(u,p)` solves Navier--Stokes, then
for every integer `m>=1` put

```text
u^[m](x,t)=m u(mx,m^2t),
p^[m](x,t)=m^2 p(mx,m^2t).                                (1)
```

The integer condition is essential: `x -> mx` is a covering of the same torus. A generic
noninteger scale does not preserve periodicity. Direct differentiation gives

```text
partial_t u^[m] =m^3 (partial_t u)(mx,m^2t),
Delta u^[m]     =m^3 (Delta u)(mx,m^2t),
(u^[m] dot grad)u^[m]
                  =m^3 ((u dot grad)u)(mx,m^2t),           (2)
```

and `div u^[m]=0`. Thus (1) is an exact same-viscosity solution. In Fourier variables,

```text
hat u^[m]_(mk)(t)=m hat u_k(m^2t),
hat u^[m]_ell(t)=0 for ell not in m Z^3.                  (3)
```

Normalized integration over the covering torus preserves the average of a periodic integrand.
This is why no volume factor appears below.

The amplitude cannot be reduced while preserving this fixed-viscosity trajectory. More generally,
insert `w(x,t)=a u(nx,bt)` into the equation. The residual coefficients of the heat and nonlinear
terms are, up to the common positive factor `a`,

```text
b-n^2,                    an-b.                            (3a)
```

The two coefficients cannot be separated merely because both fields are nonzero. The exact launch
has 22 modes, while `N(u_*)` has 136 modes, 132 of them outside the launch support. In particular,
the coefficient at `(-8788,-6591,0)` is nonzero. The residual at that off-support mode first forces
`an-b=0`. After this cancellation, any nonzero launch mode has a nonzero heat coefficient and
forces `b-n^2=0`. Hence `b=n^2` and `a=n`; attenuating the amplitude to make an infinite family
summable changes the equation and is not another unit-viscosity B55 passage.

## Complete diagnostic scaling ledger

Let `P_q` be the sharp cutoff used by B55 and use

```text
E_q=(1/2)||P_q u||_2^2,
X=<u,Au>,
P=<u,A^2u>,
T=<Au,N(u)>,
F_q=<P_q u,N(u)>,                                        (4)
```

where `A=-Delta` and `N(u)=-P(u dot grad u)`. At the matched cutoff `q_m=mq`, equations
(2)--(3) and `P_(mq)u^[m]=(P_q u)^[m]` give, at the corresponding time `m^2t`,

```text
E_(q_m)^[m]=m^2 E_q,       X^[m]=m^4 X,
P^[m]=m^6 P,               T^[m]=m^6 T,
F_(q_m)^[m]=m^4 F_q.                                     (5)
```

For B55's division-free products

```text
G=2TE_q-F_qX,
H_gamma=PG-X^2T,
M_P2=q^2X-P,                                                (6)
```

the remaining powers are therefore

```text
G^[m]=m^8G,
H_gamma^[m]=m^14H_gamma,
M_P2^[m]=m^6M_P2.                                         (7)
```

Whenever `X,P,T,G` are positive,

```text
Gamma=PG/(X^2T),          Gamma^[m]=Gamma.                 (8)
```

Every strict B55 endpoint and bridge sign is preserved. If `s_-,s_+,S` are its scaled times and
`L=2197`, the corresponding physical times are

```text
t_-^[m]=s_-/(m^2L^2),
t_+^[m]=s_+/(m^2L^2),
T_H^[m]=S/(m^2L^2).                                       (9)
```

The crossings of the family accumulate toward physical time zero as `m` tends to infinity, but
they belong to different solutions.

## Conjugacy of the exact B55 certificate

Use the natural dilated frequency parameter and cutoff

```text
L_m=mL,                    q_m=mq.                         (10)
```

For a time-independent field define `D_m f(x)=m f(mx)` and `S_m f(x)=f(mx)`. The scale-adapted
norm satisfies

```text
R_(L_m)(D_m f)=m R_L(f).                                  (11)
```

The relative distance from a union of planar Fourier-support subspaces is invariant because the
mode relabeling preserves every plane and both the missed and total squared energies acquire the
same factor `m^2`.

For the normalized B55 variables `v=u/L`, `s=L^2t`, `H_L=-Delta/L^2`, and
`Q_L(a,b)=-(1/L)P(a dot grad b)`, direct calculation gives

```text
H_(L_m) S_m=S_m H_L,
Q_(L_m)(S_m a,S_m b)=S_m Q_L(a,b).                        (12)
```

Consequently every Taylor coefficient is merely relabeled by `k -> mk`. All seven support counts,
normalized Wiener moments, the finite-center commutator moment, residual moments, forcing,
normalized tail, Gronwall rate, denominator, and scaled-time horizon are unchanged. The physical
primitive intervals acquire exactly the powers in (5)--(7). This proves the entire B55 center
passage for every integer covering dilation without rerunning the 209004-mode convolution.

For homogeneous Sobolev norms the same calculation gives

```text
||D_m f||_(Hdot^r)=m^(r+1)||f||_(Hdot^r).                 (13)
```

In particular, the standard homogeneous `H^2` norm grows by `m^3`; (11) uses a changing adaptive
norm and is not a uniform standard-`H^2` estimate.

## The sublattice ball is not a full ball

Let `delta_*` and `eta_*=2^-106` be the B55 initial and trajectory radii. Dilation maps the
original real mean-zero divergence-free phase space bijectively onto the closed subspace

```text
H^2_(mZ^3)={f in H^2: hat f_k=0 for k not in mZ^3}.        (14)
```

Relative to that proper closed subspace, the exact ball ledger is

```text
delta_m=m delta_*,               eta_m=m eta_*.            (15)
```

This statement does not produce a full-phase-space radius. B53's full-lattice product bound at
frequency parameter `L_m` uses the integer strictly above

```text
sqrt(32L_m^3+12L_m^2+(20/3)L_m+1).                        (16)
```

The full-lattice algebra constant therefore grows like `m^(3/2)`. Its nonlinear absorption,
off-sublattice transfer errors, and admissible radius must be recomputed. Importing (15) for
arbitrary modes would use the original constant outside its proved range.

## Viscous energy forbids an accelerating return

Let

```text
E(t)=(1/2)||u(t)||_2^2.                                   (17)
```

Every B55 strong solution satisfies the viscous energy identity, and a Leray--Hopf solution would
already provide the needed inequality:

```text
E(T)+integral_0^T X(t)dt=E(0),             E(T)<=E(0).     (18)
```

Suppose a nonzero trajectory returned at some `T>0` to its accelerating integer dilate,

```text
u(T,x)=m u(0,mx),                         m>1.             (19)
```

Equations (5) and (19) would give

```text
E(T)=m^2E(0)>E(0),                                         (20)
```

contradicting (18). Thus exact dilation iteration creates a family of data; it cannot create a
renormalized state return along one viscous trajectory.

There is also a quantitative launch-ball version. Write `E_*=(1/2)||u_*||_2^2` and let `r_*` be
the B55 initial radius. If a state `w` satisfies

```text
R_(mL)(w-D_m u_*)<m r_*,                                  (21)
```

then `||w-D_m u_*||_2<m r_*`. The elementary Hilbert inequality

```text
||a+b||_2^2 >=(1/2)||a||_2^2-||b||_2^2                   (22)
```

gives

```text
E(w)>=m^2(E_*-r_*^2)/2>0.                                 (23)
```

The last strict sign is replayed from the frozen B55 center and radius. If one finite-energy
solution entered such launch balls at times `T_j` and scales `m_j`, then (18) and (23) would imply

```text
m_j^2 <=2E(0)/(E_*-r_*^2).                                (24)
```

Hence `m_j` cannot tend to infinity. This excludes ultraviolet temporal recurrence through the
certified B55 launch balls. It does not exclude every possible multiscale Navier--Stokes mechanism
or every sequence of scalar `Gamma=1` events.

## Every complete bridge has a quadratic dissipation toll

The preceding pointwise energy floor is not the only obstruction. Inflate the frozen B55 bridge
by its promoted trajectory radius exactly as in the certificate. Its enstrophy lower endpoint
still satisfies

```text
X>3*10^19.                                                 (25)
```

The base physical bridge duration is exactly

```text
Delta t=(s_+-s_-)/L^2
       =1/15445788800000000.                               (26)
```

At scale `m`, equations (5) and (9) multiply the enstrophy floor by `m^4` and divide the duration
by `m^2`. Every complete dilated bridge therefore consumes

```text
integral_bridge X^[m](t)dt
 >[3*10^19/15445788800000000]m^2
 >1942m^2.                                                 (27)
```

For pairwise disjoint passage intervals of one solution, (18) and (27) give

```text
1942 sum_j m_j^2 < E(0).                                  (28)
```

Because every integer scale is at least one, even infinitely many repeated bounded-scale B55
bridges would exhaust finite kinetic energy. Thus no finite-energy trajectory can contain an
infinite disjoint sequence of complete certified dilated bridges.

## Spectral superposition does not evade the obstruction

For a Fourier-disjoint family of critical copies, homogeneous orthogonality gives

```text
||sum_j D_(m_j)u_*||_(Hdot^r)^2
 =||u_*||_(Hdot^r)^2 sum_j m_j^(2r+2).                    (29)
```

Already the kinetic series diverges for infinitely many integer scales. The covering map repeats
the packet across the torus, so there is no Euclidean `m^-3` localization factor.

Disjoint initial supports also do not decouple the dynamics. Exact convolution of the B55 center
at each of the scale pairs `(2,3)`, `(3,5)`, and `(5,7)` finds 360 nonzero mixed modes after
subtracting both self-interactions. Superposition is not a solution, and its cross-packet memory
cannot be discarded.

## What survives as the next target

A finite high-to-low two-scale datum is not ruled out by (20)--(24). Its high packet could undergo
the fast passage and dissipate before a lower-frequency packet reaches its own bridge. Proving
that requires an exact cross-packet interaction and memory estimate; superposition is not a
solution. Even a two-passage theorem would remain local and would not evade the energy obstruction
to unbounded accelerating recurrence.

The executable evidence is
[test_b55_periodic_dilation_recurrence_obstruction.py](../tests/test_b55_periodic_dilation_recurrence_obstruction.py).
