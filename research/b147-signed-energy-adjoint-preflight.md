# B147 signed energy-adjoint preflight

Date: 2026-08-30
Status: restricted-witness obstruction proved; richer dual required

## Why a new lens is necessary

B146 proves a dynamic endpoint radius

```text
|u_k0(T4)|<76692557/125,
k0=(-338,1690,0),
```

and transversality gives the strict rational component cap

```text
|u_k0,x(T4)|<150406478727049/250000000
             =601625.914908196.
```

Endpoint energy geometry is exhausted. In `k0`'s transverse plane,
`v_y=v_x/5`, so the exact support value is

```text
sup |v_x|=(5/sqrt(26))(76692557/125)
          =601625.9149081952697933....
```

For every positive epsilon, the Hermitian field supported at `+/-k0` with

```text
v_x=-i(5/sqrt(26))(C-epsilon),
v_y=v_x/5,
v_z=0
```

approaches the adverse signed endpoint while preserving reality, mean zero,
transversality, and the B146 coefficient constraint. The B146 rational grid
cap is only about `7.302e-10` above this support optimum. No material
improvement can come from another endpoint projection of the same energy
disk. This is a no-go for deductions from those endpoint facts, not a claim
that every point in the ball is dynamically reachable.

## A time-resolved convex dual

Work on the full real Hermitian mean-zero transverse Fourier space. Write

```text
u_t=-Lambda u+Q(u,u),
E(u)=||u||_2^2,
D(u)=<u,Lambda u>,
E'+2D<=0.
```

Let `ell(u)=-Im u_k0,x`. The transverse Riesz vector is

```text
zeta=P_k0 e_x=(25/26,5/26,0).
```

The Hermitian terminal covector

```text
Psi_k0 =-(i/2)zeta,
Psi_-k0=+(i/2)zeta
```

obeys `<Psi,u>=ell(u)` under the full Fourier pairing. Put

```text
lambda=|k0|^2=2970344,
Phi(t)=exp[-lambda(T4-t)]Psi.
```

Since `Phi_t=Lambda Phi`, the fixed-coefficient weak equation gives

```text
d/dt <Phi,u>
 =q(t)b_Psi(u,u),
q(t)=exp[-lambda(T4-t)],
b_Psi(v,v)=<Psi,Q(v,v)>.
```

Choose a nonnegative scalar multiplier `alpha(t)` and define

```text
F(t)=<Phi(t),u(t)>+alpha(t)E(t).
```

The Leray energy inequality implies distributionally

```text
F'
 <=q b_Psi(u,u)+alpha' E-2 alpha D.                   (1)
```

In reverse time `s=T4-t`, write `beta(s)=alpha(T4-s)`. Define the exact
Rayleigh envelope

```text
Lambda_*(q,beta)
 =sup_(v nonzero)
   [q b_Psi(v,v)-2 beta D(v)]/E(v).                   (2)
```

If an outward scalar comparison satisfies

```text
beta(0)>=0,
beta'(s)>=Lambda_*(exp(-lambda s),beta(s)),            (3)
```

then (1) is nonpositive along every Leray--Hopf solution. The launch has no
`+/-k0` coefficient, so `<Phi(0),U0>=0`, and

```text
-Im u_k0,x(T4)<=beta(T4)S,                             (4)
S=||U0||_2^2.
```

This is the first live B147 theorem template. It uses time history and phase,
applies at energy-solution scope, and reduces the desired signed statement to
an operator envelope rather than a trajectory enclosure.

## Strict improvement gate

Let

```text
X_*=150406478727049/250000000.
```

B147 advances beyond B146 only if exact arithmetic proves

```text
rho=beta(T4)S<X_*.                                    (5)
```

Then the validated B145 prefix interval gives

```text
Im h2_x(T4)>-rho-(Im p_x)_upper,
Im h2_y(T4)>(1/5)[-rho-(Im p_x)_upper],
```

strictly improving B146 after inserting rational slack. A floating SDP value,
an approximate eigenvalue, or a non-strict comparison does not pass (5).

## Exact finite/infinite split

The quadratic form `b_Psi` couples only pairs whose modes sum to `+k0` or
`-k0`, but those pairs range over the entire integer lattice. B147 must not
restrict to the B56 Gamma lattice: invariance of that support for every
potentially nonunique Leray--Hopf solution is not available.

Use a pair-closed complexified relaxation.

1. For every unordered pair `{p,k0-p}`, construct exact rational
   divergence-free fiber bases.
2. Reconstruct its real quadratic block from the same exact bilinear map used
   by B144.
3. Enlarge Hermitian pair variables to independent complex variables only for
   the upper envelope. This is outward and produces a direct sum of small
   blocks, but it cannot be reused as a lower obstruction witness.
4. Retain exactly every pair for which either input rate is below a declared
   cutoff `R^2`.
5. On the complement, both rates exceed `R^2`; prove an exact coefficient
   ceiling `cbar_Psi` and use

   ```text
   q b_tail(v,v)-2 beta D_tail(v)
    <=[q cbar_Psi-2 beta R^2]E_tail(v).                (6)
   ```

This directly owns distant high-high-to-low return. No finite propagation or
word-delay claim is used.

For rational reverse-time slabs, replace the exponential by the exact outward
bound

```text
exp(-lambda s)<=1/(1+lambda s).
```

On each slab certify a rational slope `m_j` through an exact finite-block LDL
or Schur test and the scalar tail inequality from (6), then update beta by
exact Euler integration with the outward slope.

## First falsifiable stop gate

Before constructing a large core, enumerate only interaction pairs with
`|p|^2<=4` and partner `k0-p`. A lower obstruction must retain the genuine
Hermitian quartet at `+/-p,+/-(k0-p)`. Let `beta_witness` be any exact lower
comparison forced by one or more such physical fields. Every certificate
enforcing the universal full-state Rayleigh envelope (3) must dominate it.
Therefore

```text
if beta_witness(T4)S>=X_*:
    RestrictedWitnessObstruction
```

is a theorem-level no-go for the fixed backward-heat target covector plus
scalar-total-energy universal comparison. If every tested witness stays below `X_*`,
B147 proceeds to the full finite/tail upper certificate. Failure there
classifies only the declared complexified split and cutoff.

The stop gate fired. The single physical witness

```text
p=(0,0,1),
k0-p=(-338,1690,-1),
a=(-338,1690,0),
b=(1690,338,0)
```

gives

```text
Lambda_*(q,beta)>=(845/2)q-2970346 beta.
```

A second field supported at `+/-(0,0,1)` gives
`Lambda_*>=-2 beta`. Exact comparison proves

```text
beta(T4)>77660404629864384627
         /3275903770113872717000000,
beta(T4)S>17872450.66338059...>X_*.
```

Thus no large finite upper envelope is needed for this ansatz. The next route
must add time-dependent modes, a matrix- or mode-weighted energy, more moments,
or proved reachability information.

## Packet contract

The implementation owns

- the terminal Riesz identity, including the Hermitian factor `1/2`;
- the endpoint-only support-optimality theorem;
- exact selected-pair equality against direct bilinear evaluation;
- all 32 declared low-mode shell counts and the physical restricted witness;
- an outcome discriminator fixed to `RestrictedWitnessObstruction` for this
  sealed v1 certificate; the unattempted `FullEnvelopeFailure` and
  `SignedSupportImprovement` branches are not manufactured;
- source locks to B145 and B146; and
- a fail-closed truth ledger.

The emitted outcome is `RestrictedWitnessObstruction`. No outcome may promote
B106 entry, strong existence, uniqueness,
continuation, global regularity, arbitrary-data regularity, or a Clay
solution. The unconditional advances available before any large computation
are the endpoint-only no-go and the energy-adjoint comparison lemma.
