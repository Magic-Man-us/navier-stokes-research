# B159 Python design: exact sparse two-profile contact-defect gate

Status: proven

Scope: finite exact-Fourier all-state contact algebra only; no reachability, first-contact,
trajectory, endpoint, continuation, regularity, or Clay claim.

## 1. Goal and truth boundary

The executable asks a narrower question than the B158 reachable-contact program: does the
favorable logarithmic-contact defect inequality hold at every admissible smooth state? It does
not. The packet constructs two finite Fourier states for which the contact equation has a unique
branch `r>1` and the division-free defect is strictly negative.

The primary row is the requested translated/dilated two-profile state. A base-profile control is
also sealed. The control proves that mixing is not necessary to falsify the all-state inequality.
Neither row is asserted to lie on the trajectory from the prescribed B56 datum.

## 2. TDD boundary

The first importable public model contained only the schema version and the builder raised
`NotImplementedError`. The focused test produced the required RED result:

```text
1 failed in 0.10s
NotImplementedError: the B159 exact contact-defect replay is not implemented
```

The public builder now returns one strict, frozen, extra-forbidden Pydantic v2 certificate.
Instances are revalidated, JSON round trips are strict, and every mathematical ledger has a stable
digest.

## 3. Exact Fourier replay

The positive representatives of `W` are copied exactly from the sealed `positive_f` witness:

```text
(1,0,0): ((0,0),(-1,1),(-1,3))
(0,1,0): ((-1,-3),(0,0),(3,1))
(1,1,0): ((0,0),(0,0),(-1,-1))
(0,0,1): ((-3,3),(3,3),(0,0))
```

Hermitian conjugates are reconstructed. The module implements exact Gaussian-rational addition,
multiplication, conjugation, curl, convolution, Leray projection, and real enstrophy pairing.
Exact zero coefficients are pruned after aggregation and projection. Thus the mixture has 84
nonzero nonlinear modes rather than the 105 raw pair-sum modes.

The second component is

```text
(U_n W)_(n k) = n^-1 W_k,
(tau_m U_n W)_(n k) = i^(-n k dot m) (U_n W)_(n k),
n=2, m=(1,2,3),
v=(3/5)W+(4/5)tau_m U_2 W.
```

The fourth-root phases are exact. The executable checks `phase(-k)=conjugate(phase(k))`, mean
zero, Hermitian symmetry, and transversality.

## 4. Invariants and physical normalization

For a profile `v`, the exact coefficients are reconstructed from the complete fields:

```text
e  = (1/2)<v,v>_E
s  = <v,N(v)>_E
d  = <v,Lambda v>_E
q4 = <N,N>_E + <v,DN(v)[N]>_E
q3 = -2<N,Lambda v>_E - <v,DN(v)[Lambda v]+Lambda N>_E
q2 = <Lambda v,Lambda v>_E + <v,Lambda^2 v>_E.
```

With `rho=(2*pi)^(-3/2)`, viscosity one, and amplitude `c`, the physical identities are

```text
P   = rho*s*c-d,
E   = e*c^2,
E'  = c^2*P,
E'' = rho^2*q4*c^4 + rho*q3*c^3 + q2*c^2,
Q   = E*E''-2*(E')^2.
```

The factor `rho` occurs once per quadratic convolution. The sign in `q3` already contains the
viscous contribution. The production margin uses `-d`.

The primary row independently evaluates `F=N(u)-Lambda u` and
`DF(u)[F]=DN(u)[F]-Lambda F` through the production sparse-diagnostic engine. It checks

```text
E'' = ||curl F||^2 + <curl u,curl(DF(u)[F])>
```

against the polynomial route. This is sparse exact interval arithmetic, not an FFT.

## 5. Directed transcendental boundary

All stored endpoints are rational. The implementation uses Machin's identity
`pi=16 atan(1/5)-4 atan(1/239)` with 120 and 40 alternating-series terms and explicit remainders;
bisection for the square-root enclosure of `rho`; outward 192-bit dyadic rounding; power-of-two
logarithm range reduction; a 96-term positive atanh series with a geometric tail; and 128 monotone
bisection steps on `r>1`.

Root endpoints are accepted only when the directed lower residual is strictly negative and the
directed upper residual is strictly positive. Floating equality is never used.

## 6. General algebraic reduction

For any smooth finite-Fourier state with `E'>0`, set

```text
K = gamma*E^3/E' = gamma*e^3*c^4/P.
```

If `K>1`, the function `r/(1+log r)` is strictly increasing on `r>1`, starts at one, and tends to
infinity. Therefore there is a unique `r>1`; `E0=E/r` gives an admissible logarithmic contact
tuple. At contact the sign is the sign of

```text
(E')^2-(1+log r)*Q.
```

Consequently `Q>(E')^2` is sufficient for a strict negative defect. This root-independent route
is the primary sign proof. The root-dependent interval is retained as a cross-check and to
reconstruct `E0`.

For the primary row the executable also seals the rational gate

```text
1/16 < rho < 13/200,
Q-(E')^2 = 1600^4 F(rho),
F(1/16) = 769573298112/625 > 0.
```

## 7. Provenance, mutation, and nonclaims

The certificate locks the B158 theorem/review, critical-efficiency and material-curvature proofs,
exact witness/fixed-ray tests, and every local Python dependency loaded by a fresh import. The
owning module and both research records are locked from the focused test, avoiding a self-hash
cycle. An isolated interpreter recomputes the local import manifest.

Mutation tests use JSON boundaries, verify the unmodified baseline first, and attack profile
invariants, directed root signs, contact rows with a recomputed row digest, truth labels,
model-copy instance revalidation, and source bytes.

The positive conclusion is only an admissible all-state counterexample. Prescribed-data
reachability, falsification of the reachable-first-contact theorem, trajectory enclosure,
endpoint control, lifespan, uniqueness, continuation, global regularity, arbitrary-data
regularity, and every Clay claim remain unproved. The serialized epistemic flag is
`reachability_proved=false`; the certificate does not assert that reachability is impossible.
