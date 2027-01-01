# Fixed-bank and parabolic-persistence frontier

## Exact scope

This note turns B29's statewise adaptive-cutoff identity into a conditional interval statement
without differentiating a moving projector. The fixed-bank identities, selector theorem,
record-high stopping construction, finite-switch compensation, cross-scale identity, and smooth
moving-filter correction below are exact. They do **not** produce the centered-rate record that
the interval theorem assumes. The parabolic reverse-Holder estimate in the final section remains
proposed. The smooth-filter direction that was proposed at the B30 checkpoint is resolved
spatially by B31--B32, as recorded in the later cross-reference.

Work on the same fixed periodic three-torus and with the same Fourier normalization as B28--B29.
At every state in the positive-stretching chart, let

```text
||A^(1/2)v||_2=1,             D=||Av||_2^2,
S=(A^(1/2)v,A^(1/2)N(v))_2>0,
sigma=S/D^(3/4),              z=y+3>0.
```

Write `u=c_phys v`. The exact B29 amplitude factorization is

```text
c_phys=nu D^(1/4)z/(3 sigma).                                (1)
```

All time derivatives below are along a smooth normalized shape path unless explicitly stated
only almost everywhere. No weak chain rule, Galerkin-stable selector, continuation theorem, or
global regularity theorem is asserted.

## A countably infinite fixed dyadic bank

Fix `q_0>0` and the countably infinite bank

```text
q_j=q_0 2^j,                    j in N_0.                     (2)
```

For every `j`, keep `P_(q_j)` fixed while differentiating and set

```text
K_j=(1/2)||P_(q_j)v||_2^2,
L_j=||A^(1/2)P_(q_j)v||_2^2,
Phi_j=(P_(q_j)v,P_(q_j)N(v))_2,

Gamma_j=D(2K_j-Phi_j/S),
R_j=2DK_j-L_j-(K_j)_theta|_(q_j frozen).                    (3)
```

B28's finite kinetic identity gives, separately in every fixed coordinate,

```text
(K_j)_theta|_(q_j frozen)
 =-L_j+2DK_j-(Dz/3)(2K_j-Phi_j/S),

boxed:
R_j=(z/3)Gamma_j.                                            (4)
```

The countability in (2) matters. If all fixed-coordinate derivatives exist almost everywhere,
their exceptional null sets have a common full-measure complement. On that complement every
quantity in (3)--(4) may be evaluated before any coordinate is selected.

### Exact cross-scale identity

For every pair `j,k` evaluated at the same state and with the same `z`, (4) implies

```text
boxed:
R_j Gamma_k=R_k Gamma_j.                                    (5)
```

This cross-multiplied form remains meaningful when one or both `Gamma` values vanish. A ratio
`R_j/Gamma_j=z/3` may be taken only after a nonzero lower bound for `Gamma_j` has been proved.

## Selection occurs after differentiation

Fix `eta>=1`. At a state with finite `D`, define

```text
m(D)=min {j in N_0: q_j>=eta D^(1/2)}.                       (6)
```

The minimum exists because the bank is unbounded. The object used below is

`(K_(m(D)))_theta|_(q_(m(D)) frozen)`: first calculate the derivative in every fixed coordinate,
then read coordinate `m(D)`. It is **not** the derivative of the composite function

```text
theta |-> K_(m(D(theta)))(v(theta)).                         (7)
```

For a locally finite step selector with switches `theta_l`, direct distributional differentiation
instead gives

```text
d/dtheta K_(m(theta))(v(theta))
 =[(K_(m(theta)))_theta|_(q frozen)] dtheta
  +sum_l [K_(m_l^+)(v(theta_l))-K_(m_l^-)(v(theta_l))]
           delta_(theta_l).                                 (8)
```

The atoms in (8) can be nonzero even when both selected fixed-coordinate derivatives vanish. For
example, a frozen field with kinetic energies `1` and `5/4` in two nested cutoffs has zero frozen
rate in both coordinates but a `1/4` atom when the selector switches upward. Thus omitting (8) is
an exact calculus error, not a small approximation.

The minimal selector (6) may also chatter. With `q_j=2^j`, `eta=1`, and `D` alternating across
`16`, for example `15,17,15,17`, the selected indices are `2,3,2,3`. The stopping construction
below replaces this noncausal-looking repeated switching by upward record-high epochs.

## Conditional fixed-bank interval theorem

Retain the B29 constants `C_A`, `C_B`, and `C_6`, and assume almost everywhere on an interval `I`

```text
sigma=S/D^(3/4)>=sigma_0>0.                                 (9)
```

Define

```text
gamma_eta
 :=1-eta^(-2)
   -[2C_A eta^(-3)
     +4(C_B+C_6^(3/2))eta^(-7/2)]/sigma_0.                  (10)
```

Choose `eta` so that `gamma_eta>0`. Because the selected fixed cutoff in (6) satisfies
`q_(m(D))>=eta D^(1/2)`, B29's bounded-`D` flux calculation applies at that state and gives

```text
Gamma_(m(D))>=gamma_eta.                                    (11)
```

Assume the **pointwise record hypothesis**

```text
ess sup_(theta in I)
 D(theta)^(1/4)|R_(m(D(theta)))(theta)| <=R_0.               (12)
```

Equations (1), (4), and (9)--(12) give the conditional almost-everywhere interval conclusion

```text
boxed:
ess sup_(theta in I)c_phys(theta)
 <=nu R_0/(sigma_0 gamma_eta).                              (13)
```

This theorem does not construct or estimate the record in (12). It says only that a uniform
record for the already-differentiated fixed bank is sufficient. If `D` is measurable and every
`R_j` is measurable on their common full-measure domain, then `m(D)` and the selected record are
measurable because the bank is countable.

A finite bank ending at `q_M` can satisfy (6) throughout `I` only if

```text
D<=q_M^2/eta^2.                                              (14)
```

This is a `D` ceiling. B29 already proves from energy that

```text
c_phys^2<=2D K_phys(0),                                     (15)
```

so replacing the infinite bank by a uniformly eligible finite one makes the new observation
redundant for amplitude control.

## Causal upward record-high epochs

Let `I=[theta_0,Theta)` and assume `D:I->(0,infinity)` is continuous. Put

```text
d_j=2^j D(theta_0),
tau_j=inf {theta in I: D(theta)>=d_j},                       (16)
```

with `tau_0=theta_0` and the infimum set to `Theta` when the level is never reached. Continuity
gives `D(tau_j)=d_j` at every attained positive-index threshold. The nonempty half-open epochs

```text
E_j=[tau_j,tau_(j+1))                                       (17)
```

satisfy

```text
D(theta)<d_(j+1)                    for theta in E_j.        (18)
```

Choose the fixed starting offset

```text
a=min {n in N_0:q_n>=eta [2D(theta_0)]^(1/2)},              (19)
```

and use cutoff `q_(a+j)` on epoch `E_j`. Then

```text
q_(a+j)^2
 =q_a^2 4^j
 >=2 eta^2 D(theta_0)4^j
 >=eta^2 2^(j+1)D(theta_0)
 =eta^2 d_(j+1)
 >eta^2 D(theta),                                           (20)
```

so the frozen cutoff remains B29-eligible throughout the whole epoch. The construction is causal:
it switches only when `D` attains a new factor-two record and never switches downward when `D`
drops or oscillates. It need not coincide with the minimal statewise selector (6), and generally
over-resolves at later epochs.

On every compact subinterval `[theta_0,T]` with `T<Theta`, continuity bounds `D`; hence only
finitely many levels in (16) can be reached there. Switches are therefore locally finite.
Infinitely many switches can accumulate at `Theta` only if `D` is unbounded as the terminal time
is approached.

If (9) holds and the epochwise record satisfies

```text
D^(1/4)|R_(a+j)|<=R_0              almost everywhere on E_j (21)
```

with the same `R_0` for every nonempty epoch, then (13) holds almost everywhere on `I`. This is
again conditional record consumption, not record production.

## Exact compensation for finitely many switches

Consider a compact interval containing finitely many stopping switches. Write `Q_j=q_(a+j)` and
define the raw stitched kinetic quantity

```text
K^st(theta)=K_(Q_j)(theta)             for theta in E_j.     (22)
```

At an attained switch `tau_j`, `j>=1`, nested orthogonal projectors give

```text
Delta_j
 :=K_(Q_j)(tau_j)-K_(Q_(j-1))(tau_j)
  =(1/2)||(P_(Q_j)-P_(Q_(j-1)))v(tau_j)||_2^2>=0.           (23)
```

Let `C_j=sum_(l=1)^j Delta_l`, with `C_0=0`, and compensate the stitched quantity by

```text
Khat(theta)=K^st(theta)-C_j               on E_j.            (24)
```

The right value at `tau_j` is

```text
K_(Q_j)(tau_j)-C_(j-1)-Delta_j
 =K_(Q_(j-1))(tau_j)-C_(j-1),                              (25)
```

which is its left limit. Thus `Khat` is continuous and its distributional derivative has no
switching atoms. Almost everywhere on `E_j`,

```text
Khat_theta=(K_(Q_j))_theta|_(Q_j frozen).                   (26)
```

Define the other stitched quantities using the raw active coordinate,

```text
L^st=L_(Q_j),
Phi^st=Phi_(Q_j),
Gamma^st=D(2K^st-Phi^st/S),

R^st=2D K^st-L^st-Khat_theta.                               (27)
```

Then (4) and (26) give

```text
boxed:
R^st=(z/3)Gamma^st                 almost everywhere.       (28)
```

The raw `K^st=Khat+C_j`, not `Khat`, must appear in `2DK^st`. Replacing it by `Khat` would insert
the false extra term `-2DC_j` into (28).

For locally finite switches, (24)--(28) apply on every compact preterminal interval. Extending
`Khat` to an accumulation time additionally requires convergence of `sum_j Delta_j` and suitable
traces of the active coordinates. Neither follows from the present energy bound because the
annular energies in (23) are sampled at different times.

## Exact correction for a moving smooth filter

Let `M_q=m(A^(1/2)/q)` be a real bounded self-adjoint spectral multiplier and assume that positive
`q |-> M_q` is `C^1` in operator norm. Let

```text
K_q^m(v)=(1/2)||M_qv||_2^2.                                 (29)
```

For a `C^1` path `v(theta)` and positive `C^1` cutoff `q(theta)`, the Hilbert-space chain rule is

```text
d/dtheta K_(q(theta))^m(v(theta))
 =[(K_q^m)_theta|_(q frozen)]_(q=q(theta))
  +(log q)_theta
    (M_qv,partial_(log q)M_qv)_2.                           (30)
```

The second term is exact and is generally nonzero. The history-corrected scalar

```text
Kcorr(theta)
 :=K_(q(theta))^m(v(theta))
   -integral_(theta_0)^theta
      (log q)_s(M_qv,partial_(log q)M_qv)_2 ds              (31)
```

has the frozen derivative whenever the integral is defined. For the formal choice
`q=eta D^(1/2)`, however,

```text
(log q)_theta=D_theta/(2D),                                 (32)
```

which is not controlled by the present weak-safe quantities. Formula (31) relocates the moving
filter term into an explicit history record; it does not estimate it or justify it for weak
solutions.

## Proposed only: the missing persistence lemma

The fixed-bank theorem removes the moving-projector calculus problem. The first unproved analytic
step is a Galerkin-uniform, weak-safe persistence estimate for the centered frozen rate. The
natural window is set by the active cutoff, not merely by the instantaneous value of `D`. A
candidate reverse-Holder statement is

```text
J_q:=D^(1/4)R_q,

|J_q(theta_*)|^2
 <=C q^2 integral_(theta_*-c q^(-2))^(theta_*+c q^(-2))
              |J_q(s)|^2 ds.                               (P1)
```

This is **proposed, not proved**. It must be uniform in the bank index and Galerkin resolution and
must use a window on which the frozen cutoff remains eligible:

```text
D(s)<=(q/eta)^2.                                            (P2)
```

The record-high epochs guarantee (P2) inside each epoch, but a window centered too near an epoch
endpoint crosses a switch. A valid lemma must therefore be one-sided there, restart cleanly, or
include controlled endpoint data. B27 currently supplies an `L^2` history for a different
low-pass covector; it does not prove (P1) for `R_q`. A bare temporal `L^2` bound cannot exclude
arbitrarily narrow positive spikes.

At the B30 checkpoint, a second possible direction was that a fixed smooth dyadic multiplier might
cancel the sharp projector's bounded-`D`, order-`q^(-3)` flux term. B31 subsequently proved the
family-specific cancellation, and the [B32 commutator theorem](smooth-flat-top-flux-commutator-frontier.md)
proves the universal order-`q^(-7/2)` bound for fixed flat-top `W^(1,infinity)` profiles. That
spatial improvement does not prove (P1) or supply the centered-rate record.

Finally, neither proposal repairs the weak-solution boundary automatically. For a Leray--Hopf
representative, `D=||Av||_2^2` may be infinite or unavailable at relevant times, the bank selector
and records may fail to stabilize under Galerkin approximation, and the positive-stretching chart
ends when `S<=0`. These remain explicit prerequisites rather than hidden conclusions.
