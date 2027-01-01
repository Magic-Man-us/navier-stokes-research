# B230 Python findings

## Boundary and baseline

- Python is `>=3.12`; the lock pins NumPy 2.4.3, Pydantic 2.12.5, pytest
  9.0.2, Ruff 0.15.7, and mypy 1.19.1.
- The B227/B228 focused baseline is clean: `22 passed`.
- The repository-wide baseline AST scanner reports 844 pre-existing review
  sites and no parse errors.  Most sites are incomplete-annotation prompts in
  historical run snapshots.
- The worktree contains unrelated untracked caches, `uv.lock`, and other agents'
  files.  B230 must not modify or remove them.

## Mathematical boundary

Write `Y=(K,J)^T=(H4,H5)^T`.  The exact `eta=3,6` equations are

```text
[W q; q W] Y' + [4W' (5/2)q'; -2q' -5W'] Y = 0.
```

Thus `Y'=M Y` with `M=-A^{-1}C` wherever `W^2-q^2!=0`.  At a certified
simple zero of `W`, this determinant is `-q^2`, so the system is regular.
The fundamental matrix is the unique solution `Phi'=M Phi`, `Phi(z0)=I`; its
two columns are the requested fundamental solutions.

After substituting `J''=(M'+M^2)_(2,*)Y` into the beta-complete `eta=5`
equation, write the remaining scalar constraint as `L0 Y=F`.  Along the flow,

```text
L_(n+1)=L_n'+L_n M.
```

If the two-row matrix `(L0;L1)` is invertible at `z0`, its equations determine
the only possible trace.  The determinant of `(L0,F; L1,F'; L2,F'')` must then
vanish for local compatibility.  A certified nonzero value is a necessary-jet
local incompatibility theorem and avoids numerical ODE integration.

## Scout result and parameter scope

The deterministic rational-midpoint scout used B227's certified point-layer
root brackets and fourth jets.  Along the canonical exact normalization

```text
delta=1/100, B=delta^2, q_low=delta^3, beta=delta^4,
t=q_low/B=delta, kappa=beta/B=delta^2,
lambda=5/2, mu5=25-lambda=45/2,
```

both phases have a nonzero two-row trace determinant and a large negative
three-row source-span determinant.  Outward rational interval propagation
preserves those signs.

The result is not uniform in the B218 amplitude split, `delta`, `lambda`, or
finite layer width.  The source determinant is normalized at `h=1`; the
physical determinant equals `h B^3` times it, so the incompatibility holds for
every `h!=0` at this fixed parameter point.  It says nothing about the
remaining generated shells or a full stationary root.

## Final scanner state

- The focused general scanner over `src/ns_persistence/certification` has no
  B230 review site and no parse error.
- The focused Pydantic scanner has no B230 finding and no parse error.  Its
  eight findings are pre-existing required-nullable review sites in
  `fixed_shape_launch_gap_optimizer.py`.
