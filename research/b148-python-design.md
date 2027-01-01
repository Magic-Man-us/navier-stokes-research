# B148 Python design

Date: 2026-08-30
Status: implemented exact selected-pair obstruction and cubic-family boundary

## Boundary

The public builder accepts a complete `B147SignedEnergyAdjointCertificate` and
the exact frozen B56 launch field. It strictly JSON-revalidates B147 and checks
the launch's 44-mode coefficient digest before deriving the two absent partner
modes. No energy bracket, target cap, witness coefficient, or outcome is
accepted from the caller.

## Models

`B148SourceReplayLedger`

- pins B147's schema and mathematical digest;
- pins the complete B56 coefficient-field digest and support count;
- derives the launch-energy lower bracket and B146 signed cap; and
- records absence of `r1` and `r2` from the launch.

`QuadraticNormalFormLedger`

- reconstructs the target pair and its heat rate;
- stores `q` and `g` as exact rational heat atoms;
- evaluates the heat-atom ODE exactly; and
- separates full-fiber cancellation from launch-endpoint vanishing.

`CubicWitnessLedger`

- evaluates both ordered inner interactions through B144's bilinear map;
- evaluates both ordered outer interactions;
- reconstructs `1690 lambda^2` through the B147 terminal pairing; and
- fixes the physical Hermitian normalization.

`SelectedPairStorageObstructionLedger`

- reconstructs the maximal integer physical witness inside the attached
  energy ball;
- derives its exact energy, enstrophy, cubic remainder, and Rayleigh ratios;
- derives every rational factor in the beta lower comparison;
- directly checks that the low-mode retention witness creates no storage
  residual; and
- requires a strictly positive exact gap above the B146 threshold.

`CubicFamilyWitness` and `InfiniteCubicBoundaryLedger`

- replay the family at `n=-2,1,2` through the exact B144 bilinear map;
- encode the all-index transversality identities and heat polynomial;
- own the degeneracy `A_1=A_-2` and the incompatible rate `A_2`;
- reconstruct the selected `h` heat atoms and ODE;
- distinguish the hypothetical `-8h` common-coefficient conflict from the
  actual omitted coefficient `g`; and
- keep the complete infinite cubic tail explicitly unowned.

`B148TruthLedger`

- promotes only the finite pair identity, the selected ansatz obstruction,
  the selected cubic heat-block coefficient identity, and the infinite
  nonzero family; and
- leaves every tail, improvement, trajectory, continuation, global, and Clay
  claim false.

`B148DegreeThreeStorageCertificate`

- fixes the narrow outcome discriminant
  `selected_pair_quadratic_storage_scalar_energy_obstruction`;
- cross-checks inherited energy and threshold fields against their consumer;
  and
- reconstructs a frozen canonical mathematical digest.

## Mutation strategy

The focused suite mutates the launch source, launch field, `q` atom, physical
cubic remainder, family heat polynomial, direct cubic coefficient,
infinite-tail truth, degree-three promotion truth, and outcome, then requires
strict rejection. It also verifies strict JSON round-trip stability and the
frozen mathematical digest. Source hashes freeze the theorem, implementation,
test design, findings, hostile review, preflight, and transitive
B144/B147/B56 evidence. The B148 test file itself is sealed by the external
commit and annotated tag because a file cannot lock its own mutable bytes.
