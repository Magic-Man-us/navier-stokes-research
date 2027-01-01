# Evidence levels and checkpoint contract

Every research claim must state the strongest level it has actually reached. Higher levels include
the obligations of lower levels; they do not inherit broader scope.

| Level | Required evidence | Permitted conclusion |
|---|---|---|
| E0 | Complete algebraic derivation with stated hypotheses and normalization | Candidate identity or proof obligation |
| E1 | Deterministic computation with recorded source revision and parameters | Exploratory numerical evidence |
| E2 | E1 plus direct recomputation, fixed-bandwidth grid refinement, timestep refinement where applicable, and balance/tail gates | Resolution-stable spectral evidence |
| E3 | Fraction or outward-rounded interval replay of the complete sparse continuum algebra | Theorem at the certified instant |
| E4 | Validated interval integration enclosing a finite Fourier ODE | Theorem for that Galerkin system only |
| E5 | E4 plus every omitted quadratic Fourier mode and a closed a posteriori PDE control inequality | Continuum theorem on the stated interval |
| E6 | A cutoff-uniform critical estimate covering every admissible datum or excluding every possible critical blowup profile | Potential Clay-level bridge, pending independent proof audit |

## Non-implications

- A fixed-ray optimum is not a global optimum over Fourier shapes.
- Grid agreement is not a continuum limit proof.
- A globally smooth Galerkin ODE says nothing by itself about global PDE regularity.
- A theorem for a planar, 2D3C, near-planar, or otherwise invariant subclass is not a theorem for
  arbitrary three-dimensional data.
- Local `A > 0` and `A_dot > 0` do not imply finite-time singularity.
- A lower-bound construction is not an upper bound or a supremum certificate.
- A proof of one explicit global solution is not the all-data regularity alternative in the Clay
  problem.

## Checkpoint fields

Each durable checkpoint records:

1. UTC-offset timestamp and research question.
2. Git commit, branch or detached state, tags, and every dirty path.
3. Python and dependency versions.
4. Exact commands, input parameters, seeds, grid and timestep schedules, and worker count.
5. Raw artifact paths and cryptographic digests.
6. Direct-recomputation, refinement, balance, interval, and corruption-test results.
7. Primary-source theorem names, hypotheses, constants, normalization, and exact cited location.
8. Strongest evidence level and exact permitted claim.
9. Explicit non-claims and the first failed inequality or gate.
10. Stop/go decision and the next falsifiable question.
11. Clay door `A`, `B`, `C`, `D`, or `none`, with the exact missing implication.
12. A result that would falsify the direction rather than only the current run.
13. Whether the object is a calibration dependency or a destination object.
14. A common provenance row plus a discriminated track-specific row. G1 stores
    grid/timestep/dealias/balance fields; G2 additionally stores
    `E0`, `T`, optimizer, iterations, and `E(T)/E0^1.5`; G3, dyadic,
    radial/CAP, and exact-certificate rows store only quantities defined for
    their checkpoint class.

Fields 11--14 are mandatory for checkpoints opened on or after 2026-09-02.
They do not retroactively broaden or narrow an older checkpoint's proved scope.

Timing fields may differ across reruns. Scientific outputs must be deterministic when timing and
environment-only metadata are removed.
