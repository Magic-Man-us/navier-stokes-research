# B234 research record: explicit heat layer exposes a cutoff-unstable core

## Question

Can the exact B233 finite-core theorem be instantiated with one fully explicit
smooth periodic profile, and does its signed Feshbach matrix show a stable
invertibility margin worth certifying?

## Exact profile evidence

The point-response coefficients are

```text
a_n=2n/[(n^2+4)(2n^2+3)].
```

B234 applies the periodic heat multiplier `exp(-t n^2)` at `t=1/100`.
The resulting odd profile is entire. Its winding mass is exactly

```text
M_t=exp(-4t)/22-exp(-t)/25.
```

It is positive because

```text
exp(3/100) < 100/97 < 25/22.
```

Thus the normalized phase has exact mean winding `-1`. Complex-strip bounds
give explicit exponentially decaying majorants for every vertical Fourier
coefficient of the three physical profile components. These are theorem-level
identities, but they have not yet been evaluated by directed arithmetic in a
full Feshbach residual.

## Essential profile-class boundary

The heat density is positive and periodic, not compactly supported. At width
`epsilon=1/10`, every normalized compact B218 layer has first multiplier at
least `199/200`, whereas the heat multiplier is below `100/101`. Therefore
this is not an exact B218 profile and B227's compact-layer theorem does not
certify it. It is a deliberately widened analytic ansatz.

## Reproducible reconnaissance

The strict Pydantic report fixes

```text
delta=1/100,
beta=delta^4,
lambda=5/2,
theta0=pi/4,
vertical grid=2048 and 4096,
full complex mean-zero rectangles.
```

The matrix uses B233's exact coefficient

```text
-i(m-n*j/p) qhat_(p,j)
```

and the eight low modes are retained in stable order. The reports are
reconstructed from deterministic JSON digests. Every interval, tail,
kernel, source, root, trajectory, regularity, Clay, and novelty flag remains
false.

The 2048-to-4096 grid change is below `1.2e-13`. At the finest grid, the
cutoff ladder is:

| cutoff | `sigma_min(F_N)` | aggregate boundary | near-null boundary |
|---:|---:|---:|---:|
| `(3,16)` | `3.885206742e-10` | `0.329056` | `0.485791` |
| `(4,24)` | `6.189583189e-8` | `0.237196` | `0.101369` |
| `(5,32)` | `4.993887366e-9` | `0.0298139` | `0.105917` |
| `(6,40)` | `8.985714081e-8` | `0.117953` | `0.0413906` |
| `(7,48)` | `2.697385284e-9` | `0.0267555` | `0.0270417` |
| `(8,56)` | `5.283679369e-8` | `0.0439962` | `0.00258319` |
| `(9,64)` | `1.226220935e-9` | `0.00882878` | `0.00926405` |

Transport skew-adjoint defects stay below `2.2e-16`, and interior high-block
solve residuals stay below `1e-12`. Those checks validate the finite algebra,
not the omitted exterior equations.

## Assessment

The direct invertibility route fails its own go rule. The Feshbach matrix is
grid stable but cutoff unstable, with an alternating pattern among the
co-varied rectangles. Because `Ny` and `Nz` change together, the reports do
not isolate horizontal-cutoff parity. A nonzero finite singular value cannot
be promoted through B233's residual theorem without a full exterior defect
bound.

The three odd cutoffs from `(5,32)` onward decrease from `4.99e-9` to
`2.70e-9` to `1.23e-9`. For their actual smallest-right-singular-vector
responses, the boundary fraction falls from `0.1059` to `0.02704` to
`0.009264`. The aggregate eight-column statistic is distinct. The omitted odd
cutoff `(3,16)` is smaller still at `3.89e-10`, so the complete odd sequence is
not decreasing. The late near-null pattern is a kernel hint in this program,
but it is equally compatible with a rectangular truncation artifact, and the
boundary fraction is not an exterior residual. No adjoint kernel is claimed.

## Next attempt

B235 should first separate the two cutoff directions. It should then
reconstruct the smallest-singular-vector tail response, project it into exact
reflection blocks, and compute its residual on the first omitted shells plus
the analytic vertical tail. This decides whether the observed late near-null
sequence supports either:

1. B233's directed invertibility inequality; or
2. a normalized full-residual sequence suitable for a compact-resolvent kernel
   argument.

Only after a kernel is proved should the actual external source pairing be
computed. B234 proves no source incompatibility, planar closure, stationary
root, trajectory control, Navier--Stokes regularity, or Clay solution.
