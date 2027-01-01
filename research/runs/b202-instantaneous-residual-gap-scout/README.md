# B202 evidence: instantaneous residual-gap scout

## Frozen result

The exact statewise quotient

```text
rho = C^2/(4 E A_c V)
```

lies in `[0,1]`.  A hypothetical uniform `rho<=kappa<1` improves the B198
upward centered-action toll to `J>=2 log(q)/kappa`.  Equality with `C>0`
requires the nonlinear eigenstate `N=beta(L-E/H)u`, strict stretching, and
mixed curl chirality.

The deterministic finite search found

```text
best rho                                 0.44710800655332616
best nonlinear-eigen alignment           0.4474059567490321
tuned amplitude / viscosity              102.24458419813416
tuned (log x)' / viscosity               0.10707721374100831
tuned square residual / log-rise         2.473192093824564
declared near-saturation gate             rho >= 0.9
gate result                               false
```

This is a bounded numerical NO-GO for the declared 512-shape, eight-restart,
512-step optimizer.  It neither proves a uniform gap nor certifies an exact or
near-exact nonlinear eigenstate.

## Artifact locks

| Artifact | SHA-256 |
|---|---|
| `src/ns_persistence/experiments/instantaneous_residual_gap_scout.py` | `fe90ecc7b24d402fcfea442ef47d657ba7612d17bc20298a40071f561e652a86` |
| `tests/test_b202_instantaneous_residual_gap_scout.py` | `56adc835009a3bb290af67c2e2265f32e4d4cf8af0fe98be8e07056d3aedc2fe` |
| `proofs/b202-instantaneous-residual-gap-reconnaissance.md` | `6ad4937dbf52a7884e7f4a31e5b1c4b9ee1efb8af9ef4f4e82f23fb0b6a0bd2b` |
| `research/b202-instantaneous-residual-gap-scout.md` | `527119ebe80bbccb335877636f56130e241793c4da36efefc8f561b3a1eec48d` |
| `research/runs/b202-instantaneous-residual-gap-scout/b202-pilot.json` | `c03f3e58f4664bb61cb6569edc418d88b1637e8c25da0fb81b4c9b06cd297326` |

The pilot byte-locks the B192 source/pilot, B196 source/pilot, B185 source used
by B196's ETDRK2 `phi` arrays, and shared spectral implementation.  All six are
verified before B192/B196 reconstruction.  Its Pydantic validators reconstruct
every scalar diagnostic and tuning value.  The focused suite independently
recomputes the nonlinear term, rejects forged dependencies/diagnostics/tuning/
scope, checks copied-root B185 deletion and harmless-byte mutation failures,
checks serial-thread determinism, locks the pilot digest, and rebuilds the
entire default pilot byte for byte.

## Replay

```bash
.venv/bin/python -m ns_persistence.experiments.instantaneous_residual_gap_scout \
  --root . \
  --output /tmp/b202-pilot-replay.json \
  --workers 8
cmp /tmp/b202-pilot-replay.json \
  research/runs/b202-instantaneous-residual-gap-scout/b202-pilot.json
.venv/bin/pytest -q tests/test_b202_instantaneous_residual_gap_scout.py
```

## Truth boundary

The exact conclusions are the Cauchy bound, its equality structure, the two
equality-class exclusions, fixed-ray amplitude invariance, the B201 tuning
identity, and the conditional improved toll.  The numerical conclusion is
only failure of the declared bounded search to reach `rho>=0.9`.  B202 proves
no uniform `kappa<1`, no exact eigenstate, no trajectory/history estimate, no
continuation theorem, no all-data regularity, and no Clay result.
