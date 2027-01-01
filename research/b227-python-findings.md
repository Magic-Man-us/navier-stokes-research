# B227 Python findings

## Repository and scope

- The checkout targets Python 3.12 or newer, Pydantic 2.12.5, pytest 9.0.2,
  Ruff 0.15.7, and mypy 1.19.1 through `uv`.
- B223--B226 have proof and research records but no executable certification
  module or focused test.  B227 may therefore add a self-contained certificate
  without changing a public runtime API.
- The worktree already contains unrelated untracked cache files,
  `pydantic_inventory.json`, and `uv.lock`; B227 must not modify or remove them.
- The allowed change surface is new B227-named source, test, proof, research,
  and run artifacts only.

## Mathematical boundary

- B226 proves the exact formula
  `r4=-(1/12) D_W^4(q0^2)` when `B=1`, but its two values are floating scouts.
- The point-layer phase roots are characterized by
  `phi(x)=-pi/4` and `phi(x)=-3*pi/4`, with
  `phi'=f' q0/(3/550)`.
- B225 proves only global `C1` convergence for narrow layers.  That is not
  enough by itself for B226 because `r4` uses the fourth local jet of `q`.
- Away from the layer center, the normalized B218 multiplier is convolution
  by the even probability density `rho=phi^2/integral(phi^2)`.  This gives
  local `C^m` convergence for every fixed `m` and supplies the missing
  finite-width continuity argument.

## Baseline evidence

- The general AST scanner parsed 363 Python files with no parse errors and
  reported 840 pre-existing review sites: 839 incomplete-annotation sites and
  one broad-exception site.
- The Pydantic scanner parsed the same 363 files with no parse errors and
  reported 198 pre-existing review sites: 176 `model_construct`, 21 required
  nullable fields, and one function-local `TypeAdapter`.
- Both scans include frozen research snapshots and unrelated existing tests.
  B227 will be checked separately for zero new scanner findings.

## Non-goals

- No stationary root, simultaneous shell closure, lower-regularity exclusion,
  continuation theorem, global regularity result, or Clay claim.
- No dependency changes, no edits to existing artifacts, and no floating-point
  input accepted by the certificate builder.
