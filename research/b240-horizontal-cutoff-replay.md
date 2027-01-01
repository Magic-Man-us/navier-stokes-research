# B240 horizontal cutoff replay

## Decision

The pilot-informed canonical Ny=(13,15,17), Nz=128 replay passes every frozen
branch, validity, and residual gate. The total normalized residual falls

~~~text
1.5577719246e-4
1.3689438486e-4
1.2210010015e-4.
~~~

The final ratio is 0.783812. The horizontal ratio is 0.776741 while the
vertical ratio is 1.429398. Thus the net improvement is real on this finite
binary64 ladder, but it exchanges horizontal leakage for a larger vertical
collar.

## Baseline and construction

The report binds:

~~~text
B238 payload
d7ed40ffa514764be0bd0a43dfd39066d1a8483336ccc0fd0364239f832e39f8

B238 (13,128) row
434be704ffa62a54fc236507224fd439ce0de8faf7a2395a851caab099a9879a
~~~

The (17,128) adjoint matrix is assembled once. The 13 and 15 matrices are
principal slices, and the maximum matrix object is wrapped directly without a
copy. The raw maximum complex matrix is about 1.205 GiB. The canonical replay
used about 6.12 GiB peak RSS and 17.1 seconds wall time on the current host.
Timing and memory are observations, not premises.

## Branch issue

The meaningful path is the odd cutoff sequence. An adversarial five-row pilot
observed that even Ny=14 and16 cause the globally selected singular block to
switch to even parity and the total residual to rebound near 2.4e-4. Those
two rows are not part of the canonical artifact. B240 therefore gates the odd
selected parity, its singular gap, and mode-keyed phase-invariant coherence.
It does not treat a global-minimum sequence that switches reflection branches
as one convergent candidate.

The inherited B235 membership booleans are not interpreted because they refer
to B235's original cutoff families rather than the B240 ladder.

## Exact outside-grid tail

The B239 rational formula is recomputed at maximum Ny=17. Its exact rational
digest is

~~~text
5392faa3f534d55676507aadd9d455d2b2ef039882a18938ae2ee65aa7f743c7
~~~

and remains below 1e-152. This covers every B240 row by monotonicity in Ny.
The theorem concerns the infinite analytic profile outside the grid and does
not repair the retained-grid sampled-to-analytic mismatch.

## Next gate

The next alternating finite ladder holds Ny=17 and increases Nz. A useful pass
must lower the vertical collar and keep the total below its Ny=17,Nz=128
baseline while preserving the same odd branch. Independently, the retained
analytic coefficients must be enclosed before any finite residual can become
full operator evidence.

No cofinal limit, kernel, source obstruction, stationary solution, trajectory
control, regularity theorem, or Clay result follows.
