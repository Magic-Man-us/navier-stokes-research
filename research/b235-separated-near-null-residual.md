# B235 research record: the omitted residual dominates the near-null core

## Question

Does B234's small finite Feshbach singular value survive when the actual
near-null vector is extended by its high response and every omitted equation
on the full 4096-point FFT grid is evaluated?

## Exact identity

For the finite high rectangle `R_N`, define

```text
Z_N=(R_N L R_N)^(-1) R_N L P,
F_N=P L P-P L R_N Z_N,
u_N=x_N-Z_N x_N.
```

For a unit smallest right singular vector `x_N`, the finite high equations
cancel and

```text
||L u_N||2^2
=||F_N x_N||2^2
 +||T_N(L_QP-L_QQ Z_N)x_N||2^2,
```

plus the separately measured numerical solve residual. The candidate norm is
`sqrt(1+||Z_N x_N||2^2)`. Boundary energy is not part of this identity.

## Separated sweeps

The scout holds `Nz=64` while varying `Ny=5,...,9`, then holds `Ny=9`
while varying `Nz=32,40,48,56,64`. The duplicate `(9,64)` is computed once.
Reflection in `y` splits the low core exactly into five even and three odd
dimensions.

The normalized FFT-resolved results are:

| `(Ny,Nz)` | block | `sigma_min(F_N)` | interior | exterior | total |
|---:|:---:|---:|---:|---:|---:|
| `(5,64)` | odd | `4.892e-9` | `4.709e-9` | `3.272e-4` | `3.272e-4` |
| `(6,64)` | even | `4.738e-8` | `4.616e-8` | `2.544e-4` | `2.544e-4` |
| `(7,64)` | odd | `2.341e-9` | `2.230e-9` | `2.601e-4` | `2.601e-4` |
| `(8,64)` | even | `5.488e-8` | `5.320e-8` | `2.553e-4` | `2.553e-4` |
| `(9,64)` | odd | `1.226e-9` | `1.162e-9` | `2.129e-4` | `2.129e-4` |
| `(9,32)` | odd | `1.298e-9` | `1.227e-9` | `2.324e-4` | `2.324e-4` |
| `(9,40)` | odd | `1.320e-9` | `1.250e-9` | `2.242e-4` | `2.242e-4` |
| `(9,48)` | odd | `1.105e-9` | `1.046e-9` | `2.142e-4` | `2.142e-4` |
| `(9,56)` | odd | `1.092e-9` | `1.033e-9` | `2.133e-4` | `2.133e-4` |

The exterior-to-interior ratio ranges from `4.80e3` to `2.07e5`, or about 3.7
to 5.3 decimal orders. The fixed-`Ny` vertical sweep approaches a plateau, and
the first and third outgoing horizontal shells dominate. Thus the tested
finite singular vectors are exterior-residual dominated, not full-operator
near-kernel certificates at these cutoffs.

## What remains live

The odd fixed-`Nz` total residual still decreases

```text
3.272e-4, 2.601e-4, 2.129e-4
```

for `Ny=5,7,9`. Three binary64 points do not prove convergence to zero, and
B235 supplies no analytic infinite-tail enclosure. The next useful
reconnaissance is therefore only the odd block at `Ny=11,13`, holding `Nz=64`,
followed by a grid-8192 replay if that trend survives.

The FFT-resolved cross norm is `3.1861e-3`. At `(9,64)`, the eight-column
exterior graph norm `1.8984e-2` gives B233's binary64 defect proxy

```text
||K|| ||E_N||/[beta*(3/2)] = 4.0324e3.
```

This exceeds the `1.226e-9` singular margin by `3.29e12`. Across every row,
the proxy-to-margin ratio is at least `5.90e11`. The direct invertibility
certificate is not numerically plausible at the tested cutoffs. This remains
a nondirected FFT-grid comparison, not a proof bound.

## Verification and truth boundary

The matrix-free FFT action matches a fresh dense padded assembly in the
independent tests. Every row has negligible solve, reflection, action,
Pythagorean, mean-mode, and Nyquist-edge defects at the stated binary64 scale.
The report persists phase-canonical low and high coefficients and a strict
payload digest.

The FFT grid is not an outward infinite-tail enclosure. B235 decides neither
invertibility nor a kernel, and it does not evaluate the external source
pairing, close a stationary root, control a trajectory, prove Navier--Stokes
regularity, solve the Clay problem, or claim literature novelty.
