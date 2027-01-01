# G2 Packet 2 amendment 1: terminal-covector projection order

Status: frozen amendment; Packet 2 implementation authorized

Date: 2026-09-05

Supersedes only the incompatible Gate 8B parity wording in
`research/g2-optimizer-packet2-python-design.md`. Every other Packet 2 gate,
claim ceiling, and prohibition remains unchanged.

## Conflict

Packet 2 freezes the objective terminal covector as

```text
z_T = canonical(P(q^2 P(u_M)))
```

and freezes reversal to begin from that already formed, structurally validated
covector without a second projection. The sealed Gate 8B implementation instead
begins reversal from `canonical(P(z_T))`. These expressions agree in exact
arithmetic because `P` is a projection, but floating-point `P` is not byte-
idempotent.

On the frozen middle Gate 8B schedule, independent replay measured:

| Quantity | Packet 2-order SHA-256 | Legacy Gate 8B SHA-256 | differing binary64 words | relative L2 difference | maximum coefficient difference |
|---|---|---|---:|---:|---:|
| `z_T` before versus after the redundant projection | `58b3bd2a68abb9a449f77aae34b6b41ee419f31bcef87d555c4596a1b60b1d3a` | `dc216c8d39bdf3a94040163507d7d0158e263fd620bbff34296b3a6a3df2e964` | 4,634 | `1.3027383494065948e-18` | `5.551115123125783e-17` |
| resulting `z_0` | `79c849da7925aff2783cf06ca72da0492c51baca7b742b5b6ed7bfe38fc43fd7` | `b1985bc97008c67117b6491814ed102354a8fd794080372135b572395b381c49` | 55,284 | `1.8136262127616415e-17` | `8.644424899449631e-16` |

Therefore the original requirements “no second projection” and “Gate 8B
initial-covector byte parity” cannot both pass. Preserving both as headline
gates would make Packet 2 unexecutable.

## Amended governing oracle

The Packet 2 operation order governs. The evaluator must:

1. form and structurally validate
   `z_T=canonical(P(q^2 P(u_M)))`;
2. pass that exact byte string directly into the first adjoint step;
3. canonicalize each integrator covector without projecting it again; and
4. retain the existing exact transform counts.

The test-only full-history Packet 2 oracle uses the sealed Gate 8B accepted
forward states and the existing discrete `step_with_adjoint`, but seeds reversal
with the already formed `z_T` and never applies the legacy repair projection.
It does not call the checkpointed evaluator and is not production code.

At checkpoint strides `1`, `9`, and `80`, the amended parity gate requires:

- terminal-state bytes equal the sealed Gate 8B accepted terminal bytes;
- terminal-covector bytes equal the pre-reprojection output of Gate 8B's
  `terminal_enstrophy_covector`;
- returned `z_0` bytes equal the Packet 2-order full-history oracle;
- every reverse record equals the Packet 2-order oracle in step index,
  recomputed-terminal SHA-256, incoming-covector SHA-256, and initial-covector
  SHA-256; and
- all three strides produce identical terminal, `z_T`, `z_0`, and reverse
  records.

Legacy exact Gate 8B `z_0` byte compatibility is intentionally superseded:
the floating-point adjoint seed and result bytes change even though the
mathematical covector and Navier--Stokes discretization do not. The legacy
result is retained only as a roundoff diagnostic. For coefficient arrays `a`
and `b`, define

```text
delta_L2(a,b) = ||a-b||_2 / max(||a||_2, ||b||_2, 1e-30),
```

where `||.||_2` is the Euclidean norm of the full complex Fourier coefficient
array. Record byte equality and the differing-binary64-word count for both
`z_T` and `z_0`, and require `delta_L2 <= 1e-14`. A zero discrepancy passes.
This tolerance is a calibration diagnostic, not an acceptance substitute for
exact Packet 2-order parity.

The corrected Packet 2-order `z_0` must also rerun and pass the unchanged
arbitrary-transpose and centered-manifold finite-difference gates. The test
oracle owns local canonicalization, digest construction, and reversal logic;
it may use sealed accepted forward states and the shared `step_with_adjoint`,
but it may not import an evaluator helper. A red mutant seeds the same local
oracle with `canonical(P(z_T))`; on the frozen bytes above it must differ and
must not be accepted as the exact Packet 2 oracle.

## Falsifier and boundary

The amendment fails if any stride differs from the Packet 2-order oracle in
terminal state, terminal covector, initial covector, or any reverse digest; if
the evaluator performs a repair projection after terminal-covector formation;
if either legacy `delta_L2` exceeds `1e-14`; if the frozen reprojected-seed
mutant is not detected; if the unchanged transpose or finite-difference gate
fails under the corrected order; or if transform counts or any other frozen
Packet 2 gate change.

This amendment changes no Navier--Stokes discretization, mathematical
objective, optimizer, scientific schedule, or production authority. It does
change the floating-point adjoint seed and `z_0` bytes by intentionally
superseding legacy exact `z_0` compatibility. It resolves an internal oracle
contradiction before those bytes can receive Packet 2 authority.

```text
Claim: amendment 1 makes Packet 2's terminal-covector operation order and
       exact parity gate simultaneously executable.
Status: frozen E1 protocol repair; implementation governed separately
Classification: calibration infrastructure
Clay door: none
```
