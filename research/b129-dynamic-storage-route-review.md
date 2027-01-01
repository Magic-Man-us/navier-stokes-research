# Independent exact-byte rereview: repaired B129 dynamic-storage route

Date: 2026-08-29

## Verdict: GO

The repaired note closes every issue in the first hostile review. Its exact
storage identities, six-mode transfer, all-state two-weight no-go, Feshbach
block algebra, scalar B113 consequence, and invariant-radius constants are
correct. The graph-metric discussion no longer claims a nonexistent
classification, and the strong-storage packet now states the dissipation,
temporal-regularity, nonfeedback, and slab-endpoint hypotheses actually used
by its first-contact proof.

This GO is for a precise route theorem and falsifiable successor packet. It is
not evidence that any proposed metric satisfies the packet. No B56
continuation, full correction, arbitrary-data theorem, blowup result, or Clay
claim follows.

## Frozen bytes

```text
6a347ceea7c6abf7ab06fa7daab5417ab139d544f3defa56d91c8382bae33297
  /tmp/b129_dynamic_storage_route.md

59247d5286ab639b9b15979155644cf90839ae7c449887607f3659e0f0f42d3f
  /tmp/b129_dynamic_storage_route_review.md

de44377f1121d447ea5c5d1cdca1e961685be4e1f87c8b4cc54b86feaf50e1c2
  /tmp/b129_dynamic_storage_route_repair.md
```

All three match the externally supplied values. The repaired note hash is
recomputed again at the end of this rereview. No original or repository file
was edited.

## 1. Storage identity and scalar equivalence remain correct

For the real-field pairing,

```text
V=<w,Sw>,
w_t=Lw+g+Q(w,w)
```

gives

```text
1/2 V'
=1/2<w,S_dot w>+<Sw,Lw>+<Sw,g>+<Sw,Q(w,w)>
=<w,1/2(S_dot+L^*S+SL)w>+<Sw,g>+T_S(w).
```

The repair explicitly identifies complex Fourier pairings with their real
parts and requires `S` to be predeclared independently of the unknown
correction. This closes the feedback/circularity caveat: no unrecorded
trajectory derivative of `S` is missing from `K_S`.

For the backward evolution family,
`partial_t U(s,t)=-U(s,t)L(t)`. Differentiating the Gramian still yields

```text
S_dot+L^*S+SL=-R_0,
```

with the sign in (9).

For the B126 inequality, `alpha'=-A_3X^2alpha`, so

```text
(alpha Y)'+alpha D
=alpha(Y'+D-A_3X^2Y)
<=2alpha G_eff^2.
```

The bounds `exp(-A_3J)<=alpha<=1` give only an equivalent energy norm. The
note correctly retains the no-Serrin/no-continuation conclusion.

## 2. Exact triad and force-a=b theorem

The six coefficients in (18) are Hermitian, hence real, and satisfy

```text
p dot A=q dot B=r dot C=0.
```

At `k=p+q=-r`, the ordered convective sum is `i(A+B)`. The Fourier derivative
and the minus sign in `Q=-P[(w dot grad)w]` give

```text
Q_(-r)=P_(-r)(A+B)=(1/3,1/3,2/3).
```

The reflected coefficient at `r` is identical. Pairing both with
`C=(1,0,1)` gives

```text
<Pw,PQ(w,w)>=2,
<Rw,RQ(w,w)>=-2.
```

Therefore

```text
T_(aP+bR)(lambda w)=2(a-b)lambda^3.
```

At a fixed time, every storage, viscosity, center-linearization, and metric-
derivative term is quadratic in `lambda`; the prescribed source pairing is
linear. Since every real `lambda` is allowed by the all-state hypothesis, its
sign can make the cubic positive. An inequality with no state term above
degree two can hold for all amplitudes only when `a(t)=b(t)`.

The repaired scope is exact: this does not exclude a local ball retaining a
cubic term, a reachable-set estimate, a nonquadratic functional, or a general
non-diagonal Euler-invariant storage.

## 3. Feshbach/Riccati signs and graph cubic defect

With `x=Pw`, `y=Rw`, `z=x-Jy`, direct substitution gives the coefficient of
`y` in `z_t` as

```text
AJ+B-JD-JCJ-J_dot.
```

Thus

```text
J_dot=AJ+B-JD-JCJ
```

has the correct signs and produces (30). Since `Pg=0`, the source terms are
`-Jg` in `z_t` and `+g` in `y_t`. With `J(0)=0`, the frozen B126 return probe
implies `J_dot(0)=B(0)!=0`.

Differentiating the Euclidean graph energy gives

```text
N_J=<z,PQ-JRQ>+<y,RQ>.
```

Using `x=z+Jy` in the physical energy cancellation yields exactly

```text
N_J=-<Jy,PQ>-<J^*z,RQ>.
```

The two minus signs and cubic scaling are correct. The note now claims this
defect only for the Euclidean graph storage, unless a separate exact
Euler-invariance identity proves cancellation.

The norm equivalence also remains valid because the triangular coordinate map
and its inverse each have norm at most `1+||J||`.

## 4. Graph-classification repair is mathematically sound

The repaired text compares only two canonical choices:

- physical-energy pullback, which is exactly `||w||_2^2`;
- Euclidean graph energy, which pays (35).

It explicitly denies that this is a classification. Its counterexample is
correct. On a fixed Fourier box with `|k|<=Lambda_box`, curl is self-adjoint
with helical eigenvalues `+-|k|`, so

```text
S_epsilon=I+epsilon curl
```

is positive whenever `0<|epsilon|<1/Lambda_box`. Spectral Galerkin projection
commutes with curl, so energy and helicity cancellation give

```text
<S_epsilon w,Q(w,w)>=0.
```

Pulling this metric through the graph coordinates supplies the advertised
finite-dimensional counterexample. The note also records the essential limit:
curl has unbounded signed spectrum, so fixed nonzero `epsilon` is not uniformly
positive on the full Fourier space. No full-space strong metric is inferred.

This closes repair-ledger items 1--3.

## 5. B113 calculation and scope remain exact

B113's frozen direction satisfies an instantaneous half-energy growth rate
larger than `3,000,000,000||q||_2^2`; hence

```text
d||q||_2^2/dt>6,000,000,000||q||_2^2.
```

For scalar storage `alpha||q||_2^2`, nonincrease at that instant therefore
requires

```text
alpha'/alpha<-6,000,000,000.
```

The factor two and strict sign are correct. The interval coercivity-ratio
statement remains conditional on a growth bound over an interval. The note
continues to distinguish B113's B96 center from the B125 center and transfers
no numerical rate to `c_2`.

## 6. Repaired invariant-radius theorem

The packet now explicitly assumes

```text
m||w||_X^2<=V(w)<=M||w||_X^2,
mathcal D(w)>=kappa_D||w||_X^2,
kappa_D>0
```

with `kappa_D` uniform in cutoff and slab. At a first contact `V=R^2`, equations
(45)--(47) give

```text
1/2 V'
<=-[eta-beta R]mathcal D+mu R^2+rho sqrt(mathcal D).
```

Writing `d=eta-beta R` and applying Young gives

```text
1/2 V'<=-(d/2)mathcal D+mu R^2+rho^2/(2d).
```

The upper metric bound and dissipation domination yield

```text
mathcal D>=kappa_D V/M=kappa_D R^2/M.
```

Consequently the exact strict boundary condition is

```text
d>0,
kappa_D*d/M>2mu,
rho^2<d[kappa_D*d/M-2mu]R^2.
```

These are precisely the repaired equations (48)--(49). No factor of two,
`m/M` reversal, or silent normalization remains.

The temporal hypotheses now make the first-contact derivative literal on each
Galerkin core: `S` is strongly absolutely continuous and corewise strongly C1,
the scalar bounds have continuous closed-slab representatives, and all
inequalities hold at every time. The text properly says that an almost-
everywhere formulation would require a separate integral comparison lemma.

This closes repair-ledger items 4--6.

## 7. Slab endpoint conversion is nonvacuous

If

```text
S_(j+1)(t_j)<=S_j(t_j)
```

in quadratic-form order, the same radius is safe. In the general case,

```text
chi_j>=sup_(v!=0)<v,S_(j+1)v>/<v,S_jv>
```

implies `V_(j+1)<=chi_j V_j`, so
`R_(j+1)^2>=chi_j R_j^2` contains the converted endpoint. The note additionally
requires this new radius to satisfy the next slab's strict nonlinear gate.

Every metric, scalar bound, radius, and conversion factor is frozen before it
is used, and after-the-fact rescaling is forbidden. Uniform `m,M` is no longer
misrepresented as sufficient endpoint closure. This closes repair-ledger item
7.

## 8. Remaining obligations are correctly classified as open

The note does not pretend the following have been supplied:

- full-space uniform metric bounds and tail control;
- a certified symmetric linear margin including both Schur portals;
- a global or closed-ball outward cubic-defect constant;
- a source-dual ledger small enough for the strict radius gate;
- a cutoff-independent `kappa_D`;
- compatible endpoint data on every slab; or
- the Galerkin compactness, uniqueness, and full-equation identification
  passage.

Failure of a proposed metric or radius is labelled rejection of that storage,
not evidence of blowup. Passing a finite matrix screen is not promoted to a PDE
theorem. Even complete closure of this packet would concern the particular B56
datum, not arbitrary initial data.

The truth boundary and recommended computation preserve these distinctions.
This closes repair-ledger item 8.

## 9. Exact-byte hygiene

No duplicated sentence or paragraph remains in the repaired bytes. In
particular, the Section 3 energy-class sentence occurs once. Equation labels
`(36a)`, `(36b)`, `(47a)`, `(51a)`, `(51b)`, and `(51c)` are unique. No stale
“only graph metric,” “sharp dichotomy,” or general “unavoidable cubic defect”
claim remains.

## Final disposition

The repaired B129 note is ready to preserve as a route theorem and successor
certificate design. Promotion must retain its precise no-go quantifiers:
unequal two-weight storage is excluded only for all-state, all-amplitude
differential inequalities with no state term above degree two. The next work is
to construct and outwardly certify one strong metric against (44)--(51c), not
to claim that B56 or general three-dimensional Navier--Stokes is solved.

## Bounded evidence commands

```text
sha256sum /tmp/b129_dynamic_storage_route.md \
  /tmp/b129_dynamic_storage_route_review.md \
  /tmp/b129_dynamic_storage_route_repair.md
```
