# B145 exact second-feedback certificate design

Date: 2026-08-30
Status: implemented certificate contract

## 1. Dependency and API

The production builder accepts the exact B96 center and B116 residual plus a
positive execution worker count. It imports the sealed B144 exact Fourier and
Duhamel primitives from the repository, never from `/tmp`. The B144 module,
proof, test, and mathematical digest are frozen dependencies.

The worker count controls execution only. It is excluded from every Pydantic
ledger and from the mathematical digest, so the same exact inputs produce the
same certificate on different hardware.

## 2. Complete reverse ancestry

For each target sign and every outer center mode `p2`, set `q1=k-p2`. For
every inner center mode `p1`, retain `q0=q1-p1` exactly when it belongs to the
complete residual support. The positive and negative source cores are built
separately, transformed exactly, and then shared read-only with forked
workers.

Each worker owns one `(target,q1,p2)` packet. It reconstructs the complete
inner source at `q1`, applies exact Duhamel, evaluates both outer rotational
orders, and returns a strict Pydantic contribution model. The parent aggregates
equal target rows exactly in deterministic task order.

The positive 658-row intermediate ledger freezes every per-`q1` mode,
outer mode, active inner-mode-pair count, raw interaction count, aggregated
inner-source count and digest, Duhamel row count and digest, outer raw count,
and partial outer-source count and digest.

## 3. Structural replay

The builder runs the same target-derived algorithm for `k0` and `-k0`. It
must prove exact conjugacy of the positive and negative outer sources and
second responses, not merely infer it. Both must be transverse. Missing one
target, one center row, one source ancestor, or one ordered interaction is a
certificate failure.

## 4. Endpoint checks

The depth-two response is evaluated from its exact exponential-polynomial
normal form with B144's 90-digit outward contexts. The original outer forcing
is independently integrated at 150 digits and must lie inside every component
interval.

The combined prefix is rebuilt by exact linearity from the forcing

```text
g_k0 + [DN(a)y0]_k0 + [DN(a)y1]_k0.
```

The certificate applies Duhamel to that aggregate, evaluates it outward, and
also performs an independent 150-digit direct forcing-kernel evaluation. This
binds the sealed B144 prefix to the new depth-two result without trusting an
unchecked endpoint addition.

## 5. Strict models and truth boundary

All persisted ledgers are strict frozen Pydantic-v2 models with unknown fields
forbidden and instance revalidation enabled. Validators reconstruct:

- the target and horizon;
- the sealed B144 predecessor digest;
- all exact counts and canonical hashes;
- positive/negative Hermitian equality and transversality;
- directed interval ordering and component payload digests;
- both direct-kernel inclusions;
- the per-Hermitian-mode B106 cap;
- the directed necessary aggregate cancellation interval; and
- the fixed mathematical digest.

The truth ledger rejects claims that an omitted linear allowance, nonlinear
allowance, full response, B106 box, `T4` trajectory, B95 entry, global theorem,
or Clay solution has been proved.

## 6. TDD and verification

The focused test is written before the production module and must initially
fail at import. It then checks the complete exact replay, both target signs,
all row/support/ledger digests, both endpoint evaluation paths, finite
omitted-response identity, strict JSON round-trip, frozen mutation, unknown
fields, and every truth-boundary forgery.

The final packet must pass focused and adjacent exact tests, Ruff, formatting,
strict mypy, both scanner deltas, source locks, independent replay, and hostile
review. Runtime and memory are reported as execution evidence outside the
mathematical certificate.
