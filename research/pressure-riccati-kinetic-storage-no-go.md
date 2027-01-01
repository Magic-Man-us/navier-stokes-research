# Pressure--Riccati kinetic-ball storage no-go research record

## Result

The order-$A$ endpoint loophole left by the turnover-window theorem closes
for every fixed storage functional bounded on the relevant kinetic-energy
ball. The new sequence keeps physical amplitude and kinetic energy fixed while
sending an integer spatial frequency $n$ to infinity. In the rescaled
heat-layer limit, the exact negative witness has

```text
r=-2/9,
H=Q_p/E=268/27,
G=Q_nu/E+rP/E=4/27>0.
```

The true Navier--Stokes covariance is

```text
u_(a,n)(t,x)=a V^[a/(nu n)](nu n^2 t,nx),
V_s=Delta V+[a/(nu n)]N(V),
Qcal_nu(u)=a^2 n^2 H(V)+nu a n^3 G(V).
```

The local heat-layer limit preserves $r<0$, $H>0$, and $G>0$ on a
fixed rescaled interval. After converting back to physical time, the pressure
piece contributes $O(1)$, the viscous pressure--Riccati piece contributes a
positive $O(n)$, and the proposed constant allowance contributes
$O(n^{-2})$. Meanwhile kinetic energy is nonincreasing and independent of
$n$ initially. Any single endpoint functional uniformly bounded on that
whole fixed $L^2$ ball has only an $O(1)$ endpoint difference.

Status: proven. Evidence: exact E3 route elimination plus a standard local
parabolic lemma. The horizon is existential, not numerical. This is a true
three-dimensional periodic local-trajectory theorem, not a global regularity
theorem, not a blowup theorem, and not a Clay solution.

## What became stronger

The turnover-window result left open endpoint credit of order $A$, because
its kinetic radius grew with $A$. The heat-layer sequence fixes that radius.
For any storage $Z$ bounded on the fixed ball

```text
||w||_2 <= a ||v||_2,
```

the endpoint credit is bounded independently of frequency, but the adverse
integral grows linearly in $n$. No regularity or differentiability of $Z$
is needed. The weakest sequence-specific hypothesis is endpoint credit
$o(n)$.

The result is also independent of the finite coefficient $\theta$, because
the constructed trajectories remain on the negative branch and $r_+=0$.

## Evidence split

The exact certificate reconstructs rather than copies the source values. It
authenticates both earlier mathematical payloads, calls the independently
validated Gaussian-rational Fourier reconstruction, computes the kinetic
energy by Parseval/convolution, changes the cubic signs on $-v$, and derives
$r,H,G$ from $K,E,P,R,Q_p,Q_\nu$. The certificate also binds every power of
$a,n,\nu$, the definitions of $H,G$, the storage quantifiers, and every
truth-boundary field.

The written proof supplies the analytic step that finite arithmetic cannot:
uniform local $H^5$ control for
$V_s=\Delta V+\eta N(V)$, convergence to the heat flow in
$C([0,c];H^3)$, continuity of all five pressure--Riccati observables, and the
resulting uniform sign rectangle in $(\eta,s)$. No fabricated numerical
value of $c$, $\eta_0$, $g$, or $h$ is claimed.

## Exact boundary

This no-go applies to the literal all-state estimate. It does not touch an
estimate used only in the dangerous region $r\geq0$, because this sequence
has $r<0$. It also does not touch storage unbounded on fixed kinetic-energy
balls, derivative/frequency-sensitive storage, an accumulated history term,
an $n$-dependent functional, a fixed positive physical horizon, or a
different depletion quantity.

The source trajectories solve the true three-dimensional periodic equation
and do not lie in a planar or 2D3C invariant subclass. That improves the scope
of the route elimination, not its logical distance to a Clay conclusion.

## Falsifier and next gate

Falsifiers are an incorrect Fourier source value, a failure of Leray
covariance under integer dilation, a wrong derivative power, loss of
$G(-v)>0$, failure of the uniform local heat limit, or a purportedly
kinetic-ball-bounded $Z$ whose bound actually depends on $n$.

The surviving pressure route must now do at least one of the following:

- operate only where $r\geq0$;
- carry derivative or frequency information in an explicitly unbounded
  endpoint functional;
- use a genuine history variable rather than endpoint storage;
- identify a signed pressure-Poisson cancellation unavailable to Tao's
  averaged nonlinearity.

The closest exact next gate is the positive-branch analogue: determine which
subquadratic-in-frequency endpoint classes can be eliminated while keeping
$r>0$. That would narrow dangerous-region correctors but would still not be
an A/B theorem. A constructive A/B route additionally needs a spacetime bound
for a named continuation norm.
