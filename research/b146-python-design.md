# B146 finite allowance certificate design

Date: 2026-08-30
Status: accepted implementation contract

## Builder boundary

The production builder accepts the exact B56 launch field, complete B116
symbolic defect, and sealed B145 certificate:

```text
build_b146_tail_allowance_certificate(launch, defect, b145_certificate).
```

It reconstructs all 630 rate groups and the 1,128-row B96 symbolic center
internally. It invokes the public B144 builder to validate the center and
defect. It also consumes a strict B145 certificate, revalidates its complete
payload and top digest, and derives the prefix magnitude and signed component
intervals from that object rather than copied values.

## Strict data contract

Every certificate model is frozen, strict, revalidated, and rejects extra
fields. The packet has seven ledgers:

1. exact source replay and predecessor digests;
2. rational half-kernel normalization;
3. complete linear-tail finiteness;
4. coefficient energy and aggregate omitted-response annulus;
5. signed transverse endpoint portal;
6. exact rectangular materialization boundary; and
7. fail-closed truth boundary.

The execution stores hashes and exact rational caps rather than serializing
the 16,000-digit `D0` fraction. The builder recomputes that fraction from all
246,460 rows, freezes its text digest and digit counts, and proves the strict
integer ceiling. The same pattern freezes the launch and D1 L2-square
digests. Rational square-root enclosures check both the upper grid point and
its predecessor.

## Mathematical validators

The parent validators reconstruct by exact cross multiplication:

- the factor-two half-kernel constant;
- `qbar^2=(44/19)Cbar^2 T4`, `qbar<9776`, and the strict
  `q_*^n<qbar^n` comparison only for `n>=1`;
- the `n=3` linear-tail start and compact
  `2 Dbar exp(9776^2)` representation;
- both L2 square brackets and the `4074712` center ceiling;
- exact horizontal word-radius bounds and absence of both signs of the
  critical center mode;
- the static Hermitian-pair cap, the twenty-term coefficient-persistence
  improvement, and the B145-prefix triangle annulus;
- the transverse component cap and signed imaginary-component halfspaces;
- minimum strict rectangular cutoffs and their failing predecessors;
- diamond, vertical, site, byte, and 128-GiB ratio counts; and
- the coefficient-specific raw nonlinear bound and sufficient radius gates.

The annulus is attached to any energy-inequality solution at `T4`. Reality
and Hermitian symmetry sharpen the coefficient cap from `868277` to the
rational square-root ceiling `613964.408427800008`. The proof includes a
coefficientwise weak-to-Duhamel lemma: a fixed Fourier coefficient has an
integrable nonlinear forcing under the Leray energy bound, and finite-support
`a` makes each of the two finite substitutions well-defined. This identifies
the same algebraic `h2` with `L^3w+(I+L+L^2)N(w)` without asserting strong
regularity or using the identity to create existence. Global Leray--Hopf weak
existence is available; strong/mild regularity, uniqueness, and B106
path-space membership through `T4` remain false in the truth ledger.

## Mutation matrix

Tests must reject a changed launch coefficient, a deleted defect row, 629
rate groups, altered input digest, missing linearization factor two, `q=9775`,
changed `D0` digest or ceiling, a rehashed forged B145 endpoint, either annulus
endpoint, a changed persistence-series term, transverse ratio, or signed
halfspace, a decremented
cutoff, an off-by-one site count, a promoted
conditional nonlinear radius, any promoted truth-boundary field, and either
predecessor or top mathematical digest.

## Reproduction boundary

The replay test source-locks the B146 implementation, proof, design, findings,
preflight, project manifest, and every B96/B116/B132/B133/B138/B143/B144/B145
dependency used for algebra, normalization, energy, and provenance. It does
not self-lock its own bytes; the immutable commit and tag externally seal the
test. It does not track the pre-existing workspace `uv.lock`; the replay is
fail-closed but not hermetic.

Promotion requires focused and adjacent exact tests, owned formatting,
repository Ruff and strict mypy, both deterministic scanners, stable bytes,
and an independent hostile review. No large floating solver or dense inverse
is required.
