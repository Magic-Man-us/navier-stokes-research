# B244 hostile review

## Final verdict

Two independent read-only reviews return `GO` on stable schema v3. The exact
primal-dual theorem and weighted refinement are accepted. The numerical
artifact is accepted only as nondirected sampled-model reconnaissance.

Canonical identities:

~~~text
source  ffb11bbd8d5abed655be7d3323e8238252c57b08e6f82ee120e192933392cc07
payload 2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd
report  95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1
~~~

## Defects found before acceptance

The first mathematical review rejected the initial artifact for two contract
defects:

1. The schema called the solved coordinate `Y_N` and wrote
   `B_N Y_N=Q_N L P`, although B233 has `Q L P=-K`. The solved object is
   `Z_N=-Y_hat_N`. The implementation compensated internally, but the
   persisted notation would have instructed a reader to build the wrong
   residual.
2. Exterior-only SVDs were described as complete residual norms. The retained
   solve residual was stored separately and omitted from those SVDs.

The implementation review also required an explicit false truth flag for
external source compatibility, completion of the verification record, and
removal of an unsealed `(21,224)` scout from the canonical summary.

The first repair introduced theorem-oriented residual signs and stacked the
retained and padded exterior rows. A second mathematical review then rejected
the phrase “lower proxy.” Projection contraction would justify that phrase
only for a directed restriction of the same exact analytic residual. B244
uses nondirected binary64 profile arrays, cyclic actions, solves, and SVDs, so
no analytic upper or lower comparison follows.

Schema v3 therefore names the quantities `sampled_model_*_proxy`, freezes
`sampled_model_proxy_used_as_analytic_bound=false`, and states no inequality
between those values and the analytic theorem quantities. A final
implementation rereview removed three lingering phrases that still called the
sampled-model rejection a failed analytic sufficient gate.

## Accepted mathematical content

With the inner product conjugate-linear in the first slot, B233's block
convention is

~~~text
L = [[M,K^*],[-K,B]].
~~~

For arbitrary primal and genuine adjoint-high-block responses,

~~~text
R        = K - B Y_hat
R_dagger = K - B^* W_hat
F_pd     = M + K^* Y_hat + W_hat^* R
F-F_pd   = R_dagger^* B^-1 R.
~~~

High-block accretivity proves both

~~~text
||F-F_pd|| <= 2/(3 beta) ||R_dagger|| ||R||
~~~

and

~~~text
||F-F_pd||
<= beta^-1 ||D_Q^-1/2 R_dagger|| ||D_Q^-1/2 R||.
~~~

The weighted argument uses no commutation between `D_Q` and `B`.

The runtime sign convention is now explicit:

~~~text
B_N Z_N       = Q_N L P = -K_N
Y_hat_N       = -Z_N
B_N^* W_hat_N = (P L Q_N)^* = K_N.
~~~

Direct runtime capture independently verified the primal and dual graph
signs, retained residuals, exterior residuals, and 335,863-row sampled stack.

## Accepted numerical scope

At `(Ny,Nz)=(17,224)`, the sampled-model weighted product proxy is
`0.7412742052956819` and the sampled finite margin is
`1.890250530004722e-8`. Their ratio is `39,215,659.169466294`.

This rejects the current sampled-model preflight as numerically remote from
its sampled margin. It does not prove that an analytic sufficient gate fails,
bound the analytic residual in either direction, certify a singular value, or
decide the exact Schur kernel.

## Verification

- The stable-v3 builder reproduces the persisted report byte-for-byte.
- Eight focused tests pass in 35.49 seconds with 19,422,232 KiB peak RSS.
- The B233--B244 chain passes 106 tests in 265.15 seconds with 19,543,744 KiB
  peak RSS and no swap.
- Repository Ruff passes; focused formatting passes; strict mypy passes over
  351 files.
- The Python scanner parses 393 files and 9,499 functions with zero B244
  findings and zero parse errors.
- The Pydantic scanner parses 393 files, 2,012 models, 17,062 fields, and
  2,698 boundary calls with zero B244 findings and zero parse errors.
- Both final exact-byte rereviews report no actionable defect.

## Scope boundary

B244 proves an abstract method theorem and records one failed sampled-model
preflight. It does not direct analytic residuals or singular values, decide
external source compatibility or the adjoint kernel, construct a stationary
root, control a Navier--Stokes trajectory, prove regularity, or solve the Clay
problem.
