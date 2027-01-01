# B147 Python design

Date: 2026-08-30
Status: implemented restricted-witness certificate

## Boundary

The public builder accepts one `B146TailAllowanceCertificate`. Callers pass
the model; the B147 builder serializes and strictly revalidates it. No launch
field, energy value, cap, pair vector, or outcome is accepted as a raw payload.

## Models

`B147SourceReplayLedger`

- pins B146's schema and mathematical digest;
- derives the squared launch-energy lower bracket;
- derives the dynamic target norm cap and rational component cap; and
- records successful strict predecessor validation.

`EndpointSupportLedger`

- reconstructs `k0`, `lambda`, and the transverse support factor `25/26`;
- stores the exact squared support supremum;
- checks both the minimal rational grid cap and its predecessor; and
- distinguishes a strict, unattained supremum from a maximum.

`TerminalRieszLedger`

- reconstructs `zeta=P_k0 e_x`;
- owns the Hermitian `1/2` covectors at both target signs; and
- checks the full Fourier pairing on four probes spanning the real transverse
  fiber.

`RestrictedPairWitnessLedger`

- enumerates the 32 declared low modes and exact shell counts;
- checks the selected low/partner modes, rates, transversality, and equal
  norms;
- evaluates both ordered B144 bilinear interactions;
- reconstructs the terminal pairing, Hermitian `E` and `D`; and
- derives both Rayleigh coefficients.

`RestrictedWitnessObstructionLedger`

- derives the initial window, heat lower bound, ramp bound, and retention
  bound;
- derives the endpoint `beta` lower bound from those values;
- multiplies by the attached B146 launch-energy bracket; and
- requires a strictly positive gap above the B146 signed cap.

`B147TruthLedger`

- promotes only endpoint support optimality and the fixed-covector scalar-
  energy universal full-state Rayleigh-comparison obstruction;
- leaves multimode dual obstruction and signed improvement false; and
- leaves every trajectory, continuation, arbitrary-data, global, and Clay
  claim false.

`B147SignedEnergyAdjointCertificate`

- fixes the schema, ansatz, and outcome discriminant;
- cross-checks every inherited source field against its consumer; and
- reconstructs a frozen canonical mathematical digest.

## Mutation strategy

The focused suite mutates the selected partner, terminal covector data,
obstruction result, source evidence, and mathematical payload. Every material
mutation must be rejected either by its owning ledger or by the top digest.
The source-lock test freezes the proof, implementation, predecessor theorem,
design, findings, review, and project/type inputs. The test file is sealed by
the external commit and annotated tag because a file cannot truthfully lock
its own current bytes.
