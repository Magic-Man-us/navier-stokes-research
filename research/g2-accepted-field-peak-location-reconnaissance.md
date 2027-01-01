# G2 accepted-field peak-location reconnaissance

Status: design draft written before any trajectory beyond `T=0.12`. It does
not authorize execution. It becomes frozen only after hostile review,
production promotion, a commit, and an externally recorded SHA-256. This is an
E1 exploratory locator, not a confirmatory checkpoint or Clay result.

## Question and ceiling

Starting from the exact accepted iteration-5 field already archived, does one
strict-dealiased `N=48`, `dt=0.00025` trajectory exhibit a first
positive-to-nonpositive direct enstrophy-derivative bracket by `T=0.20`?

The top-level statuses are exactly:

- `bracket_located`: report the first native sign bracket;
- `no_bracket_by_horizon`: after a complete numerically valid run, report the
  terminal derivative and stop;
- `numerically_inconclusive`: report the first failed finite-value, structure,
  identity, balance, CFL, Lu--Doering, modal-interiority, or tail gate and draw
  no scientific conclusion;
- `infrastructure_invalid`: report a schema, hash, source, environment,
  filesystem, resource, subprocess, serialization, atomic-publication, or
  replay failure and carry no scientific conclusion.

A raw bracket chooses a window for a new preregistered `N=48/N=96` and
timestep-refined confirmation. This reconnaissance performs no Hermite
interpolation. It is not evidence that the event is resolved, that a cascade
generation exists, or that any infinite recurrence follows.

Clay door: none. Classification: calibration reconnaissance. A complete valid
run with no bracket by `T=0.20` falsifies only this locator horizon. Numerical
invalidity is inconclusive.

## Frozen authority

- baseline numerical commit: `ff2102cc8b6a2ff260d9fcc5db7d139e73336b7d`;
- imported parent runner SHA-256:
  `0c14d3c83922d1328bcf24b79bb9cbc10b9c85979760e17d7caabd74dc598c42`;
- parent frozen protocol SHA-256:
  `d36f9dbbc0fde9d8bbd271e5588ed04484f35bc9d16d8c935f320917406e0068`;
- original campaign tree:
  `ee07335b0b333c070050eddab4cb26cd8f0bb0dc14551b7731b7af8faade4810`;
- exact public-replay tree:
  `4197717ebe356cf8b9a693a420bd93a3be7751b907c1ba7dd0c861d9c214a8c0`;
- accepted iteration-5 `N=48` initial-state SHA-256:
  `f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa`;
- unit cube, `nu=0.01`, and initial enstrophy `E(0)=37`;
- strict componentwise mask `abs(k_i)<N/3`;
- fixed IFRK4 map, `N=48`, `dt=0.00025`, `T=0.20`, 800 steps;
- `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`,
  `NUMEXPR_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, and bytecode redirected
  outside the production worktree.

The implementation must replay and verify the upstream state identity before
the first new step. It must integrate afresh from `t=0`; it may not restart
from an archived `t=0.12` state.

## Required record and gates

At every accepted endpoint record physical time, kinetic energy, enstrophy,
direct and Fourier derivatives, stretching, palinstrophy, all three depletion
ratios, projection, divergence, Hermitian and dealias defects, every RK-stage
CFL, Lu--Doering ratio, and the spectral-tail diagnostics. A completed run
retains the compact strict state at all 801 endpoints. Each state has shape
`(3,31,31,31)`, dtype little-endian complex128, and exactly `1429968` bytes.

The run-level gates are exactly:

- finite state and diagnostics at every RK stage and endpoint;
- exact zero mean and exact zero outside `abs(k_i)<16`;
- projection, Hermitian, and divergence relative errors each at most `1e-12`;
- Fourier/direct kinetic and enstrophy derivative errors each at most `1e-10`;
- positive/negative stretching and chi reconstruction errors at most `1e-12`;
- every RK-stage and endpoint CFL at most `0.4`;
- Lu--Doering ratio at most `1` under the parent convention;
- modal enstrophy and palinstrophy maxima strictly inside `|k|<15`;
- N=48 buffer enstrophy and palinstrophy fractions at most `1e-4` and `1e-3`;
- all 400 even-step composite-Simpson kinetic and enstrophy balance residuals
  at most `1e-3`, using the parent's global odd/even `math.fsum` order.

The radial-tail fraction and the N=48 rectangular-corner exterior-ball fraction

```text
sum_(|k|>15) enstrophy_density(k) / sum_k enstrophy_density(k)
```

are recorded but have no separate threshold beyond the tail and interiority
rules above. The latter is not the parent's cross-resolution
`O^E_48_on_96` quantity and no such cross-resolution quantity is claimed here.
A failed gate forces `numerically_inconclusive`, even if a sign bracket was
seen earlier.

A completed envelope has exactly 801 ordered scalar rows, 801 ordered compact
states, 400 ordered even-prefix balance rows, terminal index 800, terminal time
`0.20`, and one of the two scientific locator statuses. A
`numerically_inconclusive` envelope instead contains the contiguous finite rows
and states `0,...,q`, every completed even balance prefix not exceeding `q`,
the last serialized index/time, failure index, failure phase and kind, an
attempted next index only when the failed candidate was not serializable, and
the finite offending value and ceiling when available. A nonfinite attempted
state is never inserted into a finite model. The envelope contains no bracket
or horizon verdict; it may contain all 801 states if a terminal aggregate gate
is what fails. An `infrastructure_invalid` record is a separate atomic
artifact containing the frozen identities, failure phase/message digest,
source recapture when available, and any already sealed child path; it contains
no completed or prefix scientific envelope.

Search only after the trajectory is complete. Starting at `t=0.12`, select the
first adjacent native endpoints satisfying `g_left>0` and `g_right<=0`, where
`g=dE/dt` is the independently recomputed direct derivative. Do not skip an
earlier bracket to improve margins. If there is no bracket, the outcome is
`no_bracket_by_horizon`; otherwise it is `bracket_located`. Exact equality at
the left endpoint does not qualify, while equality at the right endpoint does.

## Publication and replay

The primary destination is
`/tmp/ns-g2-accepted-peak-recon-t020-ff2102c`. It and the hidden sibling partial
must be absent before launch and are never reused. The implementation publishes
`attempt.json`, `native-ledger.jsonl`, `balance-prefixes.jsonl`, `states.bin`,
`run-manifest.json`, `result.json`, and `artifact-index.json`. All schemas are
strict Pydantic v2 models. The index binds every byte count and SHA-256 and has
its own reconstructed tree digest.

The source authorization, exact command, environment, plan hash, implementation
and test hashes, input hashes, monotonic resource envelope, and classification
are captured before the first step and recaptured before atomic publication.
Any discrepancy is infrastructure invalid. The primary command runs once. If
and only if it publishes a completed or `numerically_inconclusive` scientific
envelope, a public replay then runs once into the distinct frozen destination
`/tmp/ns-g2-accepted-peak-recon-t020-replay-ff2102c`, reloads the primary, and
must reproduce exactly these deterministic artifacts byte-for-byte:
`native-ledger.jsonl`, `balance-prefixes.jsonl`, and `states.bin`. The result
schema separates a scientific payload from provenance/resource payloads and
records a SHA-256 of the canonical scientific payload. Primary and replay must
have identical scientific-payload models and digests, including status, counts,
all gate maxima/flags, and raw bracket fields when present. Attempts, manifests,
results, and indexes are not required to be byte-identical because mode,
command, paths, timing, process/resource measurements, attempt identity,
source recapture, input-tree binding, and public-replay flags differ; every
other field must compare equal through the separated scientific payload. A
replay discrepancy is infrastructure invalid and the result may not select a
confirmation window. A primary `infrastructure_invalid` result terminates the
attempt without replay.

## Boundary to the theorem target

The Door-D bridge remains an all-stage statement on one exact smooth periodic
solution. A later confirmatory peak would authorize design of one finite
nested-window passage. Door D would still require infinitely many shrinking
windows with

```text
limsup_J product_(j=0)^(J-1)(2 eta_j) = infinity,
sum_j tau_j 4^(-j) < infinity,
```

plus a computer-assisted return/trapping theorem, cutoff-uniform tail and
exterior control, and reconstruction of every stage on the same trajectory.
