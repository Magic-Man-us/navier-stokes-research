# G2 Gate 8B v1 production evidence invalidation

## Decision

G2 Gate 8B v1 is **invalid as calibration evidence**. Its one authorized
production command ran once and returned exit code `0`, and the retained report
contains a mechanically passing scientific verdict. The published canonical
checkpoint nevertheless fails the mandatory unmodified public replay before
numerical reconstruction. Gate 8B therefore did not pass.

Classification: `infrastructure_invalid`. Scientific conclusion: none. The
embedded passing verdict must not be promoted, relabeled, or used to authorize
an optimizer.

This record is about E2 calibration infrastructure. It proves no continuum
theorem and applies to no Clay door.

## Frozen authority and execution

The reviewed production source commit `C` was
`d51ee3641769ed0cd729b90a3b0b6fb1ddd4dfe8`. The final-literals Amendment 8
file has SHA-256
`3b0c2ac271c3e3b81c252afc5ab265425302a5b6db74af16da68cfd24ff984f2`;
its sole canonical JSON payload has SHA-256
`fc8c76217da21edb5e2aa6bc95e37fe42b372ab54b77793bd3dbafa2d728c107`.

The post-`C` authorization manifest `M` has SHA-256
`25e3fa6bf07e9f0a5dc37bc898e4fb2e27a52a93790ca411fb13c4555d03cbc7`.
Two fresh renders produced identical 1,326,215-byte raw tag messages with
SHA-256
`35a538bfc1aabbe308860b010ba172a2b7378b9369910b9e0c4c3067f0cd1468`.
The sole strict annotated tag object `T` is
`1c843e4145a2cde14960382f4901be553bf00b73`; it peels to `C`. The exact
68-file source closure has SHA-256
`f959064931edc914e6d7b23fe88c591ff8e965e69c61041b8641e64e3d0fea09`.

Two independent hostile pre-ref reviews returned GO before the canonical ref
was installed. The first reviewer reported an aggregate SHA-256 over 14 sorted
temporary evidence-file path-and-hash records; it is not itself a retained-file
hash. The second reviewer retained a Markdown audit file. Their reported
digests are:

| Review | SHA-256 |
|---|---|
| pre-ref authority review 14-record aggregate | `e5672ccf6d5bcbeca026708f83cd236e30cde7f5cec650528ab4ed5665ee5db9` |
| pre-ref literal review | `625416885243fb41965cd844cdac304ee0108ebf0d3f3aee3a1bd491e9b7b59b` |

The exclusive marker records start time `2026-09-04T13:24:54.962096Z`. The
exact command was invoked once, without retry:

```text
env -u VIRTUAL_ENV UV_CACHE_DIR=/tmp/ns-g2-uv-cache OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/ns-persistence-g2-adjoint-manifold-v1-pycache uv run --no-sync python -m ns_persistence.experiments.g2_adjoint_manifold --output-directory research/runs/g2-adjoint-manifold-v1
```

It returned exit code `0` and atomically published the canonical checkpoint.
The command must never be invoked again.

## Retained bytes

The six production artifacts are preserved unchanged. No invalidation file is
placed inside the canonical checkpoint directory.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `research/runs/g2-adjoint-manifold-v1-attempt.json` | 2,219 | `bb17242ea1b752b99dfff6250e9ff6da74003c8ab3494994ba3a563bcc2ecb6e` |
| `g2-adjoint-manifold-v1-config.json` | 2,401 | `b727fb4b3fde40b749c38a122cd0dc40949d9e17945fdc5996cacaf47ec899ba` |
| `g2-adjoint-manifold-v1-fixtures.npz` | 15,731,460 | `f4115ab507af28f3c83ff99df1c9ed7ed5a47c26d554c2efc6601eaafe3f7efd` |
| `g2-adjoint-manifold-v1-ledger.md` | 349,735 | `751bc49b6120775c42103382547ae7ec73b70ee20c37b997e466448b08fc0fd9` |
| `g2-adjoint-manifold-v1-report.json` | 5,564,989 | `447999e7c405b4cc1e70b1aeb2e6b600d37b109714774e55e0155b9af3c63c79` |
| `g2-adjoint-manifold-v1-results.npz` | 245,419,778 | `6005463620285dd9e52be657ecb4a3ee3d388fc9467cd7ce6f6c6d933fcab7a1` |

The report's embedded payload SHA-256 is
`3e6e16c9126d7e9ab8532f34ba7b9c1681887ee5ce944bc17ca04ff08046ef7e`.

## Preproduction verification

Candidate `C` passed both hostile source reviews. Its complete canonical Gate
8B test invocation passed `206` tests in `2429.11` seconds; the transcript
SHA-256 is
`0ea2232d1024d40f9a7af6542d4976fdfcbbef75deb4c3a232ad3d90dc2540ce`.
An earlier verifier invocation used the pytest console launcher instead of the
frozen package-bootstrap launcher. The runtime guard correctly rejected six
replay tests, leaving `200` passes. That rejected transcript has SHA-256
`08a5762ac820a84f452ae4922ee4d3a25067f8c513da578c40a504d29d4b99bb`;
it is negative guard evidence, not a failed candidate test run.

The adjacent eight-file solver suite passed `156` tests. The exact Gate 8A
regression passed `119` tests, and the isolated retained Gate 8A audit again
verified all 34 source locks, all six artifacts, and `replay: true`. Ruff,
formatting, and repository-wide mypy over 392 source files passed. None of
these preproduction checks exercised a real staging-to-canonical publication
followed by public replay.

## Postproduction replay failure

The first unmodified public replay strict-loaded the retained files and then
failed before archive or numerical reconstruction with:

```text
RuntimeError: source checkout changed during Gate 8B execution
```

The mismatch is exact. The retained `final_snapshot` was captured before
publication and contains four status entries below the private staging path
`.g2-adjoint-manifold-v1-stage-u50f408h`:

```text
g2-adjoint-manifold-v1-config.json
g2-adjoint-manifold-v1-fixtures.npz
g2-adjoint-manifold-v1-ledger.md
g2-adjoint-manifold-v1-results.npz
```

After atomic publication, those files exist below the canonical checkpoint
path. `_actual_g2_adjoint_replay_owned_paths()` returns only the marker and the
canonical checkpoint for a public replay. Consequently
`require_unchanged_g2_adjoint_source_state()` excludes the canonical paths
from the live status but does not exclude the historical staging paths from
the recorded status. The exact comparison is four recorded entries versus no
live entries.

The recorded status after the current owned-path exclusion has SHA-256
`6c307ad85567cc0901c308f8cfa3cd931262a4668eeb7d59e63a22f168c7b289`;
the live status after that exclusion is empty, with SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
Revision, detached state, authorization tag, and every source-closure member
are equal. A read-only diagnostic added the strictly validated, live-absent
historical staging prefix to the shared exclusion tuple and made the two
snapshots equal. Because the path was absent live, that diagnostic did not
exercise the hostile recreated-staging case. Its evidence SHA-256 is
`02fd021e6af0668109f7fad181c1cab39c95db4eba8c2707621b322d739a428a`.

This is not harmless presentation drift. Public replay is a mandatory Gate 8B
condition and was the promised way to audit production without rerunning the
one-shot command. A report cannot certify its own replayability.

## What remained intact

Both postproduction auditors returned NO-GO for v1 while independently
confirming all byte-level integrity checks. Their evidence hashes are:

| Audit | SHA-256 |
|---|---|
| postproduction authority audit | `08dcc85c9ccb24ea426bbd01217f84caff9b3ec261d61411afef979cc1aba086` |
| postproduction literal audit | `d007f6429c2f87536c76ce4775f407d23867f27bf717695b4669fb029190d016` |

The artifacts are regular nonsymlink files. Their canonical JSON, stored NPZ,
and Markdown encodings, support hashes, payload digest, authorization binding,
68 source hashes, and object/ref identities all pass. The tracked checkout at
`C` remained clean during both audits; the only untracked paths were the six
retained production artifacts. The private staging directory and canonical
alternate pycache path are absent. The authorization tag remains installed
and unchanged.

A diagnostic-only in-memory replay added the one validated, live-absent
historical staging prefix to the shared exclusions and then completed the full
reconstruction. It regenerated the archives, numerical graph, evidence,
trajectory digests, verdict, 3,346-row ledger, ledger text, and payload. It
found all 3,209 mandatory gates positive and no second defect. The narrowest
margin was `9.791554068929708e-13` at
`g2-adjoint-dt-2p5e-4:unit_shear_target`. The three retained terminal
enstrophies were:

```text
101.35506286875147
101.35506286886894
101.3550628688767
```

That diagnostic explains the failure and supports artifact preservation. It
is not the registered public replay and cannot turn v1 into a pass.

## Test and review gap

The preproduction replay tests used one of two non-production shapes:

1. a synthetic retained checkpoint whose path remained a private staging path;
2. a mocked publication/replay boundary that did not execute the real atomic
   staging-to-canonical transition followed by the public replay API.

Neither test captured a final snapshot under a real staging name, atomically
published it to the canonical directory, and then replayed it from that new
identity. The source and evidence reviews checked path containment and
publication races but did not require this end-to-end transition. That is why
206 tests and two pre-ref reviews could pass while the published artifact did
not.

## Disposition and v2 requirements

V1 is retired. Preserve `C`, `F`, `M`, `T`, the canonical authorization ref,
the marker, and all checkpoint bytes. Do not delete, overwrite, retry, or
relabel them. No optimizer plan is authorized by v1.

A separately preregistered v2 is required. It must use new schema identities,
run ID, output directory, marker, staging prefix, pycache path, authorization
tag/ref, final-literals object, source commit, manifest, and tag object. It
must retain and hash this invalidation record and all six v1 artifacts.

The minimal repair is asymmetric:

1. validate the recorded historical staging directory as the exact retained
   provenance path and require that it is currently absent;
2. remove that historical staging prefix only from the recorded final status
   when replaying a canonical checkpoint;
3. do not exclude it from live status, so recreation of the historical staging
   path is detected rather than hidden;
4. add a production-faithful test that captures real staging status, atomically
   publishes, and successfully replays the canonical checkpoint;
5. add a hostile counterpart that recreates the historical staging path and
   must fail before archive reads or numerical reconstruction;
6. retain every v1 scientific fixture, schedule, identity, threshold, and
   nonclaim unchanged unless an additive reviewed amendment gives an
   independent reason to change it; and
7. repeat the complete F/C/M/T construction, test suite, Gate 8A regression,
   pre-ref reviews, exclusive authorization, one production invocation, and
   two postproduction public replays.

## Claim boundary and falsifier

Claim: Gate 8B v1 produced internally coherent retained bytes but failed its
mandatory postpublication public replay because recorded staging paths were
not normalized at the canonical replay boundary.

Status: proven infrastructure invalidation. Evidence level: E2 infrastructure
audit. Clay door: none. Classification: calibration infrastructure.

Missing implications remain the Gate 8B calibration itself, a validated
optimizer, reproduction of the finite-time extreme-vortex scaling, continuum
control, infinitely many generations on one smooth trajectory, and every Clay
quantifier.

V2 is falsified if canonical replay needs a caller monkeypatch; if a recreated
historical staging path is excluded from live status; if any v1 path is reused
or overwritten; if the exact staging-to-canonical transition is mocked rather
than executed in the decisive test; if either postproduction public replay
fails; or if any report status is promoted despite a replay discrepancy.
