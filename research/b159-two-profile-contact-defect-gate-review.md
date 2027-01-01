# B159 exact two-profile contact-defect gate independent promotion review

Date: 2026-08-30

Status: `GO`

Scope: independent hostile review of the finite exact-Fourier all-state contact
packet. This review promotes only the algebraic contact counterexample proved by
the frozen bytes below. It does not promote reachability, a realized first
contact, a profile-boundary theorem, trajectory control, continuation,
regularity, or any Clay-problem claim.

## Final reviewed bytes

| Artifact | SHA-256 |
| --- | --- |
| [`src/ns_persistence/experiments/two_profile_contact_defect_gate.py`](../src/ns_persistence/experiments/two_profile_contact_defect_gate.py) | `9dc4712c76d5dfec47d63d9d1621f1f9c43ce2752d513ff920e7d83fb41fbce4` |
| [`tests/test_b159_two_profile_contact_defect_gate.py`](../tests/test_b159_two_profile_contact_defect_gate.py) | `7dde05eba1b696105be30806dc575b0b28f0ef36f55fee38f548f9819e1b5717` |
| [`research/b159-python-design.md`](b159-python-design.md) | `df4cc4fcfc9cab7cc6ac6f477cab623d0891b2d290a8c878d35368a305bdc17f` |
| [`research/b159-python-findings.md`](b159-python-findings.md) | `8b920007645abb0ee31bf584f951beed690fcc0962177b76a5849cf18d3f2092` |

The final aggregate mathematical digest is

```text
f63069a6fa107f4def410c1872afe5255251346fe49a5d53d7eb3197ab50a6f6
```

The independently checked subordinate digests are

```text
base profile:       bcf04c593db45143a63abb64a1ebcb040774935d08fd169252f2e2d393bef1c3
mixture profile:    9e8ed40df3de7d48ed8ff0ec91eff65866e410207b1b67f3e4d026cc3e63b089
transcendentals:    9137f00fc93a3f70e81a5703c0b5cca2123b016f58be97167846388cff05688e
primary row:        1f27cb3920615eb9715d62910bb9dfd7b70e9a5167d35f02003283a6e0e31ecb
base-control row:   7a9b44c169a6dd29c9abfaac1ffb1b6b7b6d6d2aee1bd3bb2af2925c1a5c4be9
source-lock ledger: a793c8b0200e859103003b062c3d8f5a5b2678abf4b8461e5d80e3fcf8405b09
```

## Review history

The first implementation was not promoted merely because its focused tests
passed. Independent review initially returned `REVISE` on its truth boundary.

The original schema field was

```text
reachable_from_prescribed_datum: false.
```

Read literally, this asserted that the state was not reachable, while the
research findings correctly said that reachability was unknown. The exact
finite-state calculation proves neither reachability nor nonreachability, so
the serialized claim was stronger than its evidence.

The final schema repairs the field to

```text
reachability_proved: false.
```

Both research records now say explicitly that reachability itself remains
unknown. The model, builder, strict mutation test, aggregate mathematical
digest, and packet source locks were refreshed together. A first post-repair
run exposed stale packet hashes and remained `REVISE`; after those locks were
updated to the four final hashes above, the complete focused gate passed.

## Independently reconstructed Fourier algebra

On the side-`2*pi` cube, use

```text
N(v)=P_L[v cross curl(v)],
<f,g>_E=sum_k |k|^2 conjugate(f_k) dot g_k.
```

The four displayed positive representatives of `W`, together with their
Hermitian partners, reconstruct eight signed modes. The exact Gaussian-rational
replay gives

```text
support(W)=8,
support(N(W))=24,

(e,s,d;q4,q3,q2)
 =(72,8,152;1600,-80,336),
```

where

```text
e  =(1/2)<v,v>_E,
s  =<v,N(v)>_E,
d  =<v,Lambda v>_E,
q4 =<N,N>_E+<v,DN(v)[N]>_E,
q3 =-2<N,Lambda v>_E-<v,DN(v)[Lambda v]+Lambda N>_E,
q2 =<Lambda v,Lambda v>_E+<v,Lambda^2 v>_E.
```

The half in `e` is essential: the complete signed-mode enstrophy inner product
is `144`. The other entries are complete signed-mode sums.

For

```text
(U_n W)_(n k)=n^-1 W_k,
(tau_m U_n W)_(n k)=i^(-n k dot m)(U_n W)_(n k),
n=2,
m=(1,2,3),
v=(3/5)W+(4/5)tau_m U_2 W,
```

the four high-mode phases are `-1,+1,-1,-1`. Hermitian symmetry,
mean-zero structure, and transversality are preserved. Complete aggregation and
Leray projection give

```text
support(v)=16,
support(N(v))=84,

(e,s,d;q4,q3,q2)
 =(72,728/125,11096/25;
   5349056/3125,-4528/25,17808/5).
```

The 84 modes are the nonzero projected nonlinear support. The independent
material replay retains all 105 generated residual support sites before exact
zero pruning and then 361 linearized sites. Its ordered-pair counts are `256`
and `3360`; those counts are consistent with the two different support
conventions and do not conflict with the 84-mode nonlinear census.

## Physical normalization and two material paths

Let

```text
V=(2*pi)^3,
rho=V^(-1/2)=(2*pi)^(-3/2),
u_hat(k)=rho*c*v_hat(k).
```

Equivalently, the sparse diagnostic engine stores the unitary coefficients
`c*v_hat(k)` and inserts `rho` once in each quadratic convolution. Both
conventions give, at viscosity one,

```text
P   =rho*s*c-d,
E   =e*c^2,
E'  =c^2*P,
E'' =rho^2*q4*c^4+rho*q3*c^3+q2*c^2,
Q   =E*E''-2*(E')^2.
```

There is no missing torus-volume factor, Hermitian factor, factor of two,
viscous sign, or Leray sign.

The first material path expands `E''` through the exact `q4,q3,q2`
coefficients. The second constructs the complete physical vector field

```text
F=N(u)-Lambda u,
DF(u)[F]=DN(u)[F]-Lambda F
```

and evaluates

```text
E''=||curl F||^2+<curl u,curl DF(u)[F]>.
```

The resulting directed interval contains the polynomial interval. Its relative
width is approximately `2.34e-46`, so the containment is a sharp independent
cross-check rather than a vacuous enclosure.

## Exact contact theorem promoted by B159

For any smooth state with `E'>0`, put

```text
K=gamma*E^3/E',
gamma=27/(8*pi^4).
```

Choosing `E0=E/r`, the logarithmic contact equation reduces exactly to

```text
r/(1+log r)=K.
```

The function on the left equals one at `r=1`, is strictly increasing for
`r>1`, and tends to infinity. Therefore `K>1` gives a unique `r>1` and one
algebraically admissible contact value `E0=E/r`.

At contact,

```text
G=C0*(E')^2-A*Q
 =C0*[(E')^2-(1+log r)Q].
```

Since `C0>0`, the root-independent condition

```text
Q>(E')^2
```

implies `G<0` strictly.

For the primary row at `c=1600`, elementary rational bounds on `pi` give

```text
1/16<rho<13/200,
3464/25<P<20232/125.
```

Moreover,

```text
Q-(E')^2=1600^4 F(rho),

F(x)
 =7880991571968*x^2/25
  +493780992*x/125
  -209091648/625.
```

Here `F'(x)>0` for `x>0` and

```text
F(1/16)=769573298112/625>0.
```

Thus the primary row has positive production, `K>1`, a unique directed root,
and the exact strict margin

```text
Q-(E')^2
 >8069560906410885120000.
```

The directed root and logarithm enclosures yield the diagnostic central values

```text
K       =5.7335177469884899e14...,
r       =2.2152434147323912e16...,
log(r)  =37.636723779148325...,
E0      =8.32053032069464e-9...,
defect  =-3.2178080424278443e23... .
```

The theorem does not depend on those decimal displays: the rational root
residuals have strict opposite signs, and the root-independent polynomial
margin already proves the negative defect.

The unmixed base row at `c=400` independently has

```text
48<P<56,

Q-(E')^2
 =400^4(18401280000*rho^2+614400*rho-45120)
 >1839955968000000000.
```

It therefore also has `K>1`, a unique `r>1`, and strict negative contact
defect. Mixing is not necessary for the all-state counterexample.

The exact promoted result is consequently:

> The favorable logarithmic-contact defect inequality is false on the class of
> all admissible smooth instantaneous states. Both the sealed base state and
> the sealed finite translated/dilated mixture give algebraically admissible
> contact tuples with strictly negative defect.

## Directed, provenance, and mutation verification

The transcendental ledger uses exact rational endpoints throughout:

- Machin's formula with alternating-series remainders for `pi`;
- rational square-root bisection and 192-bit outward dyadic rounding for `rho`;
- directed reconstruction of `gamma`;
- power-of-two logarithm reduction with a positive atanh series and explicit
  geometric tail;
- 128 monotone bisection steps for the contact root;
- strict lower-negative and upper-positive endpoint residual gates.

The module validates all upstream source locks before replay. A fresh isolated
interpreter enumerates the complete local `ns_persistence` import closure, and
every dependency other than the owning B159 module is present in the module's
source-lock ledger. The test locks the owning module and both research records
without introducing a recursive self-hash.

Strict JSON round trips and Pydantic instance revalidation were challenged with
coordinated mutations. The final packet rejects changed profile invariants,
root-residual signs, truth flags, and a changed defect even when the attacker
recomputes the row and outer aggregate digests. Source-byte and import-manifest
mutations also fail closed.

Final commands and results:

```text
UV_CACHE_DIR=/tmp/uv-b159-review uv run pytest -q \
  tests/test_b159_two_profile_contact_defect_gate.py

10 passed in 5.50s

UV_CACHE_DIR=/tmp/uv-b159-review uv run ruff check \
  src/ns_persistence/experiments/two_profile_contact_defect_gate.py \
  tests/test_b159_two_profile_contact_defect_gate.py

All checks passed!

UV_CACHE_DIR=/tmp/uv-b159-review uv run mypy --strict \
  src/ns_persistence/experiments/two_profile_contact_defect_gate.py \
  tests/test_b159_two_profile_contact_defect_gate.py

Success: no issues found in 2 source files

UV_CACHE_DIR=/tmp/uv-b159-review uv run ruff format --check \
  src/ns_persistence/experiments/two_profile_contact_defect_gate.py \
  tests/test_b159_two_profile_contact_defect_gate.py

2 files already formatted
```

No physical Fourier grid, trajectory, or time integration was run as part of
this review.

## Precise nonclaims

The choice `E0=E/r` is an algebraic contact construction. It does not show that
`E0` is the initial enstrophy of a Navier--Stokes solution that later reaches
the constructed state. A realized first contact would additionally require a
solution history, arrival at the state, and exclusion of all earlier crossings.

Accordingly, B159 does not prove or disprove reachability from B56 or any other
prescribed datum. The final serialized statement `reachability_proved=false` is
epistemic: reachability remains unknown.

The `n=2` mixture is a finite two-scale trigonometric sample. It is not a
translation-to-infinity or relative-scale-to-infinity limit, does not execute
the B158 profile-boundary passage, and does not falsify an atlas theorem
restricted to realized first contacts.

No trajectory tube, endpoint estimate, lifespan, uniqueness, continuation,
blowup, global regularity, arbitrary-data regularity, novelty, or Clay-problem
result follows. Subject to exactly these boundaries, the final promotion
verdict is `GO`.
