# B233 research record: the periodic adjoint reduces to eight modes

## Question

After B232 rules out universal shell weights, can the full profile-dependent
periodic adjoint be reduced to a finite, rigorously certifiable problem without
discarding the infinite shell tail?

## Exact operator

The forward streamwise equation and its adjoint are

```text
P_beta=A_q+beta(-Delta-lambda),
L_beta=-A_q+beta(-Delta-lambda),
A_q=q dot grad.
```

They act on mean-zero periodic scalar fields, with adjoint domain `H2`. The
honest source after a prescribed seed is removed is

```text
F_ext=-fprime*Q-P_beta*H_seed.
```

For a smooth real divergence-free planar profile, `A_q` is skew-adjoint and
`L_beta` is a compact-resolvent Fredholm operator of index zero. A kernel
vector obstructs the forward equation only when its pairing with `F_ext` is
nonzero.

## Coercive infinite tail

At `lambda=5/2`, project onto the eight signed Fourier modes

```text
(+-1,0), (0,+-1), (+-1,+-1).
```

The physical real low space also has dimension eight. Reflection in `y`
splits it into a five-dimensional cosine block, which must include the
`y`-mean shell, and a three-dimensional sine block.

Every complementary mode has Laplace eigenvalue at least four. Hence the
compressed high operator

```text
B=Q L_beta Q=beta D_Q-Q A_q Q
```

obeys

```text
Re<u,Bu> >= (3 beta/2)||u||2,
||B^-1|| <= 2/(3 beta).
```

This is a genuine infinite-dimensional inverse bound; it is not a finite
cutoff estimate.

## Exact finite core

With

```text
M=beta D_P-P A_q P,
K=Q A_q P,
```

the full block matrix is

```text
L_beta=[[M,K*],[-K,B]].
```

The exact eight-dimensional Feshbach operator is

```text
F=M+K* B^-1 K.
```

Its kernel is isomorphic to the full periodic adjoint kernel, and it is
invertible exactly when the full adjoint is invertible.

For a finite-rank tail response `Y_N`, define

```text
E_N=K-B Y_N,
F_N=M+K*Y_N.
```

Then

```text
||F-F_N|| <= ||K|| ||E_N||/(beta gamma),
gamma=3/2.
```

A directed lower bound for `sigma_min(F_N)` exceeding this defect certifies
full infinite-dimensional invertibility. A finite determinant without the
residual and tail bound proves nothing about the full operator.

## Scaling and computational consequence

At the canonical point,

```text
delta=1/100,
Q1=O(delta^2), Q2=O(delta^3), Q3=O(delta^2),
beta=delta^4.
```

The problem is a singular perturbation. A crude beta-dominant bound sees an
`O(1)` Schur correction against an `O(delta^2)` low block and is not expected
to close. The signed Feshbach response must be computed and its full residual
certified.

## Hard boundary from two independent audits

Both audits agreed that the current point-layer data cannot support a proof
certificate for the Feshbach sign. B227 gives only profilewise existential
narrow-width persistence and local `C4` convergence. It supplies neither an
explicit smooth density and width nor global coefficient-tail bounds. The
point-layer profile itself is not a globally smooth finite-width
Navier--Stokes profile.

The deterministic B233 certificate therefore records only the operator
theorem, exact spectral census, exact rational residual implication, and false
truth flags for every missing current-profile result. Its mathematical digest
is reconstructed from the strict Pydantic payload.

## Next attempt

Replace the arbitrary compact bump by a periodic heat-kernel layer. Its exact
Fourier multiplier is

```text
m_t(n)=exp(-t n^2),  t>0.
```

This gives an explicit smooth positive density, exponential coefficient
tails, exact reflection symmetry, and a rational width parameter `t` whose
transcendentals can be outwardly enclosed. The next falsifiable questions are:

1. does the heat-kernel profile preserve both B227 phase-root signs at an
   explicit rational `t`;
2. can the nonlinear `Q1` and `Q3` coefficient tails be bounded sharply;
3. does a symmetry-reduced numerical Feshbach matrix appear safely invertible
   or singular before interval work;
4. can its Galerkin residual satisfy the exact B233 gate?

No adjoint kernel, source incompatibility, stationary root, trajectory,
regularity theorem, or Clay conclusion is claimed in B233.
