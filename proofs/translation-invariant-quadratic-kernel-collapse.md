# Translation symmetry collapses fixed quadratic kernels to Fourier multipliers

## Exact scope

Breakthrough 26 left a positive-semidefinite off-diagonal kernel as one possible replacement for
the defeated monotone shell envelope. This note imposes a condition that any scalar observable on
the translation quotient must satisfy: translating the underlying field cannot change its value.
That condition removes every fixed coupling between distinct Fourier modes, and therefore every
fixed cross-shell coupling, before any Navier--Stokes dynamics is used.

The surviving fixed quadratic forms are positive-semidefinite matrix-valued Fourier multipliers.
Proper-rotation isotropy permits different weights on the two helicities; adding reflection
symmetry collapses those weights to one scalar shell profile. Consequently the genuinely new
fixed-kernel frontier is anisotropic or parity-sensitive. A state-dependent equivariant kernel,
a weighted moving projector, or a history operator is not covered.

This is a symmetry classification, not a derivative-sign theorem. It proves no persistence,
continuation, blowup, or regularity statement and does not solve the Clay Millennium problem.

## Translation-invariant quadratic forms

Let `H` be the real Hilbert space of mean-zero divergence-free vector fields on the three-torus,
complexified when taking Fourier coefficients. Write

```text
(T_a r)^hat(k)=exp(i k dot a) rhat(k).                   (1)
```

Let `K_D` be a fixed bounded self-adjoint operator at a fixed value of the scalar parameter `D`,
and define

```text
F_D(r)=(r,K_D r)_E.                                     (2)
```

Assume that `F_D(T_a r)=F_D(r)` for every real field `r` and every torus translation `a`.
Polarization of the real quadratic form gives

```text
T_a^* K_D T_a=K_D.                                      (3)
```

After complexification, let `K_D(k,l):l^perp->k^perp` denote a Fourier matrix block. Equation
(3) says

```text
exp(i(l-k) dot a) K_D(k,l)=K_D(k,l)                    (4)
```

for every `a`. If `k!=l`, choose a coordinate `j` for which `k_j!=l_j` and vary only `a_j`.
The character in (4) is not identically one, so

```text
K_D(k,l)=0,                     k!=l.                   (5)
```

Thus every translation-invariant fixed quadratic form is a Fourier multiplier:

```text
F_D(r)=sum_(k!=0) |k|^2 <rhat(k),K_D(k)rhat(k)>.
                                                               (6)
```

Reality, self-adjointness, and positivity are exactly

```text
K_D(-k)=overline(K_D(k)),
K_D(k)=K_D(k)^*,
K_D(k)>=0 on k^perp.                                    (7)
```

The same conclusion follows infinitesimally. The three translation generators are diagonal with
entries `i k_j`; the `(k,l)` block of their commutator with `K_D` is
`i(k_j-l_j)K_D(k,l)`. Commutation with all three generators forces (5) by integer arithmetic.

In particular, a fixed matrix entry coupling different squared radii is incompatible with the
translation quotient. Positive semidefiniteness does not repair that incompatibility: even the
rank-one positive matrix on two distinct characters fails (3).

## Rotation, helicity, and reflection

Suppose in addition that the multiplier is the restriction of a Euclidean rotation-equivariant
symbol depending only on `k` and `D`. On the complex transverse plane `k^perp`, the two canonical
rotation-equivariant Hermitian operators are

```text
P_k=identity on k^perp,
J_k=i(k cross)/|k|.                                     (8)
```

Here `J_k` has eigenvalues `+1` and `-1` on the two helical lines. The commutant of the rotations
fixing `k` is therefore

```text
K_D(k)=a(|k|,D)P_k+b(|k|,D)J_k.                         (9)
```

Its helical eigenvalues are `a+b` and `a-b`, so

```text
K_D(k)>=0                    iff                    a>=|b|. (10)
```

The `J_k` term is parity odd: an orientation-reversing orthogonal map conjugates it with the
opposite sign. Reflection equivariance therefore forces `b=0`. If the remaining radial symbol is
also scale-critical in the strong form that it depends on frequency and `D` only through their
dimensionless ratio, then

```text
K_D(k)=psi(|k|^2/D)P_k.                                 (11)
```

Equation (11) is precisely the scalar shell-multiplier class used in Breakthrough 26. Positivity
gives `psi>=0`; monotonicity is an additional coercivity choice, not a consequence of symmetry.
The B26 common-fiber obstruction applies when `psi>0` and `psi'>=0`.

On the cubic torus, invariance under the finite lattice rotation group alone is weaker than the
Euclidean-symbol hypothesis above: a generic lattice orbit can retain polarization anisotropy.
The proof does not silently replace the lattice group by the full rotation group.

## Consequence for the next search

There are now four distinct cases rather than one undifferentiated off-diagonal ansatz:

1. A fixed cross-mode or cross-shell quadratic kernel is excluded by translation symmetry.
2. A fixed parity-even Euclidean-isotropic kernel is a scalar shell multiplier; its positive
   nondecreasing subclass is excluded by the B26 common-fiber theorem.
3. Fixed anisotropic or helicity-sensitive Fourier multipliers remain open and can be searched
   independently at each mode orbit, subject to positive-semidefinite block constraints.
4. State-dependent equivariant kernels, weighted projectors, and history/adjoint operators remain
   open because their material derivatives contain new terms not present in (6).

The next finite semidefinite search should therefore use per-mode polarization or helical blocks,
not cross-mode entries. Any proposed cross-mode matrix must first provide an equivariant
state-dependence law; otherwise its value depends on the arbitrary spatial origin.

