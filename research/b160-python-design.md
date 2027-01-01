# B160 Python design: reachable-contact action scout

Status: proven

Scope: exact positive-production action identities and canonical launch material jet;
the ETDRK2 trajectory rows are observational evidence only.

## Exact boundary

On every smooth interval with `R=E'>0`, set

```text
sigma=log(E/E0),
q=(E E''-2R^2)/R^2,
K=gamma E^3/(nu^3 R),
zeta=sigma-log(1+sigma)-log K.
```

Direct differentiation gives

```text
d log R/d sigma=q+2,
d log K/d sigma=1-q,
d zeta/d sigma=q-1/(1+sigma).
```

Thus `I(sigma)=integral_0^sigma [q(s)-1/(1+s)] ds` satisfies
`zeta=I-log K0`. A first upward contact on that same positive-production arc is
equivalent to `I(sigma*)=log K0`, strict inequality before `sigma*`, and the
necessary endpoint slope `q(sigma*)>=1/(1+sigma*)`. This says nothing about a
later positive-production arc after `R` changes sign.

The bridge to the autonomous shape--ray variables is
`zeta=log(A/[C0(1+sigma)])`. The shape--ray kinetic identity controls a weighted
threshold factor, not the full action integrand, so it supplies no missing action
remainder bound.

## Exact canonical reconstruction

The executable builds the 18 signed Fourier coefficients of the canonical cubic
profile as formal polynomials in `a`, `b`, physical amplitude `c`, and the
orthonormal/Fourier-series factor `rho`. It directly applies the Leray-projected
bilinear convolution and reconstructs

```text
F=N(u)-nu Lambda u,
G=DN(u)[F]-nu Lambda F,
H=2B(F,F)+DN(u)[G]-nu Lambda G.
```

Zero pruning gives exact `N/F/G/H` support counts `54/54/198/492`. After
substitution of

```text
a^2=(29-sqrt(73))/72,
b^2=(sqrt(73)-5)/144,
chi=rho c/nu=4d/(3s),
```

every scalar jet reduces to `Q(sqrt(73))`. The executable independently obtains

```text
Ebar=(59+7sqrt(73))/2,
Rbar=(226+26sqrt(73))/9,
Ebar''=(40720+4784sqrt(73))/81,
Ebar'''=-(28173736+3299336sqrt(73))/1215,
q(0)=(73+7sqrt(73))/6,
q_sigma(0)=-(444751+51883sqrt(73))/360,
K0=pi^2(454653+53217sqrt(73)).
```

The last identity is reconstructed as
`K0/pi^2=216 Ebar^3/Rbar`; it is not injected as an independent constant. The
rational bounds `sqrt(73)>8` and `pi^2>9` prove `K0>1`.

The symbolic field serializer binds every formal coefficient, exponent, mode,
and support ledger. No rounded radical is used in this replay.

## Observational scout

The deterministic scout loads Fourier-series coefficients `chi*v_k`, not the
orthonormal coefficients `c*v_k`. It uses Cox--Matthews ETDRK2, a 25-term
cancellation-safe small-argument evaluation of both phi functions, and the
repository projection/nonlinear kernel. Projection and the strict mask
`3*abs(k_i)<N` are applied to the input, stage, and accepted state.

The bounded canonical matrix is deliberately small:

```text
N in {14,26}, dt=2e-4, 200 steps, T=0.04.
```

`N=14` is the smallest even row retaining the exact initial bandwidth-four jerk.
The run records brackets for `R=0`, `q=1`, and `q=1/(1+sigma)`, maximum `zeta`,
trapezoidal signed action, and its identity defect. This window captures the first
action turn but not the later observed `R=0` near `t=0.096`; it is not a substitute
for a future `N=14/26/38` and time-step refinement matrix.

Observational digests use seven digits after the decimal in normalized scientific
notation, including every event-bracket endpoint. This tolerance bucket is coarser
than the measured cross-process BLAS drift in the smallest action-identity error.
The top certificate digest binds the exact digest and those canonical run digests,
not unquantized backend-dependent floats. A nonpositive production endpoint is
recorded before the first-arc loop stops, so a future extended row can bind its
`R=0` crossing bracket.

## Truth boundary

Only the differential identities, action criterion, and exact launch jet are
theorem evidence. The floating rows have no theorem effect. The certificate does
not prove an action remainder bound, exclude reachable contact or later positive
arcs, enclose a trajectory, prove an endpoint/lifespan/uniqueness or continuation
result, establish global or arbitrary-data regularity, or solve the Clay problem.
