# B240 Python findings

## Canonical result

The fixed-Nz horizontal replay passed its pilot-informed frozen gate on the
odd Ny=(13,15,17), Nz=128 branch. The persisted payload digest is

~~~text
3f4f38231b5460d1dad7a587dd99f9c324ed5ee751e54412512e2f2aba74f0cf
~~~

and the canonical report SHA-256 is

~~~text
1a25e19c75eafa7ba5f066d5d6fad5a38837b5299a51c655a7fe3cdfcd114bbc
~~~

The final-to-baseline horizontal, vertical, and total ratios are
0.7767412211, 1.4293982526, and 0.7838124325. The final vertical share is
0.1596497200. Both consecutive horizontal and total ratios are below the
frozen 0.95 limit.

The B239 support-parameterized exact tail recomputation at Ny=17 has rational
digest

~~~text
5392faa3f534d55676507aadd9d455d2b2ef039882a18938ae2ee65aa7f743c7
~~~

and proves the infinite analytic outside-grid action is below 1e-152. The
original Ny=13 B239 certificate and digest remain unchanged.

## Development findings

The first run was a pilot, so the final thresholds are described as
pilot-informed rather than blinded, preregistered, or out of sample. The
canonical replay deterministically reproduces that branch after the stricter
thresholds were frozen.

The meaningful three-row path is the odd reflection branch. An adversarial
pilot found branch switches on the intervening even cutoffs. Those rows are
not canonical evidence and are not silently mixed into the odd candidate
sequence. The B235 cutoff-membership booleans are also ignored because they
refer to B235's original families, not this ladder.

One documentation defect was repaired before sealing: the gate requires
horizontal and total monotonic decrease, not monotonicity of every diagnostic
component. The vertical collar is allowed to rise and in fact does rise.

## Verification

- 17 focused B239--B240 tests passed in 18.40 seconds.
- 23 adjacent B238--B240 tests passed in 54.89 seconds.
- Repository Ruff lint and strict mypy over 343 source files passed.
- Focused Ruff formatting passed on all four changed Python files.
- The Python and Pydantic scanners reported zero B240 findings.
- A fresh independent canonical replay matched report SHA-256
  `1a25e19c75eafa7ba5f066d5d6fad5a38837b5299a51c655a7fe3cdfcd114bbc`.
- The canonical run used 17.14 seconds wall time and 6,415,460 KiB peak RSS.

## Scope

B240 is finite binary64 reconnaissance plus an exact analytic outside-grid
tail theorem. It does not enclose the retained-grid sampled-to-analytic
operator difference and does not prove a cofinal sequence, adjoint kernel,
source obstruction, stationary root, trajectory bound, regularity theorem,
or Clay solution.
