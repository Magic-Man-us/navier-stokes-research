# B233 Python and Pydantic findings

## Scope

B233 adds one theorem-led certificate for the periodic streamwise adjoint
operator. The allowed implementation surface is a new B233 certification
module, its focused tests, one deterministic run packet, and the matching
proof and research records. Existing historical certificate modules are not
being refactored.

## Deterministic inventories

The repository-wide Python inventory parsed 369 Python files and found 9,096
functions. It reported 844 pre-existing review items: 843 incomplete
annotation findings and one broad exception. The Pydantic inventory parsed the
same 369 files, found 1,898 models, 16,079 fields, and 2,518 model-boundary
calls. It reported 198 review items: 176 `model_construct` calls, 21 required
nullable fields, and one function-local `TypeAdapter`. Neither scanner had a
parse error.

The raw reports are local preflight artifacts:

- `research/b233-python-inventory.json`
- `research/b233-pydantic-inventory.json`

They are not mathematical evidence. Their findings are overwhelmingly in
historical snapshots and earlier packets outside the B233 change surface.
Manual inspection found no reported scanner finding in the B227 or B230
certification modules or their focused tests, which are the closest local
implementation precedents.

## Existing architecture relevant to B233

- `src/ns_persistence/types.py` owns repository-wide semantic scalar, Fourier,
  and digest aliases.
- `src/ns_persistence/certification/intervals.py` owns exact rational interval
  operations. B233 does not need floating arithmetic or a second interval
  implementation for its abstract theorem ledger.
- `src/ns_persistence/certification/b227_point_layer_resonance.py` owns the
  exact rational wrapper and phase labels already imported by B230.
- `src/ns_persistence/certification/b230_point_layer_source_span.py` is the
  nearest strict Pydantic certificate and deterministic mathematical-digest
  precedent.
- The B227 finite-width theorem is profilewise and existential. It does not
  select a canonical smooth bump or give a numerical width threshold.

## Boundary findings that control the design

1. The periodic adjoint is an infinite-dimensional elliptic operator. A
   nonzero finite Galerkin determinant is not evidence that the full operator
   is invertible.
2. The point-layer profile is not an admissible replacement for a globally
   smooth finite-width Navier--Stokes profile in a periodic spectral
   certificate.
3. Before a smooth profile and width are frozen, B233 can certify the exact
   low/high reduction, coercive tail, Schur equivalence, and residual-to-tail
   inequality. It cannot honestly certify the sign of the current-profile
   Feshbach matrix.
4. The physical real low space has eight dimensions. The cosine block has five
   and includes the `y`-mean shell; the sine block has three. Omitting the mean
   shell from the cosine block would make the truncation non-invariant.
5. At the canonical scaling, advection starts at `delta^2` while ellipticity
   starts at `delta^4`. A beta-dominant Neumann-series argument is therefore
   not available.

## Finding disposition

The B233 implementation will use strict frozen Pydantic models, exact
fractions, semantic local aliases, `model_validate_json` at the persisted JSON
boundary, and a digest reconstructed from the mathematical payload. It will
not touch unrelated scanner findings. A post-change focused scan must show no
new finding in the B233 module or test.

## Post-change delta

The post-change Python scan parsed 371 files and 9,124 functions. Its global
counts remained exactly 844 findings: 843 incomplete annotations and one broad
exception. The post-change Pydantic scan parsed 371 files, 1,909 models,
16,165 fields, and 2,527 boundary calls. Its global counts remained exactly
198 findings in the same categories. Both post-change reports had zero parse
errors and zero finding whose source path contains `b233`.

The post-change reports were written to `/tmp/b233-python-post.json` and
`/tmp/b233-pydantic-post.json`; they are verification scratch, not repository
artifacts.
