# B238 draft: one-direction collar decay does not prove a joint limit

## Finite result

At fixed horizontal cutoff `Ny=13`, B238 increases the vertical response space
from `Nz=64` to `Nz=128`. On the 8192 signed Fourier grid, the normalized
vertical exterior residual decreases

```text
4.729441e-5,
3.744388e-5,
3.189207e-5,
2.219281e-5,
1.363738e-5.
```

Successive low and nested full candidates remain phase-invariantly coherent,
and newly admitted vertical shells carry at most `1.10e-5` of candidate
energy. This is evidence that the vertical graph response is converging over
the tested ladder.

## Orthogonal tradeoff

The horizontal exterior residual simultaneously increases from `1.485660e-4`
to `1.551791e-4`. Consequently the total residual is

```text
1.559122e-4,
1.547048e-4,
1.545984e-4,
1.540136e-4,
1.557772e-4.
```

It has a finite minimum at `Nz=112` and rebounds at `Nz=128`. The final value
is only `0.0866%` below baseline. Thus the vertical ladder does not itself
exhibit a total residual tending to zero.

## Exact logical requirement

The B233 compact-resolvent implication requires one normalized sequence
`u_j` with

```text
||L_beta u_j||2 -> 0.
```

Separate finite decreases in horizontal and vertical projections do not imply
the existence of a joint cutoff path with this limit. One must construct a
cofinal sequence `(Ny_j,Nz_j)` and control every exterior component on that
same sequence.

B238 therefore justifies an alternating horizontal step at `Nz=128`. It does
not prove monotonicity, convergence, an adjoint kernel, source incompatibility,
a stationary root, trajectory control, Navier--Stokes regularity, or a Clay
solution.
