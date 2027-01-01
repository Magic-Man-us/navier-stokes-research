# B246 energy-normalized compact Galerkin result

## Result

B246 changes the proof coordinate rather than extending the same finite table.
For B233's high block, diffusion normalization gives

```text
T = D_Q^(-1/2) Q A_q Q D_Q^(-1/2),
B = D_Q^(1/2) (beta I-T) D_Q^(1/2).
```

For a smooth real divergence-free profile, `T` is compact and skew-adjoint.
This proves exact norm convergence of the B244 corrected primal-dual Schur
operators along jointly exhausting Fourier rectangles. It also gives the
finite directed promotion gate

```text
delta_dual * delta_primal < beta * mu,
```

where `mu` is a directed lower bound for the corrected finite Schur margin and
the two deltas are directed full analytic diffusion-weighted residual bounds.
If the strict inequality holds, the exact Feshbach operator and full B233
adjoint operator are invertible.

## Why the vertical ladder cannot be promoted as written

Holding `Ny=129` while increasing only `Nz` exhausts an infinite vertical
strip, not the full high space. More decisively, a fixed sampled profile array
does not bound the analytic vertical tail over B233's smooth-profile class.

For ideal exact nodes `z_j=2*pi*j/G` with `G=L=8192`, the exact perturbation

```text
delta_Q = cos(y) sin(L z),
delta_V = -L sin(y) cos(L z)
```

is real, smooth, divergence-free, and has the required reflection and only
horizontal shifts `+/-1`. Its `Q` values vanish at every ideal exact node, so
the exact nodal values and their exact DFT are unchanged. But the analytic
transport sends low mode `(1,0)` through shift `(-1,L)` to `(0,L)` with
coefficient magnitude `L/4=2048`. Its diffusion-weighted magnitude stays
strictly above `1/4` and tends to `1/4`.

This is a no-go for ideal-exact-sample-only tail control over the abstract
coefficient class. B234's actual binary64 nodes leave a maximum perturbation
sample near `5.63e-12`, so B246 explicitly does not claim unchanged B234
bytes. It is not evidence that the intended B234 analytic formula has such a
tail. That formula is fixed more narrowly, so the repair is to prove directed
Fourier coefficient bounds from the formula itself.

## Sealed B245 diagnostic scale

The final B245 sampled margin gives

```text
beta * margin                    7.56563177597209e-16
balanced residual target         2.7505693548740213e-8
horizontal-only product ratio    744.5038129792787
primal vertical / target         216.3137779288273
dual vertical / target           219.7268204896164
```

Even complete removal of the sampled vertical component would not close the
sampled gate because the horizontal-only product remains over 744 times the
margin. These values are nondirected diagnostics, not analytic bounds.

## Disposable B246 resource reconnaissance

Before the operator-theoretic pivot, the old uncentered `/tmp` Thomas scout
was used only to measure capacity and signs. It does not independently
assemble `low_high`, does not reproduce B245's centered floating path, and
persists no typed artifact, so none of these values enter the B246 report:

```text
Ny=129  Nz=288  dim=149434  margin=7.5135875850e-8
         weighted proxy=2.1683394564e-3  wall=75.69 s  RSS=26,006,340 KiB
Ny=129  Nz=320  dim=166010  margin=7.6427008795e-8
         weighted proxy=1.4120747471e-3  wall=92.17 s  RSS=31,650,024 KiB
Ny=129  Nz=384  dim=199162  margin=7.6362197038e-8
         weighted proxy=1.3860530088e-3  wall=141.85 s RSS=44,723,436 KiB
```

All three process swap counts were zero. The last proxy/margin ratio was still
about 18,151. The plateau is useful negative reconnaissance, but the exact
ideal-sampling no-go is the reason not to promote or extend this scratch ladder
without a separate analytic-tail theorem.

## Artifact identities

```text
source SHA-256
09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131

payload SHA-256
a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5

report SHA-256
6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4
```

## Next gate

The next theorem-producing task is to define the intended B234 coefficient
functions as analytic objects, prove directed vertical Fourier tail bounds,
enclose the complete primal and dual residual Gram matrices including the
horizontal exterior, and direct the corrected finite Schur margin. Only then
can the strict B246 gate be tested.

B246 proves no current-profile invertibility, adjoint kernel, source
compatibility, stationary root, trajectory estimate, Navier--Stokes regularity,
or Clay solution.
