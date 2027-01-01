# Gate 8C Packet 2 Python findings

Date: 2026-09-04

## Result

```text
Claim: the bounded-memory objective/adjoint packet has a source-mapped,
       falsifiable implementation boundary.
Status: findings frozen before Packet 2 code or numerical output
Evidence: E1 protocol and source inspection
Clay door: none
Classification: calibration infrastructure
```

No optimizer, Gate 8C production, resource benchmark, or `E0=50` source-anchor
trajectory was run while preparing this record.

## Source identities

| Source | SHA-256 |
|---|---|
| `private-plans/g2-finite-time-optimizer-gate.md` | `2c53a413b63d1d359b72a14f48fe5c112ef7e5b7f7246d7e8354ac408055544f` |
| `src/ns_persistence/types.py` | `dea66cd0d01a6dfef3b972f4a9b373eae1d424010cbfee3ea83678e0719038f4` |
| `src/ns_persistence/g2_optimizer_models.py` | `e5a597a36a8c2889a154620b3ef7bac245d171b32107a27f65fd89bd98b8c87b` |
| `src/ns_persistence/g2_optimizer.py` | `ff704163dbd3f344c9ded3c4359361a6cbdf19555647260c28e93bd0b23b0215` |
| `src/ns_persistence/spectral.py` | `e9ab86cf3e67cfffe2b5ba462b5a0b0705c51d63e018c51da11b700ff51f167c` |
| `src/ns_persistence/time_integration.py` | `ac0040eb42241877eb78b65fbfa828f43c87a0350c4227f2fcac8e1dcc06ffd1` |
| `src/ns_persistence/models.py` | `95bc9501ebbb41b63ac47aad811175fe28c8403221188c8a8f2f0d4127e2d2bf` |
| `src/ns_persistence/g2_adjoint_models.py` | `e9125eac09e221da3897f147d5508d9fa48c0171a48b685035fdc652bf3e868e` |
| `src/ns_persistence/experiments/g2_adjoint_manifold.py` | `eaf10f265d3c09e14f2632b7cac33bf42198c02f43ab830cd546af6b10949fe5` |
| `tests/test_g2_optimizer.py` | `8082159eb57129a67f4d8ae07c983e8a3c06ca86a8eafa2a59700abe7789b0c6` |
| `tests/test_g2_adjoint_manifold.py` | `19877061e5be53f600f85fa01362e67ebae8c7202a031b96084882797894e0db` |
| `tests/test_time_integration.py` | `fc6f4823803fe20acb57a73f49885d54b0766b20f1baf225f906c6e12f162fdd` |

The project declares Python `>=3.12`. The active sealed worktree resolves
Python 3.14.3, NumPy 2.4.3, Pydantic 2.12.5, pydantic-core 2.41.5,
pytest 9.0.2, Ruff 0.15.7, and mypy 1.19.1. No dependency change is in scope.

## Baseline evidence

Packet 1 passed 57 focused tests and two sealed Gate 8B geometry tests, Ruff,
formatting, focused mypy, and the whitespace gate before commit. The full Gate
8A module passed 119 tests in 197.82 seconds after commit. Under the exact
bootstrap-first launcher, the retained Gate 8B report replayed byte-for-byte
in 535.17 seconds and its two geometry tests passed in 0.36 seconds.

The Python scanner found 622 review sites in the 127-file live package: 616
annotation prompts and six broad-exception prompts, with zero parse errors.
Twenty-five annotation prompts occur in `g2_optimizer_models.py`; inspection
shows typed Pydantic validators and typed properties, and strict mypy passes.
The Pydantic scanner found 97 live-package review sites and zero parse errors;
none occurs in either current optimizer module. These are baseline review
sites, not Packet 2 violations. Archived source snapshots make repository-wide
counts larger and are outside this packet.

## Boundary map

```text
strict transient request
  -> immutable optimized-field snapshot and source-bound trajectory context
  -> counted IFRK4 state or state/tangent evolution
  -> direct structural validation and terminal Parseval objective
  -> raw scheduled checkpoint files plus typed manifest
  -> bounded segment regeneration and exact discrete reverse steps
  -> immutable terminal/initial-adjoint-covector snapshots and durable result
  -> final-inventory acceptance only after result durability and cleanup
```

Pydantic owns untrusted request, policy, metadata, evidence, and durable JSON
boundaries. An ordinary evaluator service owns numerical lifecycle, counters,
filesystem effects, and cleanup. Production code may reuse
`SpectralOperators` and `FixedStepIntegratingFactorRK4`; it may not import the
Gate 8B experiment. Gate 8B's full-history routines are test-only parity
oracles.

## Mathematical findings

The direct terminal objective is

```text
J = 0.5 * <curl(u_M), curl(u_M)>_L2.
```

It is evaluated only after the terminal field passes structure checks. The
objective path must not call the public projection-before-measurement
`enstrophy()` helper, because that could hide a terminal defect. The terminal
covector is the existing positive-sign discrete expression
`P(q^2 P(u_M))`, with no extra factor of one half or Fourier normalization.
Reverse propagation calls the existing exact discrete
`FixedStepIntegratingFactorRK4.step_with_adjoint`; no continuous adjoint is
rederived.

The Gate 8B parity fixture is the middle `N=32`, `nu=0.01`, `T=0.02`,
`dt=0.00025`, `M=80` schedule. Its optimized-field analogue is Gate 8A's
`nonlinear_initial_hat`. `nonlinear_direction_hat` is the unconstrained
trajectory-tangent direction; `connected_rank_three_probe_hat` is an arbitrary
terminal probe and must not be substituted for the optimized field.

The initial accepted state is projected first, then copied into C-order
little-endian complex128 storage and whole-complex-zero canonicalized. Step
terminals and returned covectors are already projected by the integrator and
are only copied and canonicalized; projecting them again could change bytes.
Raw checkpoint bytes are verified before any projection or canonicalization.
Endpoint comparison is bytewise; `np.array_equal` is insufficient because it
equates positive and negative zero.

## Engineering findings

The solver exposes no counter injection, but a Packet 2-local
`SpectralOperators` subclass can count every actual `forward` and
`inverse_real` transform, plus the structural inverse transform. A Packet
2-local IFRK4 subclass can install that operator without modifying or weakening
the sealed solver. Construction is lazy and occurs only after the lowest
public call counter is consumed. Structural transforms must pass through the
same counted operator surface, and tests also count underlying NumPy FFT calls.

The plan's allocation-event counter covers the finite taxonomy of allocations
capable of retaining accepted-state history. Opaque NumPy working allocations,
RK stages, tangent/covector work fields, and FFT temporaries are separate RSS
roles. This is forced by the plan's own historical-byte/RSS separation; an
unobservable claim to count every allocator call would be false.

A registry alone cannot prove the universal absence of malicious unregistered
Python storage. Packet 2 therefore inspects and deduplicates the backing spans
of live arrays and permitted streaming views, rejects oversized, shared, or
undeclared payloads and memmaps, inventories the exclusive scratch root, and
later uses fresh-process RSS. The claim is exactly that the owned evaluator and
named hostile mutants satisfy the bound, not a theorem about arbitrary
injected Python code.

## Principal false-pass risks

1. using projected enstrophy rather than direct terminal Parseval;
2. comparing numerical values rather than raw endpoint bytes;
3. retaining a terminal snapshot during segment reversal and exceeding the
   historical ceiling by one field;
4. loading the right checkpoint as a second full-field buffer;
5. allowing coherent checkpoint and metadata mutation to bypass endpoint
   comparison;
6. testing only an incoherent mutation that dies at the SHA check;
7. deriving observed FFT/allocation counts after a run and calling them
   expected counts;
8. counting logical state steps but omitting the forward recomputation inside
   every adjoint step;
9. validating a result by recursively calling the same new evaluator;
10. mixing ephemeral segment scratch with the later optimizer restart store;
11. keeping hidden full history in a stacked array, bytes object, accumulated
    or undeclared memoryviews, memory map, cached view, or undeclared raw file;
12. treating a deterministic corruption as convergence or an operational
    failure;
13. hashing numerical fields without the frozen integrator, domain, Fourier,
    dealiasing, timestep-rational, and tolerance literals that define the
    forward map;
14. trusting a coherently replaced manifest or checkpoint graph as its own
    authority; and
15. accepting a durable result before cleanup and final one-file scratch
    inventory complete;
16. relabeling an arbitrary-probe adjoint covector as a terminal-enstrophy
    gradient;
17. resetting the cumulative job call ledger or hiding spectral work in
    request construction; and
18. racing scratch-root creation through a replaced ancestor directory;
19. erasing a calibration covector's role by copying only its coefficient
    bytes into a diagnostic geometry request;
20. leaking directory descriptors or registry references across repeated
    evaluator calls; and
21. treating token presence as authority without binding it to the complete
    accepted result payload and both optimizer input identities; and
22. leaving an otherwise valid capability registered after its evaluator call
    ultimately fails or after its job context closes.

## Non-goals

This packet does not implement Armijo ascent, restart generations, optimizer
ledgers, resource-cap selection, production authorization, source-anchor
reproduction, continuum convergence, or a Clay case. Its falsifier is any
failure of exact Gate 8B parity, independent tangent/finite-difference checks,
raw corruption rejection, exact counter formulas, scratch inventory, or the
registered historical-storage ceiling.
