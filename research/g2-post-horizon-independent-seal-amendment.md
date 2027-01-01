# G2 post-horizon independent verification and E2 seal amendment

Status: frozen additive preregistration before production release and before
any post-horizon numerical trajectory.

Date: 2026-09-05.

## Parent identities and data boundary

This amendment supplements, and does not rewrite, the frozen post-horizon
plan or implementation design:

| Parent | Frozen identity |
| --- | --- |
| peak/refinement plan | `08c1f95bc7f3ddddc25896340d5e50f0cd149c301a3156744ee9df79d43e1056` |
| Python design | `f5b97bd3d5ea7ef1c8d03f51abe467dc3296c3886a23c755587d9c61fd1914ad` |
| base commit | `ac375e0b8fe1f8c2567b902c7ca9d5fd8ffce31e` |

No post-horizon trajectory was run, inspected, summarized, or otherwise
observed before the literals and rules in this amendment were chosen. The
sealed `T=0.015` result and the feasibility estimates already named by the
parent plan are the only trajectory evidence used.

If this amendment conflicts with a parent document, the stricter rule governs
release. It may narrow when a status can be sealed, but it cannot change the
equations, inputs, run matrix, horizon, event, observable, refinement, tail,
or scientific gates frozen by the parent plan.

## Candidate and final status semantics

The primary `run` command produces an original campaign and a
`candidate_status`. The candidate status applies the parent's numerical
precedence but is not a released E2 status:

```text
candidate_resolution_inconclusive
candidate_scientific_failed
candidate_scientific_passed
```

An original campaign cannot contain `final_status`, cannot claim E2, and
cannot call itself sealed. A public replay report and an independent report
are also verification inputs, not final scientific results.

The final pass-only seal is the only artifact permitted to contain

```text
final_status = scientific_passed
evidence_tier = E2
```

It exists only when the original campaign has
`candidate_scientific_passed`, the full public replay passes, the independent
verification passes, and every cross-artifact identity below agrees. A
candidate failure or inconclusive result remains durable under its candidate
label and cannot instantiate the pass-only seal. Infrastructure failure is a
fourth, non-scientific outer outcome as specified below.

## Source closure and launch authorization

Before the first new hierarchy step, each command persists a typed source
snapshot containing:

- the exact HEAD commit and proof that it descends from the frozen base commit;
- the parent plan and design hashes and this amendment's committed hash;
- the committed primary implementation, primary tests, independent
  implementation, independent tests, and frozen configuration hashes;
- canonical Git status bytes and the hash of every dirty path;
- all five authoritative input hashes from the parent plan;
- the exact command, numerical environment, and requested/effective workers.

The production run is unauthorized if the plan, design, amendment,
implementation, tests, or configuration is untracked, modified, staged but
uncommitted, or absent from HEAD. Other pre-existing dirty paths are permitted
only when their status and bytes are recorded and remain unchanged. The
runner recomputes the complete source snapshot before each worker launch and
before final publication. Any change makes the attempt
`infrastructure_invalid`; no later result can repair it.

The monotone new-hierarchy-step counter remains zero until source closure,
the five authority checks, the sealed old diagnostic replay, both field
transfers, every initial-state preflight, the resource preflight, and the
durable attempt marker have passed.

The five authoritative identities remain exactly:

| Role | Required SHA-256 |
| --- | --- |
| N=24 reconnaissance result | `dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b` |
| N=48 fixed-field reevaluation result | `a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db` |
| N=48 trajectory diagnostic result | `2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69` |
| initial N=48 integrated state | `4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d` |
| accepted iteration-5 N=48 integrated state | `f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa` |

## Public replay boundary

The public `replay` command takes the original checkpoint tree digest as an
input identity and reintegrates the exact canonical twelve-run hierarchy:

```text
n48-h0, n48-h1, n48-h2, n96-h0, n96-h1, n96-h2
```

with the initial role before the accepted iteration-5 role in every
configuration. It repeats the source closure and all five authority gates.
It recomputes every native step, all four RK stages and the terminal CFL,
every native scalar row, every even Simpson prefix, every retained common
state, all tail and modal gates, all 241 shared-state comparisons for both
roles, event selection, aggregate arithmetic, status, file digest, and
artifact-tree digest.

Coverage other than the exact twelve ordered run IDs is not a full replay and
cannot be used by the E2 seal. A retained failed prefix must reproduce the
same valid prefix, attempted step, failure phase, and failure kind and must
not integrate beyond that failure.

The public replay preserves the parent's rule: discrete input fields and
their hashes are byte-identical; scalar reconstruction uses only the parent's
frozen tolerances. This section does not loosen any parent numerical gate.

## Genuinely independent verifier boundary

The independent verifier is a separate module, test file, command, process,
and report. It may share NumPy, Pydantic boundary types, the numerical
bootstrap, and the committed frozen configuration artifact. It must not
import or call:

- the primary post-horizon experiment module;
- `FixedStepIntegratingFactorRK4` or its internal step function;
- `SpectralOperators` or the primary projection, RHS, diagnostic, tail,
  event, Simpson, refinement, aggregate, status, artifact-comparison, or
  replay helpers;
- a serialized primary derived value as a substitute for recomputation.

The verifier independently implements the strict Fourier mask, Leray
projection, collocation nonlinearity, fixed-step IFRK4 update, Fourier and
physical diagnostics, Simpson arithmetic, tail arithmetic, Hermite event,
refinement rows, aggregate conjunction, and status reconstruction. An import
graph test and a primary-helper mutation test enforce this boundary.

The independent trajectory coverage is exactly these two ordered runs:

```text
g2-post-n96-h2-initial_optimizer_field
g2-post-n96-h2-accepted_iteration_5_field
```

Both start from the authoritative N96 projected input bytes at `t=0`, use
`dt=0.0000625`, and run all 1,920 steps through `T=0.12`. The verifier also
reads the original twelve-run primitive ledgers and independently recomputes
all event, observable, refinement, sign, shared-state, and final aggregate
arithmetic. It never trusts the original derived rows or pass flags.

### Independent comparison tolerances

For finite scalars, define

```text
rel(a,b) = abs(a-b)/max(abs(a),abs(b),1e-30).
```

For Fourier states, define

```text
rel_state(a,b) = ||a-b||_2/max(||a||_2,||b||_2,1e-30).
```

The independent report passes only when all of these hold:

- every retained N96/h2 Fourier state for both roles has
  `rel_state <= 1e-9`;
- every finite native scalar for both roles has `rel <= 1e-9` at every native
  endpoint;
- each of the four RK-stage CFL values and the terminal CFL has
  `rel <= 1e-9` at every attempted step;
- independently reconstructed Hermite `E_star` has relative error `<=1e-9`;
- independently reconstructed Hermite `t_star` has absolute error `<=1e-8`;
- discrete indices, mode triplets, tie decisions, `None` locations,
  discriminators, failure locations, gate booleans, and ordered name sets
  agree exactly.

The native scalar comparison set is exactly:

```text
kinetic_energy
enstrophy
helicity
palinstrophy
signed_stretching
positive_stretching
negative_stretching
absolute_stretching
strain_frobenius_maximum
chi_magnitude
chi_cancellation
chi_stretch
kinetic_derivative_fourier
kinetic_derivative_direct
enstrophy_derivative_fourier
enstrophy_derivative_direct
kinetic_derivative_relative_error
enstrophy_derivative_relative_error
stretching_reconstruction_relative_error
chi_product_relative_error
projection_relative_error
hermitian_relative_error
divergence_relative_error
zero_mean_maximum
outside_dealias_mask_maximum
maximum_stage_cfl
lu_doering_ratio
radial_tail_enstrophy_fraction
exterior_ball_enstrophy_fraction
buffer_enstrophy_fraction
buffer_palinstrophy_fraction
common_outer_enstrophy_fraction
common_outer_palinstrophy_fraction
```

Defined entries use the scalar relative tolerance. `None` entries must agree
exactly. Step index, physical-time index, retained-state presence, modal peak
triplets, and gate flags must agree exactly. The event tolerances apply
separately in addition to the scalar comparison. Equality with a ceiling
passes; a value above a ceiling fails. A nonfinite comparison is a
verification failure, not a missing value.

## Exact observable registry

The aggregate registry contains exactly 38 base rows. `peak-time` has kind
`peak_time`; every other base row has kind `smooth`. Their canonical order is:

```text
peak-time
peak-enstrophy
peak-amplification
postpeak-decay
anchor-enstrophy-advantage
terminal-enstrophy-advantage
initial-kinetic-energy-fixed
initial-enstrophy-fixed
initial-helicity-fixed
initial-palinstrophy-fixed
initial-stretching-fixed
initial-kinetic-energy-terminal
initial-enstrophy-terminal
initial-helicity-terminal
initial-palinstrophy-terminal
initial-stretching-terminal
fifth-kinetic-energy-fixed
fifth-enstrophy-fixed
fifth-helicity-fixed
fifth-palinstrophy-fixed
fifth-stretching-fixed
fifth-kinetic-energy-terminal
fifth-enstrophy-terminal
fifth-helicity-terminal
fifth-palinstrophy-terminal
fifth-stretching-terminal
decomposition-stretching-fixed
decomposition-viscous-fixed
decomposition-enstrophy-fixed
decomposition-stretching-anchor
decomposition-viscous-anchor
decomposition-enstrophy-anchor
decomposition-stretching-decay
decomposition-viscous-decay
decomposition-enstrophy-decay
decomposition-stretching-terminal
decomposition-viscous-terminal
decomposition-enstrophy-terminal
```

The optional chi registry is all or none. When defined, it adds exactly nine
rows of kind `chi` in this order:

```text
chi-cancel-fixed
chi-cancel-anchor
chi-cancel-decay
chi-magnitude-fixed
chi-magnitude-anchor
chi-magnitude-decay
chi-cancel-mean
chi-magnitude-mean
chi-mean-difference
```

Thus a defined-chi aggregate has exactly 47 unique rows. If either required
chi quantity is `None` at any native endpoint used by a named contrast or
average, the aggregate has exactly the 38 base rows, zero chi rows, zero chi
summaries, and one typed `chi_failure` identifying the first failing
configuration, role, step, and quantity. It is
`candidate_scientific_failed` only after every infrastructure and resolution
gate passes. No value may be omitted, imputed, shortened, or changed to zero.

Raw `S_plus`, `S_minus`, `S_abs`, `G_inf`, and `chi_stretch` remain native
diagnostic primitives. They do not add promoted aggregate rows.

## Durable infrastructure-invalid outcome

Every command has one outer discriminated attempt envelope. A valid campaign
or verification report occupies its success branch. Any source, authority,
schema, process, resource, clock, filesystem, serialization, digest, replay,
independent-verification, fsync, or publication failure occupies an
`infrastructure_invalid` branch containing:

- attempt and command identity;
- source snapshot and authority hashes established before failure;
- failure phase, kind, message, and monotonic time;
- requested/effective workers, observed PIDs, and available resource
  measurements;
- every already sealed child artifact identity;
- the staging path state without treating it as scientific evidence.

The failure envelope is written to a unique sibling path outside the
scientific checkpoint, file-fsynced, directory-fsynced, and atomically
published with no-replace semantics. Failure before a complete source or
resource snapshot records the unavailable fields explicitly rather than
inventing values. It contains no candidate or final scientific status.

## Publication and artifact-tree identity

Worker and campaign publication use a true same-filesystem atomic no-replace
operation. A pre-existing partial or destination path, including one created
between preflight and rename, is `infrastructure_invalid`; it is never
overwritten, removed, merged, or reused. Plain `os.replace` does not satisfy
this rule.

Each original, replay, and independent output has a typed artifact index. Its
tree digest is SHA-256 of the canonical index payload followed by every child
path, byte count, and SHA-256 in ascending path order. Each index binds its
attempt marker, source snapshot, configuration, reports, native ledgers,
state files, failure files, and manifests. All files and directories are
fsynced before the no-replace publication.

## Pass-only E2 seal

The final seal has this minimal strict schema:

```text
G2PostHorizonE2Seal
  payload
    schema_version = g2-post-horizon-e2-seal-v1
    run_id
    final_status = scientific_passed

    plan_sha256
    design_sha256
    amendment_sha256
    frozen_config_sha256
    head_commit
    source_snapshot_before_sha256
    source_snapshot_after_sha256
    source_files[] = (role,path,byte_count,sha256)
    dirty_paths[] = (status,path,byte_count,sha256)
    authoritative_inputs[] = (role,sha256)

    original
      checkpoint_tree_sha256
      attempt_marker_sha256
      campaign_report_sha256
      artifact_index_sha256
      source_closure_sha256
      head_commit
      frozen_config_sha256
      authoritative_inputs_sha256
      canonical_run_ids = exact ordered twelve
      candidate_status = candidate_scientific_passed

    public_replay
      input_checkpoint_tree_sha256
      attempt_marker_sha256
      replay_report_sha256
      artifact_index_sha256
      source_closure_sha256
      head_commit
      frozen_config_sha256
      authoritative_inputs_sha256
      canonical_run_ids = exact ordered twelve
      coverage_count = 12
      passed = true

    independent
      input_checkpoint_tree_sha256
      attempt_marker_sha256
      verifier_source_sha256
      verifier_tests_sha256
      report_sha256
      artifact_index_sha256
      source_closure_sha256
      head_commit
      frozen_config_sha256
      authoritative_inputs_sha256
      canonical_reference_run_ids = exact ordered N96/h2 pair
      reference_reintegration_passed = true
      aggregate_recomputation_passed = true
      implementation_independent = true

    provenance_rows_sha256
    evidence_tier = E2
    scientific_ceiling = resolution_stable_spectral_evidence_for_two_fixed_ifrk4_families
    clay_door = none
    classification = calibration_reconnaissance
    eta_tau_sigma = undefined

  seal_sha256
```

`seal_sha256` is the SHA-256 of the canonical strict JSON encoding of the
payload. The seal validator reconstructs every field and requires:

1. identical plan, design, amendment, configuration, HEAD, source-file,
   dirty-path, and authoritative-input identities across the original,
   replay, and independent attempts;
2. equal before/after source snapshots for every attempt;
3. both verification reports to name the original checkpoint-tree digest;
4. exact twelve-run original and replay coverage and exact two-role N96/h2
   independent trajectory coverage;
5. matching original and replay numerical identities under the parent replay
   rules;
6. a passing independent comparison under this amendment's tolerances;
7. independent aggregate arithmetic equal to the public replay aggregate;
8. the exact 38-row or 47-row observable branch;
9. the mandatory provenance and G2 run rows from the parent plan;
10. the unchanged scientific ceiling and truth boundary below.

No unbound boolean can satisfy a dependency. Every passing boolean is backed
by a named report digest and artifact-tree digest. The seal itself is
file-fsynced and directory-fsynced and published by atomic no-replace rename.

## Falsifiers

The amendment fails closed if any of these occurs:

- source closure is absent, changes during an attempt, or does not include
  committed implementation, tests, verifier, and configuration;
- the new-step counter advances before the durable marker and all preflights;
- the primary command publishes E2 or a final status directly;
- public replay covers fewer than twelve runs, skips a native endpoint or RK
  stage, or does not reproduce a retained failed prefix;
- the independent verifier imports a forbidden primary numerical helper,
  covers other than the exact N96/h2 pair, or omits aggregate recomputation;
- any independent state, scalar, CFL, event-enstrophy, or event-time
  comparison exceeds its frozen tolerance;
- the observable registry is not exactly the 38-row base plus either all nine
  chi rows or none under the typed undefined-chi branch;
- an infrastructure failure is represented as a scientific failure,
  inconclusive result, or successful partial campaign;
- any artifact is published with overwrite semantics or without its required
  digest and fsync chain;
- the final seal does not bind the original, replay, and independent trees to
  the same HEAD, configuration, sources, authorities, and original checkpoint;
- any output exceeds the scientific ceiling below.

Repair after any falsifier requires a new attempt. Changing a numerical or
selection literal after observing post-horizon output requires a new
preregistration rather than a revision of this amendment.

## Unchanged scientific ceiling

The strongest permitted conclusion remains:

```text
Claim: two named smooth trigonometric initial fields have a resolution-stable
       family of strict-dealiased IFRK4 approximations through a qualified
       Hermite-estimated interior enstrophy event, with the reported balance
       and cancellation diagnostics.
Status/evidence ceiling: E2 resolution-stable spectral evidence.
Clay door: none.
Classification: calibration reconnaissance.
```

This amendment does not create continuum convergence, a causal pressure
mechanism, a cascade generation, singularity evidence, a regularity estimate,
or a Clay result. `eta`, `tau`, and `sigma` remain undefined.

## Self-audit against the frozen parent plan

| Parent requirement | Amendment effect |
| --- | --- |
| No post-data selection | Records that no post-horizon output was observed and changes no numerical literal |
| Exact inputs, equations, hierarchy, horizon, and event | Unchanged |
| Four-way status precedence | Preserved; candidate labels prevent premature E2 release and infrastructure-invalid remains non-scientific |
| Full public reintegration | Preserved and bound to exact twelve-run coverage |
| Independent two-reference calculation | Made executable with a separate implementation and exact comparison tolerances |
| Aggregate observables | Frozen as the exact 38-row base and all-or-none nine-row chi branch |
| Durable evidence | Strengthened with source snapshots, typed artifact indexes, tree digests, and pass-only seal |
| Atomic publication | Strengthened from an existence precheck to true no-replace publication |
| Mandatory provenance row | Required by the final seal |
| E2 and Clay scope | Unchanged: E2 calibration evidence, Clay door none |
