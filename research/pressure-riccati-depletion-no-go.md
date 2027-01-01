# Pressure--Riccati depletion no-go research record

## Result

The first instantaneous pressure-depletion candidate extracted from the
post-horizon theorem bridge is now closed by an exact continuum
counterexample. For

```text
r = R/E,
Qcal_nu = (Q_p + nu Q_nu)/E + nu r P/E,
```

true periodic Navier--Stokes obeys `r' = Qcal_nu - r^2`. The connected
rank-three trigonometric witness gives, on the positive amplitude ray,

```text
Qcal_nu/r^2 = 201 - 3 nu/A.
```

Thus a statewise dangerous-region estimate with coefficient `theta<201`
fails. The negative amplitude ray is stronger for the literal proposal using
`r_+^2`: there `r_+^2=0` while `Qcal_nu` grows quadratically, so the
bound fails for every finite `theta`.

Status: proven. Scope: exact, instantaneous, continuum, three-dimensional,
periodic, and restricted to this scalar Riccati proposal. This is not a global
regularity theorem, not a finite-time blowup theorem, and not a Clay solution.

## Evidence

- Every displayed integral is normalized by \(V=(2\pi)^3\).
- Complete Gaussian-rational convolution reconstructs
  `E=18`, `P=60`, `R=4`, `DR[N]=536/3`, and `DR[Delta v]=-16`.
- The Euler directional split is `168 - 472/3 + 168`.
- A separate material route gives the strain-square and signed pressure
  contributions `168 + 32/3 = 536/3`.
- The Laplacian directional split is `-8 + 0 - 8`; the material viscous split
  is `-16 + 0`.
- Direct enstrophy derivatives give `4` in the Euler direction and `-60` in
  the Laplacian direction, independently checking `E'=R-nu P`.
- Exact rational threshold constructors prove strict violation, including
  values with `theta` arbitrarily close to `201` from below and arbitrary
  finite `theta` on the negative ray.
- Strict Pydantic models reject extra fields, unreduced rationals, altered
  exact values, resigned forgeries, broader truth claims, and artifact-hash
  mutations.
- The canonical certificate and evidence summary replay byte-for-byte in a
  clean copied packet.

## Interpretation

The failed proposal was attractive because any coefficient `theta<1` would
have turned the exact identity into a damping Riccati inequality, bounded `r`
from above, and then bounded enstrophy on finite intervals. The witness does
not merely miss `theta<1`; its positive-ray asymptotic coefficient is `201`.

The negative ray exposes a formulation error in the literal all-state use of
`r_+^2`: a negative current value of `r` does not force the correction term
`Qcal_nu` to be small. Restricting attention to `r>=0` repairs that particular
defect but still leaves the factor-201 obstruction.

## Boundary, falsifier, and next gate

This result refutes neither all pressure-Hessian estimates nor nonlinear
depletion accumulated along a solution. It says nothing about whether the
explicit local smooth solutions launched from the witness later regularize or
develop large gradients.

The next admissible target is a trajectory-dependent or time-integrated
signed pressure corrector. It must:

1. imply a subcritical continuation bound rather than only rearrange the
   enstrophy identity;
2. use a named feature of the true pressure Poisson coupling that Tao's
   averaged nonlinearity does not retain; and
3. be falsified by one exact trajectory segment with a negative certificate,
   or promoted only after a rigorous trajectory-level enclosure.

The current packet reaches none of those three conclusions. It cleanly stops
one false route so the program does not mistake a large positive
pressure--strain correction for depletion.
