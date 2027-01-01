# B143 independent review: exact resonance boundary

Date: 2026-08-30
Verdict: GO

## Reviewed packet

```text
c3316389f9625fd751ca7f13bc520b6bdd09edf2ddd7ae11c1eae12c2d3c0ed4  proof
2697fd057914b55183e697f44ee3ca1b0dd9c6035e0f4ec3f97129f847bb58a2  implementation
2d1dcf7306e0991e5c4b7b3545badc996f008fded8c4add2ce5bb30449babee3  test
681784a75aaae50c9923dcf6d87d8fb6dabd67957fc5d23b6d6150ff9d327b7d  findings
685ee54e1c05a2edbedb72b32a653abf6311923e87899dd51f840d525c256ff4  design
b5e8e5afe2bb50e74a20c3f2b4b718b4bc874eeb971b72b9b7a76d4766901a77  types
```

## Exact replay

An independent replay that did not import the B143 implementation reproduced
all load-bearing payloads:

```text
planar rows       75198 bytes  36515055d7492b64f0b6ec20ac31943152318d3d0d7e8958cc477b3c31b881ec
full rows         98722 bytes  c5c709316e2450daeeea19cf88299b8945233afdbeaef974c78b92ba1aef1c67
resonant rows     23524 bytes  6032aa469b7d904231328f92b8cadf325faa3f164591699293401b44defa9cd0
nonresonant       75198 bytes  36515055d7492b64f0b6ec20ac31943152318d3d0d7e8958cc477b3c31b881ec
source jet       112768 bytes  39a0c0e054d014779efe2e6e333b9ceb494a4876a04a77d287659d670cbca9d0
source aggregate    360 modes  e6ece0845ad482790abf20775a0219a223bb907b7254db0d9ae765cc0ecf9f68
```

The structural mismatch-two witness digest is
`b1908fe1a9195eb424055c3c6732f3982a7a8f3d20ad4f1e8b70c63ce67a4768`.
The actual source-jet witness digest is
`ab1a70e8523e416772fefb36ed80904dfd51aadc5718596255aa78cc940bc383`.

For the actual witness, the replay also checked

```text
r=1+48268091=48268092,
mu=48268094<6948^2,
6948/[(27/10)r]=1930/36201069<1333/25000000.
```

The independently assembled 3,915-byte mathematical JSON payload has digest

```text
23e32c05cbffaa3eac41cc4659a8a66e4b7c40e2305e4e6dd9bb194097180d86.
```

## Repairs produced by review

The initial packet did not receive a rubber-stamp approval. Review produced
four material repairs.

1. The arbitrary-center handoff originally bounded the correction `h` as if
   it were the B106 remainder. The final theorem instead combines the affine
   center offset `v-a_B106` with `h` coefficientwise before taking `A`, `D`,
   or `R`.
2. The initial block theorem did not state enough hypotheses to infer a causal
   mild solution. The final proof specifies a Fourier-Wiener mild path class,
   bounded causal blocks and diagonal inverses, a bounded bilinear map, and a
   defined endpoint evaluator.
3. The witness-specific parabolic bound was briefly worded as though it were
   uniform over the 640 source rows. The final certificate uses the actual
   witness heat floor `48268092` and cross-validates every kernel scalar
   against the source and launch ledgers.
4. The source-jet payload is typed shear-first/generated-second, whereas the
   launch payload is unordered and lexicographic. The final proof and design
   distinguish these conventions and use a neutral interaction-row count.

The review also required current B106 and B95 source locks, explicit retention
of the two cubic normal-form terms, and a warning that integration by parts
against a full nonautonomous propagator differentiates that propagator.

## Functional and hostile findings

The final functional review verifies the normal-form product rule and signs,
the two parabolic bounds, the even/odd Neumann argument for the block inverse,
the vector radii self-map and weighted contraction conditions, and the affine
B106 endpoint gate.

The final hostile review verifies the exact source-jet derivative and factor,
Gamma nonresonance quantifier, sharp witness, row normalization, Pydantic
round-trip and forgery rejection, source locks, ball-scoped uniqueness, and
truth boundary. No remaining theorem-level or severity-ranked finding was
reported.

## Scope verdict

B143 proves a route boundary and a conditional handoff. It establishes that
the B122 recenter absorbs every launch resonance and that the full heat kernel
retains damping, but also that the launch phase gap collapses to two in the
first actual source jet. It does not validate the signed core, analytic tail,
nonlinear radius, existence through `T4`, B95 entry, global continuation,
arbitrary-data regularity, or a Clay solution.
