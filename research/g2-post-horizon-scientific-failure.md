# G2 fixed-field post-horizon checkpoint result

Status: final E1 scientific-negative record. The public replay reproduced the
trajectory evidence exactly. The pass-only E2 seal is inapplicable because the
campaign result is negative. Separate independent scans support the primitive
and tail evidence, but the independent verifier did not publish a final
artifact because its third supplement failed the fresh-reintegration tolerance
aggregate.

## Classification

Claim: for the two frozen smooth trigonometric fields and all six frozen
strict-dealiased IFRK4 configurations, all twelve runs completed and every
run-level numerical and resolution gate passed through `T=0.12`. The accepted
iteration-5 field had no qualified positive-to-nonpositive
enstrophy-derivative bracket on the preregistered search interval, so the
event-dependent aggregate gates were not instantiated.

Campaign status: `candidate_scientific_failed`.

Evidence ceiling: E1 public-replayed evidence for two fixed fields, with every
run-level numerical and resolution gate passing. The event-dependent aggregate
refinement gates were not instantiated. Clay door: none. Classification:
calibration reconnaissance.

This result falsifies only the frozen assertion that a qualified accepted-field
enstrophy peak occurs by `T=0.12`. It does not show that the trajectory has no
later peak, that other fields lack peaks, that a continuum cascade is absent,
or that three-dimensional Navier--Stokes solutions are globally regular.

## Frozen authority

| Record | SHA-256 |
|---|---|
| `research/g2-post-horizon-peak-refinement-plan.md` | `08c1f95bc7f3ddddc25896340d5e50f0cd149c301a3156744ee9df79d43e1056` |
| `research/g2-post-horizon-python-design.md` | `f5b97bd3d5ea7ef1c8d03f51abe467dc3296c3886a23c755587d9c61fd1914ad` |
| `research/g2-post-horizon-independent-seal-amendment.md` | `90e87f3901a97879883061fd8d27a05fcb2e3d9502bda46a10af6c5932ec57be` |
| `research/g2-post-horizon-frozen-config.json` | `d36f9dbbc0fde9d8bbd271e5588ed04484f35bc9d16d8c935f320917406e0068` |

The production source revision is
`ff2102cc8b6a2ff260d9fcc5db7d139e73336b7d`. The worktree was clean at launch,
immediately before and after each of the twelve integrations, and at final
publication; the recorded before/after source authorities are identical.

## Original campaign

The original campaign at
`/tmp/ns-g2-post-horizon-original-ff2102c` completed all twelve requested
runs. Its campaign duration was `28688.114974753` seconds with one effective
worker. Every run-level resolution gate passed.

The six accepted-field event searches all returned exactly:

```text
no first positive-to-nonpositive derivative bracket
```

The minimum accepted-field direct enstrophy derivatives on the frozen
`t>=0.015` search interval were:

| Configuration | Minimum derivative |
|---|---:|
| `n48-h0` | `27.188084652858464` |
| `n48-h1` | `27.188084652491682` |
| `n48-h2` | `27.188084652461270` |
| `n96-h0` | `27.188084644223010` |
| `n96-h1` | `27.188084643856342` |
| `n96-h2` | `27.188084643825760` |

All six minima occur at the terminal sample and remain strictly positive.
Consequently the frozen event predicate is false, `aggregate` is undefined,
and the decision is forced to:

```text
all_runs_completed = true
resolution_passed = true
event_passed = false
scientific_signs_passed = false
public_reintegration_passed = false  # not performed in original run mode
status = candidate_scientific_failed
```

For the accepted `n96-h2` trajectory, the terminal `t=0.12` values are:

| Observable | Value |
|---|---:|
| Kinetic energy | `0.5389066425200812` |
| Enstrophy | `44.262115596781996` |
| Direct enstrophy derivative | `27.18808464382576` |
| `chi_cancel` | `0.8979177382868017` |
| `chi_mag` | `0.1043854180898676` |
| `chi_stretch` | `0.0937295185213761` |
| Palinstrophy | `14724.574164547434` |
| Maximum CFL | `0.014437804081311971` |
| Lu--Doering ratio | `9.0491507405739e-9` |
| Radial tail-enstrophy fraction | `1.8001499448847009e-12` |
| Common outer palinstrophy fraction | `1.7219500333281297e-8` |

Across all `13452` native rows, the maximum kinetic-derivative relative error
was `4.176164330400784e-14`, the maximum enstrophy-derivative relative error
was `1.3731162825493355e-14`, the maximum projection error was
`2.822588928510722e-17`, the maximum divergence error was
`3.442390876438744e-17`, the maximum CFL was `0.06716128046968133`, and the
maximum Lu--Doering ratio was `3.8398572050379946e-8`.

Across all `6720` balance prefixes, the maximum kinetic-balance residual was
`1.018390427457964e-11` and the maximum enstrophy-balance residual was
`4.983099587212335e-12`.

## Original evidence identity

| Artifact | SHA-256 |
|---|---|
| Campaign report | `afe825ec4ffaf0e9a87fb372b697c37a9953ee5e7130cda5567f8297e6e6bfc4` |
| Artifact-index file | `28b2197315986ee9c957e0c67c9adc23623be2d08cc9e654f500e831d1c59df3` |
| Indexed artifact tree | `ee07335b0b333c070050eddab4cb26cd8f0bb0dc14551b7731b7af8faade4810` |
| Attempt marker | `78032b42bffaefd7846d14c25e82c36a86473a1261ed0c3b8954b1fef0253287` |

The index contains fifty artifacts. The campaign's own final reload validated
every indexed object, including all twelve retained state files.

## Retained replay infrastructure failure

The first replay attempt stopped after five sealed N=48 children because
untracked Python bytecode appeared in the production worktree during a
concurrent read-only audit. The frozen source-integrity gate rejected this as
`infrastructure_invalid` with the exact message
`untracked source state changed during the attempt`. No numerical discrepancy
was reported and no final replay checkpoint was published.

The failed attempt remains at
`/tmp/ns-g2-post-horizon-replay-ff2102c.partial`; its separately published
infrastructure record is
`/tmp/ns-g2-post-horizon-replay-ff2102c.infrastructure-invalid/infrastructure-invalid.json`
with SHA-256
`ef3747b987ccd75a399b3ea6b92d309e8318caf915d6787f79c6109e6e862e19`.
The generated bytecode was moved without deletion to
`/tmp/ns-replay-invalid-pycaches-20260906T0734`, restoring a clean worktree.
The partial tree is not reused. The replacement replay uses a new destination
and the same frozen numerical environment.

## Public replay

The replacement public replay at
`/tmp/ns-g2-post-horizon-replay2-ff2102c` completed all twelve runs and then
exited with code 0 after atomically publishing and fully reloading its durable
children. Its measured campaign duration was `25006.963418399` seconds with
one effective worker and maximum recorded worker RSS `1115160576` bytes.

All thirty-six deterministic trajectory artifacts -- twelve `states.bin`
files, twelve native ledgers, and twelve balance-prefix files -- have the same
recorded byte counts and SHA-256 hashes as the original campaign. After
removing only replay provenance and resource telemetry, all twelve manifests
and the campaign report are identical to the original. The six event failures
are again exactly `no first positive-to-nonpositive derivative bracket`,
`aggregate` is again null, all run-level resolution gates pass, and the replay
decision is again `candidate_scientific_failed`. The replay report and its
decision both record `public_reintegration_passed=true`.

| Replay artifact | SHA-256 |
|---|---|
| Attempt marker | `9497bf5c4a5d60d74d29efb1d6375b79f900ba3a4fe838fa4fe6948cc5268c44` |
| Campaign report | `6fd0abd1fa4fca4f3d36e978d75a1893facd454683625e18d052231e6471b851` |
| Artifact-index file | `426a015a291c43299c1f9dea7e5cdcecb3b08e036b76c669ee3cbaedf2ff1b57` |
| Indexed artifact tree | `4197717ebe356cf8b9a693a420bd93a3be7751b907c1ba7dd0c861d9c214a8c0` |

The replay correctly binds its `input_checkpoint_tree_sha256` to the original
tree `ee07335b0b333c070050eddab4cb26cd8f0bb0dc14551b7731b7af8faade4810`.
Exactly fourteen replay index entries differ from the original: the attempt,
campaign report, and twelve manifests. Each difference is explained by the
mode change from `run` to `replay`, new attempt identity, input-tree binding,
public-reintegration flag, monotonic timing, memory telemetry, or the resulting
provenance digest. The replay's own strict index/tree reconstruction passed.

This scientifically failed replay is a valid confirmation of the original
negative checkpoint. It cannot instantiate the pass-only E2 seal.

## Independent verification

The base independent-verifier attempt failed before any reintegration on a
one-ulp Simpson summation-order difference amplified by pure relative
comparison of a cancellation-sized balance residual. Its atomic
infrastructure-invalid record is
`/tmp/ns-g2-post-horizon-independent-ff2102c.infrastructure-invalid/infrastructure-invalid.json`,
with file SHA-256
`3f7b3ba0f763140dfa6220e23a7848638e7ff123dbed54bf4b26f91d403f5a42`
and internal failure digest
`79497dd057adf8f14a77bfbdeb3d8a8be8648b6c7dd9cc47d91193568cd5d943`.

The first preregistered supplement repaired only the Simpson arithmetic and
passed all 6,720 balance-prefix comparisons in preflight. Its one-shot process
then exited with code 1 on an ill-conditioned retained-state comparison of
derived identity residuals. The state was identical, and the underlying
physical primitives agreed within two binary64 ulps. No final or hidden partial
was published, and that output path is retired. The retrospective orchestrator
record is
`/tmp/ns-g2-post-horizon-independent-supplement-attempt1-ff2102c.infrastructure-invalid.md`,
SHA-256
`a1f98b192cd99cb9fb5e307d27c0b23a6f595ca161a9648126d1341e459a8dd7`.

Before a second supplement was frozen, a session-derived scan covered all
2,892 retained states. There were zero primitive-scalar and zero discrete-mode
failures. The maximum primitive relative discrepancy was
`6.967416622631325e-14`, and the maximum endpoint-CFL relative discrepancy was
`2.2196067478631017e-16`. Exactly 3,911 derived residual comparisons failed
because their values are at machine zero. The second supplement removes only
those four residual-to-residual equality tests while retaining exact archived
residual reconstruction, the independent identity ceilings, all archived gate
booleans, and every primitive, state, tail, CFL, and reintegration comparison.

The second supplement is bound to plan SHA-256
`af965f334bc669d2f6cc932d87fff02f58439c1cb889395189c9a9a7a2f67ce1`
and wrapper SHA-256
`ebdc935c3fb69fdd42e2dcdbcabb449af55bfedb645ab9ed33fcb341f3ae0853`.
Its session-derived preflight passed twelve archives, 6,720 prefixes, 2,892
retained-state hashes, four diagnostic mutation classes, and twelve
artifact/provenance mutations, followed by a clean hostile review. No separate
durable result artifact was published for either this preflight or the preceding
2,892-state scan; their values are retained as diagnostic provenance, not as an
independent seal.

The second one-shot process nevertheless exited with code 1 during the
accepted-role `n96-h2` reference reintegration at step `217`, time
`0.0135625`. The independent and archived peak-palinstrophy labels were
`(-1,-1,0)` and `(1,1,0)`: opposite labels of the same Hermitian pair, with
the same radius and exactly equal independent modal density
`393.365865052408`. All independently reconstructed scientific tail gates and
pass flags agreed. At the same endpoint, pure-relative comparisons of six
tail fractions between approximately `1e-21` and `1e-27` would also have
reported false discrepancies despite absolute differences no larger than
approximately `2e-30`. No final or hidden partial output was published, and
the second output path is retired. The bound retrospective is
`/tmp/ns-g2-post-horizon-independent-supplement2-attempt1-ff2102c.infrastructure-invalid.md`,
SHA-256
`59830acf7703b0ff2689dd45680844d56fe5222cee67d663861392d20db92a85`.

An exhaustive independent scan of all `1921` accepted-role `n96-h2`
endpoints then found zero mixed-comparator failures, zero non-conjugate mode
mismatches, zero tail-flag mismatches, and zero scientific-tail failures.
There were `738` raw sign-label mismatches, all exactly equivalent under
`k~-k`. With denominator floor `1e-12`, the largest mixed error across the six
tail fractions was `6.15942594796566e-13`, below the frozen `1e-9` ceiling.
The scan result is
`/tmp/g2-independent-repair-v3-tail-scan-afbb2db4.json`, SHA-256
`872c456851e158dfbc53f3970e8c61e6b360ce58c3b7508d4248ccf4509f2db0`.

The third supplement canonicalizes peak labels modulo `k~-k` and applies that
mixed floor only inside the two fresh `n96-h2` reference reintegrations. All
`2892` archived retained-state comparisons remain raw-mode and pure-relative.
Its wrapper SHA-256 is
`48547a9ed5ef6cb6528228c79b666e00706a7ca1730f194d23068ebbef58c1ae`;
after hostile review corrected a documentation overstatement, its final plan
SHA-256 is
`74cc6308b9f6541afdf7c1a6640bfcfd7b908910f99faa211fe2ff5d0fe8148c`.
The corrected preflight passed, and the one-shot run was launched exactly once.
Both role-specific reintegrations returned, but the pair-level gate then raised
`independent reference reintegration mismatch`. The wrapper did not persist the
two returned audit objects before raising, so this attempt cannot identify the
failed role or maximum from its filesystem evidence. No final or hidden partial
output was published. The bound infrastructure-invalid retrospective is
`/tmp/ns-g2-post-horizon-independent-supplement3-attempt1-ff2102c.infrastructure-invalid.md`,
SHA-256
`7b6cd0f7cf4652cf69d1aa795cb3c45b66eeec8acda8d5b482284142572f8df2`.

This is an independent-verification failure, not a scientific pass. It leaves
the exact public replay and scoped diagnostic scans intact, but supplies no
independent seal. A diagnostic-only accepted-role reintegration was launched
solely to recover the discarded audit maximum. It was interrupted without a
returned audit object after documentation-only changes made the checkout dirty,
so no value from that process is evidence. Even a completed diagnostic could
not retroactively publish the third supplement or alter this record's E1
ceiling.

## E2 disposition

The E2 seal schema is deliberately pass-only. The campaign decision is
`candidate_scientific_failed`, so no E2 seal is eligible regardless of the
independent-verifier outcome. No E2 seal is attempted and no artificial
`infrastructure_invalid` E2 artifact is manufactured. The durable result is
the exact public-replayed scientific-negative campaign at E1, with the failed
independent attempts retained as limitations rather than hidden.

## Next falsifiable checkpoint

The failed horizon cannot be extended retrospectively. Any later-time run must
have a new frozen preregistration. The first permitted action is a separately
labeled low-cost reconnaissance used only to locate a plausible event window;
it cannot inherit the present evidence tier or be reported as confirmation.
A subsequent refinement campaign must freeze its new horizon, selection rule,
grid and timestep hierarchy, tail gates, and falsifier before inspecting its
own target outputs.

The theorem-level route remains separate. Finite DNS can test one or a few
candidate cascade passages; Door D requires one exact smooth periodic
trajectory with an infinite accumulating sequence and a cutoff-uniform bridge
to loss of a critical regularity norm.
