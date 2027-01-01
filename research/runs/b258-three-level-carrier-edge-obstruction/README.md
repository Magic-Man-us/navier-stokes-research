# B258 three-level carrier-edge obstruction run

Status: proven (ansatz-scoped).

Applies to Clay case: none.

## Result

B258 certifies an ansatz-scoped obstruction to the simplest B210 frequency
escape. For a real, `y`-independent poloidal factorizer with three nonzero
positive representatives in the `(xi,eta)=(1,0)` block, exact nonzero flux at
vertical frequencies one and two and no other nonzero vertical flux force the
three vertical levels to be consecutive.

Writing them as `M,M+1,M+2`, the frequency-two target fixes the endpoint
product. The two unique extreme modes of `DN(f e1)w` then give

```text
max(E_minus,E_plus)
  >= 3*sqrt(abs(beta))/(8*85^(1/4)).
```

At `beta=10^-8`, this is strictly greater than `3/248000`, more than
`50000/31>1600` times the target source coefficient `3*beta/4`. Thus merely
translating the three-mode carrier cannot make the flux-normalized absolute
linearized residual tend to zero.

This is a bound on individual Fourier-coefficient Euclidean norms. It is not
an operator-ratio or coercivity estimate and does not exclude growing tails,
other horizontal carriers, critical-layer localization, additional fields,
or the `|xi|=2` shell resonances.

## Exact identities

```text
plan    956ea871757c8447846ebedf719eb4d701ebb3511da9adf04a657ef45d00ba03
proof   6a5eb836285892df79fe2fc2d8bb8c25143ffc0e6f9ae681f0c336d8d83e76a0
source  15e9cde3ce4bc537f47618fb0778ce1048b351a1215d212c7cba87b8090cc540
test    d340d3ebfd42c1273018a49b0c8123e18cbc457601626f032a90378f061963bc
payload f4d67df97a48343de1bbb4e2e2cf3c1a49d36806b800f7f219bc02c1a9c20953
report  b093ee2de96db2ad79249b1308ade53ed3f4227c7afd17ef51511a3264ba94fe
```

## Verification

The focused gate passes 8 tests. The adjacent B254--B258 chain passes 46
tests in 34.80 seconds.

```bash
uv run pytest -q tests/test_b258_three_level_carrier_edge_obstruction.py

uv run pytest -q \
  tests/test_b254_frozen_streamwise_h2_inverse.py \
  tests/test_b255_centered_source_residual_audit.py \
  tests/test_b256_horizontal_mean_source_provenance.py \
  tests/test_b257_minimal_poloidal_flux_factorization.py \
  tests/test_b258_three_level_carrier_edge_obstruction.py

uv run ruff check \
  src/ns_persistence/certification/b258_three_level_carrier_edge_obstruction.py \
  tests/test_b258_three_level_carrier_edge_obstruction.py

uv run mypy --strict \
  src/ns_persistence/certification/b258_three_level_carrier_edge_obstruction.py \
  tests/test_b258_three_level_carrier_edge_obstruction.py
```

Two independent derivations agreed on the edge formulas and integer minimum.
The first hostile review required explicit active-support hypotheses, removal
of an ambiguous approximate-kernel claim, endpoint-relaxation sharpness, and
an operator-ratio disclaimer. A final review caught `O(sqrt(beta))` where the
proof establishes an `Omega(sqrt(abs(beta)))` lower bound. The proof-bound
hash chain was regenerated after that correction.

## Next gate

B259 replaces carrier guessing with the exact `c=0` Rayleigh current identity
in the repository's Fourier convention. It must derive the `a`-block of the
actual stationary equation with `L=-Delta`, freeze the `i/a` factor, settle
the stress normalization, pass the `f=sin(z),a=1,phi=constant` control, and
state the beta-cancelled pointwise amplitude constraint. It must not infer a
near-kernel or shell-escape bound without a quantitative fourth-order
estimate.
