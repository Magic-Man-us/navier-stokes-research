# Pressure--Riccati turnover-window no-go Python design

Status: frozen before owned certificate or test implementation.

## Owned paths

- `src/ns_persistence/certification/pressure_riccati_turnover_window_no_go.py`
- `tests/test_pressure_riccati_turnover_window_no_go.py`
- `proofs/pressure-riccati-turnover-window-no-go.md`
- `research/pressure-riccati-turnover-window-no-go.md`
- `research/runs/pressure-riccati-turnover-window-no-go/README.md`
- the canonical certificate and evidence summary in that evidence directory
- the charter, theorem bridge, and journal only for final status updates

The sealed instantaneous packet remains byte-unchanged.

## Models and exact surface

Use immutable strict Pydantic v2 models with `extra="forbid"`. The mathematical
payload contains:

- authenticated source-packet identity;
- exact equation and observable covariance exponents;
- exact positive and negative inviscid margins;
- the common-interval analytic lemma with explicit hypotheses;
- separately quantified positive- and negative-ray conclusions;
- a truth boundary and falsifier.

Public exact functions compute the positive inviscid margin, the signed
initial viscous margin, the physical/rescaled integral coefficients, the
mathematical digest, and canonical evidence build/verify operations. They
reject values outside the theorem's domains. No public function claims to
compute the existential local interval.

## Red-green tests

1. The first test imports a not-yet-existing module and fails at collection.
2. Source authentication must match the sealed instantaneous mathematical
   digest.
3. All amplitude and turnover-time exponents are asserted independently.
4. Exact rational tests recover `4(201-theta)/81`, `268/27`, the signed
   `epsilon` corrections, and the `A` versus `A^-1` integrated orders.
5. The certificate states the common-interval Sobolev lemma without a fake
   computed horizon and preserves all quantifier dependencies.
6. Strict models reject extra fields, broadened truth claims, forged
   mathematics, mutated artifact hashes, and noncanonical artifact order.
7. Canonical JSON rebuilds byte-for-byte and replays from a clean copied root.
8. Proof, research, evidence, bridge, charter, and journal all preserve the
   precise theorem ceiling and next falsifier.

## Acceptance boundary

The packet passes only if it proves a true-3D periodic local trajectory
statement, not merely amplitude algebra at one state. It must simultaneously
say that general time-integrated pressure depletion, endpoint correctors,
fixed-horizon averages, global regularity, finite-time blowup, and the Clay
problem remain open.
