# B160 reachable-contact action scout independent promotion review

Date: 2026-08-30

Status: `GO`

Scope: independent hostile review of the exact positive-production action
identity, canonical fixed-ray material jet, and bounded observational ETDRK2
scout. This review promotes the exact identities and exact launch calculation.
It does not promote the floating trajectory rows to theorem evidence.

## Final reviewed bytes

| Artifact | SHA-256 |
| --- | --- |
| [`src/ns_persistence/experiments/reachable_contact_action_scout.py`](../src/ns_persistence/experiments/reachable_contact_action_scout.py) | `ead77327c3fc5b6f547f98499a8298efa95e3217ff70cccc2df3502c5ab2f37f` |
| [`tests/test_b160_reachable_contact_action_scout.py`](../tests/test_b160_reachable_contact_action_scout.py) | `b0db3ccba02456edf0f2d4f0353368fd52c771cfb7d9d493363caac146f3d233` |
| [`research/b160-python-design.md`](b160-python-design.md) | `ae07a96e83cc0efb9d90d40ab98aeeb3508bb7fd9bce63a5637f64def79ec9d6` |
| [`research/b160-python-findings.md`](b160-python-findings.md) | `2f61bdd26c5734352784d824e8656bf3cff50d33caaf6f29a6b13711a6ec5ae1` |

The final aggregate digests are

```text
mathematical: 3bf17e8a8013fed749712fd99c035c16c516e4f843d25b5ef3b12959462fdd23
certificate:  a4a162f96eae218c71d2cb62a8d7908555780eb91dd8d96c86032ca7d116af69
action:       e6ce2c82df1a935e88b808b2804e01f56549819c5d49932f085861e1fdbc6410
launch:       2594a4ce6f33126e3ba032188bb3fa09f10174377055b5a0991892ab7ba7b60d
N=14 run:     bfdd488b51d8afc39fe5e08126f5c6ae207b9ab12df0ada2f2e337a7ff41b9b2
N=26 run:     f5fc3db3ae955de909109a08e3f01700ea161b39ce43a1b3351979f6b80152d6
```

## Review history

The initial reviewed packet was bound to

| Artifact | Initial SHA-256 |
| --- | --- |
| Module | `03a9630ff0969b376d01925b0866767f7f6a7699030d648999ad486d205401a3` |
| Test | `80a2ee55ec3c52d0801519b48066a6981a651a71d6486ea54db425c05a4c4e29` |
| Design | `90f4b6ea6aea141da3acc780757ea33d03d159edc6f0dfe29f4079c134b69d8c` |
| Findings | `0d99b41f7444415e2274e07a2b24c2010216cf34e0d8545ae4c8682e654c5e24` |

That generation was `NO-GO` for four concrete reasons.

1. A fresh one-thread reconstruction produced a different frozen `N=26`
   observational digest. Twelve decimal places in normalized scientific
   notation were finer than reproducible backend variation, and event-bracket
   endpoints were not canonicalized through the same path.
2. `CanonicalLaunchLedger.k_zero_pi_squared_coefficient` was populated with the
   expected pair `(454653,53217)`. Its validator compared against the same
   literal instead of deriving the value from the reconstructed material jet.
   The stated `K0` result was therefore self-certifying at that boundary.
3. `_build_run` stopped as soon as a sampled production became nonpositive,
   before retaining that endpoint. `production_zero_event_brackets` could not
   record the sign-change endpoint that the design said it recorded.
4. The findings said the numerical rows stayed on the first positive arc
   through `T=0.04`. Positive sampled values do not prove continuous positivity
   between accepted time levels.

The final packet repairs each defect.

- `_run_payload` uses seven digits after the decimal in normalized scientific
  notation for every floating scalar and every bracket endpoint. Independent
  default and one-thread processes reconstruct the same run digests.
- `_build_launch` now calculates
  `K0/pi^2=216*Ebar^3/Rbar`. `CanonicalLaunchLedger.reconstructs_launch`
  independently repeats that calculation. A coordinated `K0` mutation that
  refreshes the launch digest fails at this relation.
- `_record_production_sample` retains the first nonpositive endpoint before the
  positive-arc loop stops. Its focused test reconstructs the resulting bracket.
- The final findings state only that all 201 sampled states in each row had
  positive production and that no sampled production sign-change bracket was
  found. They explicitly decline continuous positivity between samples.

The final mutation suite also reconstructs a changed observational run digest,
temporarily admits that digest at the run owner, and then proves that the
independent top certificate digest rejects the coordinated change.

## Exact action theorem

Let `u` be a smooth periodic Navier-Stokes solution on an interval where

```text
E>0,                  R=E'>0,
sigma=log(E/E0),      q=(E*E''-2*R^2)/R^2,
K=gamma*E^3/(nu^3*R).
```

Because `d/dsigma=(E/R)d/dt`, direct differentiation gives

```text
d log R/d sigma=q+2,
d log K/d sigma=1-q.
```

For

```text
zeta=sigma-log(1+sigma)-log K,
I(sigma)=integral_0^sigma [q(s)-1/(1+s)] ds,
```

the exact trajectory identities are

```text
d zeta/d sigma=q-1/(1+sigma),
zeta(sigma)=I(sigma)-log K0.
```

Consequently a first upward contact on that same positive-production arc has

```text
I(sigma*)=log K0,
I(sigma)<log K0 for 0<=sigma<sigma*,
q(sigma*)>=1/(1+sigma*).
```

The final action ledger freezes these hypotheses and identities, checks an
independent exact rational sample, and binds the complete payload with the
action digest above. The criterion applies only within one verified
positive-production arc. It does not control a later positive arc after `R`
changes sign.

## Exact canonical material jet

Work on the side-`2*pi` cube with orthonormal Fourier factor
`rho=(2*pi)^(-3/2)` and repository sign

```text
N(u)=P_L[u cross curl(u)],       Lambda=-Delta.
```

The executable constructs all 18 signed Hermitian coefficients of the
canonical cubic field, applies the full projected convolution, and forms

```text
F=N(u)-nu*Lambda*u,
G=DN(u)[F]-nu*Lambda*F,
H=2*B(F,F)+DN(u)[G]-nu*Lambda*G.
```

The exact nonzero support census is

```text
N/F/G/H = 54/54/198/492.
```

The four serialized field digests are

```text
N: 75fc10596f178e9212672cd6f9ad8cf93e3b6af6e826db793e78a295f16364
F: 9548911d316d6a99acc417f88788bde1f89c984be5b12e65a29c70b0eeecf0bb
G: 3dc4116c90198bc16546d0d32a37a4d35bbf0ce29d358e2b3e44bb9d2c2a88e1
H: dce51de407597f7d02a52a5cd76d56cd5d0cfb923e83a67bf345ebc17120ff6b
```

After substituting

```text
a^2=(29-sqrt(73))/72,
b^2=(sqrt(73)-5)/144,
chi=rho*c/nu=4*d/(3*s),
```

the independent polynomial reduction gives

```text
Ebar      =(59+7sqrt(73))/2,
Rbar      =(226+26sqrt(73))/9,
Ebar''    =(40720+4784sqrt(73))/81,
Ebar'''   =-(28173736+3299336sqrt(73))/1215.
```

Therefore

```text
q(0)                 =(73+7sqrt(73))/6,
q_sigma(0)           =-(444751+51883sqrt(73))/360,
zeta_sigma(0)        =q(0)-1,
zeta_sigmasigma(0)   =q_sigma(0)+1,
K0                   =pi^2(454653+53217sqrt(73)).
```

The implemented identity

```text
q_sigma=E^2*E'''/R^3-(2*q+3)*(q+2)
```

is the direct sigma derivative of `q`. The reconstruction

```text
K0/pi^2=216*Ebar^3/Rbar
```

produces `(454653,53217)` exactly. The rational bounds `sqrt(73)>8` and
`pi^2>9` prove `K0>1`. No rounded radical participates in this exact path.

## Observational ETDRK2 rows

The floating scout loads Fourier-series coefficients `chi*v_k`, which matches
the repository FFT normalization. It uses the Cox-Matthews ETDRK2 formulas

```text
stage=exp(-h*Lambda)u+h*phi1(-h*Lambda)N(u),
next=stage+h*phi2(-h*Lambda)[N(stage)-N(u)].
```

Both small-argument phi recurrences and both direct exponential branches have
the correct `h` normalization. The input, nonlinear evaluations, stage, and
accepted state pass through the strict mask `3*abs(k_i)<N`. This is the
repository's alias-safe quadratic cutoff.

The bounded matrix is

```text
N in {14,26},       h=0.0002,
200 steps,          sampled T=0.04.
```

All 201 sampled states in both rows had `R>0`. Neither row produced a sampled
production sign-change bracket. Both rows bracketed

```text
q=1                  in [0.0200,0.0202],
q=1/(1+sigma)        in [0.0202,0.0204].
```

The recorded maxima are

```text
N=14: max zeta=-15.8565686054, max I=0.1533696177,
N=26: max zeta=-15.8565685998, max I=0.1533696233.
```

The required level is `log K0=16.009933...`, so the sampled action deficit is
about `15.85656`. The cross-grid maximum-action difference is about `5.6e-9`.
The trapezoidal action-identity defect is about `5.1e-6`, much larger than that
cross-grid difference. These rows are a bounded numerical scout, not a
trajectory enclosure or a sign theorem between sample times.

## Source, schema, mutation, and verification evidence

The final module rehashes 19 source artifacts. The source set contains the
canonical and autonomous proofs, the complete B159 predecessor packet, both
B160 research records, and every local Python dependency loaded by a fresh
import other than the B160 module itself. The test owns the final module and
the two research records without a recursive self-lock.

Strict Pydantic revalidation and frozen digests reject coordinated changes to

- the canonical material jet;
- the reconstructed `K0` coefficient;
- exact and observational payloads;
- theorem-effect truth flags;
- source locks and the fresh-import dependency census.

Verification on the final hash-bound packet produced

```text
focused pytest: 12 passed
Ruff:            All checks passed
strict mypy:     Success, no issues found in 2 source files
```

An additional independent exact replay reconstructed all four material
scalars, the `54/54/198/492` support census, all four field digests,
`q(0)`, `q_sigma(0)`, and `216*Ebar^3/Rbar` directly. The final source-lock
ledger also rehashed without drift.

## Final truth boundary

The final verdict is `GO` for the exact action identity, the exact first-contact
criterion on one positive-production arc, the exact canonical material jet,
and the bounded observational scout as observational evidence only.

The packet does not prove

- continuous positivity between sampled states;
- an action remainder bound or a trajectory tube;
- a reachable contact or exclusion of reachable contact;
- exclusion of later positive-production arcs;
- an endpoint, lifespan, or uniqueness theorem;
- continuation, global regularity, or arbitrary-data regularity;
- novelty or a solution of the Clay Millennium problem.

No such claim is needed for the promoted B160 boundary.
