# Pressure-Hessian maximum-strain discriminator research record

## Result

This checkpoint freezes the exact local algebra needed by a true-pressure
maximum-strain gate. With `A_ij=partial_j u_i`, the pressure Poisson equation
is `Delta p=2Q`, where `Q=-tr(A^2)/2`. The machine packet reconstructs the
deviatoric pressure Hessian, both material invariants, restricted-Euler
cancellation, and the complete strain source on a rational finite-Fourier
witness.

Status: exact machine prefilter plus a conditional analytic theorem. It is not
an all-data pressure estimate and not a continuation result.

## What was fixed exactly

- `Hdev=2(Hess Delta^-1-I/3)Q` is symmetric, trace-free, and mean-zero.
- Hdev is not treated as a Hessian. Its structured row curl and
  `div Hdev=(4/3)grad Q` are reconstructed coefficientwise.
- Adding `(2Q/3)I` restores full pressure-Hessian row-curl-free compatibility.
- Direct material differentiation agrees coefficientwise with
  `D_t Q=-3R_A+S:Hdev-nu tr(A Delta A)` and
  `D_t R_A=2Q^2/3+(S^2+Omega^2):Hdev-nu tr(A^2 Delta A)`.
- Both viscous contractions are preserved in the `V=4Q^3+27R_A^2` identity.
- The maximum-strain calculation includes both `-tr(S^3)` and
  `-(1/4)omega^T S omega` in `B`.

The six-mode witness has an exact global strain maximum `X=18` at the origin.
Complete rational convolution gives `Q=-16`, `R_A=-24`, `Pi=-56/3`,
`Xi=-256/3`, `D_t^Euler V=53248`, `B=-68`, and `D_t^Euler X=-148/3` there.

## Guard and interpretation

The nilpotent shear `u=(2 sin y,0,0)` is a necessary guard. It has nonzero
strain but `Q=R_A=V=Hdev=B=Pi=0`; its strain maximum decays by viscosity.
The same family can have arbitrary amplitude. A discriminator based only on
the Riccati invariants therefore misses an elementary large-strain branch.

On a maximal interval `[0,T*)`, the surviving conditional statement must control
`max_{x in M(t)}[B-Pi]_+` over all spatial maximizers, with an `L1` coefficient
controlled independently of both `Y=max X` and the target strain norm, with
the coefficient in `L1(0,T*)`. Under an Osgood modulus this bounds `Y` when
`T*` is finite, hence the named continuation norm
`L1_t Linfinity_x strain`. The maximum Dini lemma, Osgood comparison, and
continuation implication are analytic-only parts of the proof.

## Scope and next gate

No averaged or Tao operator is present in this checkpoint. It proves no
universal maximum-point sign or bound, no Osgood hypothesis for actual
Navier--Stokes data, no all-data continuation norm estimate, no global
regularity or blowup result, and no Clay claim.

The next gate must define the true and averaged operators on one common exact
input contract. Its falsifier is a finite-Fourier datum whose actual strain
maximizer violates the proposed pressure/source comparison. Passing finitely
many inputs would remain a prefilter; the all-data estimate would still need
an analytic proof.
