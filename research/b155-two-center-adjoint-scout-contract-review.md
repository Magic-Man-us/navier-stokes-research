# B155 two-center adjoint scout hostile review

Date: 2026-08-30
Status: GO for the floating scout contract
Reviewed contract SHA-256:
`af2ff15006508ab68c5243ba0227f752353b63f44ec4dd713c32aaadf493c34e`
Scope: mathematical and executable-contract audit; no scout result, continuum
enclosure, endpoint theorem, or regularity conclusion

## Independently reproduced structure

The audit reproduced the terminal covector sign and factor:

```text
g_k0=(-i/2)P_k0 e_x,
[g,u]_R=-Im u_(k0,x).
```

It also reproduced the exact projected-center census

```text
|F1+|=680,
internal ordered incidences=35682,
supp Q(F,F)=79253,
off-center support=78573,
|A1|=1285,
|A2|=136181,
depth-two edges=24750210.
```

For the B122 transformed lattice, the audit recovered

```text
k0=(14,34),
k*= (276,-54),
maximum launch coordinate=754,
strict dealiasing requires N>2262.
```

The sign and grade support of `d_122=Q(b,b)`, the ETDRK2 algebra, the formal
shear-amplitude recurrence, and the conditional radius theorem were also
checked. An exact decomposition of the dominant B154 mode shows that its
second jet is purely planar: the `b''` and `d'` contributions vanish. Thus the
B122 center really does absorb the planar mechanism behind the dominant
failed-corrector pair. This is structural evidence, not an endpoint bound.

## Defects found and repaired

The first contract was not executable at several boundaries.

1. Relative pruning had no reference scale, timing, Hermitian policy, or
   selected `A2` run. The revision freezes pairwise accepted-step pruning at
   `2^-70`, `2^-80`, and `2^-90`, selects the least-pruned run for depth
   comparison, and defines a clamped outer-layer boundary proxy.
2. The `Phi2` instruction allowed cancellation-unsafe `expm1` use at small
   argument and referred to an under-specified retired series. The revision
   mandates a 25-term recurrence for `lambda*h<=1/8`.
3. The retired B123 FFT map did not own array axes, wrap indices, transform
   signs, or canonical traversal. The revision freezes all four.
4. The active norm ledger mixed incompatible meanings of `W`. The revision
   defines full-Hermitian `L2`, homogeneous `H1/H2`, inhomogeneous `H-1`, `A1`,
   and the B123 `Y1` source norm and removes `W` from active gates.
5. The structural adjoint sets contain zero, but pair pruning handled only
   `+/-k` pairs. The revision retains the published counts while treating zero
   as a distinguished singleton clamped to exact zero at every stage and step.
6. The former degree-20 dense homotopy scout could not fit its own resource
   cap. Its base Hermitian coefficient storage needs at least 104.18 GiB on
   `N=2304` and 185.20 GiB on `N=3072`, before stages or checkpoints. Route C
   now stops before allocation and requires a new compressed-history design.
7. The original time-refinement matrix mixed discretizations and lacked the
   three otherwise-identical grids required by its order screen. The final
   Route-A `A2` and fine B122 `N=3072,M=6` matrices each own 2,000, 4,000, and
   8,000-step rows.
8. The original floating uncertainty was circular and omitted pruning
   sensitivity. The revision defines primitive time, space, truncation,
   boundary, and duality deltas and sets `E_observed` to their explicit sum.

## Final boundary

The rereview found no remaining theorem-breaking sign, normalization,
lattice, dealiasing, ETDRK2, adjoint-duality, resource, or truth-label defect.
The `A3` and edge counts remain `ExactReplayUnsealed`; active results remain
floating scouts; the optional dense amplitude route remains
`RepresentationStop`.

GO means the 16-step resource pilot and later refinement rows are specified
well enough to implement. It does not mean either center is enclosed, any
adjoint tail is controlled, the actual nonlinear remainder is bounded, the
B151 endpoint budget closes, or existence, uniqueness, continuation, global
regularity, arbitrary-data regularity, singularity, or the Clay problem is
resolved.
