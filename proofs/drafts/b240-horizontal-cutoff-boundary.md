# B240 draft: horizontal decay returns while the vertical collar rises

## Status

**EXACT ANALYTIC OUTSIDE-GRID TAIL PLUS PILOT-INFORMED BINARY64
RECONNAISSANCE.** B240 holds the response cutoff at Nz=128 and extends the
odd horizontal ladder through Ny=13,15,17. The retained-grid candidates and
residuals use the same sampled 96-term binary64 operator as B234--B238. The
outside-grid analytic tail uses the exact rational B239 proof.

The pilot established the branch, resource scale, and stricter decision
thresholds. Those thresholds were frozen before the persisted canonical
replay. The canonical replay is a deterministic reproduction of the pilot,
not an independent out-of-sample experiment.

## 1. Frozen finite gate

The three rows must:

- select the odd reflection block with second-to-smallest singular gap above
  5;
- retain low, common-high, and nested-full overlap defects below
  1e-3, 1e-2, and 1e-3;
- retain phase-aligned defect below 0.05, admitted-shell energy below 5e-4,
  and candidate-norm change below 5e-3;
- retain solve defect below 1e-10, finite-to-FFT action defect below 1e-8,
  and Nyquist-edge exterior energy below 1e-20;
- reduce both horizontal and total residuals by at least 5% on each step;
- finish with horizontal and total ratios below 0.85, vertical ratio below 2,
  and vertical-to-total ratio below 0.25 relative to B238 (13,128).

These are finite branch-coherence and decay gates. Passing them is not a
convergence theorem.

## 2. Canonical replay

The residual components are

| Ny | dimension | horizontal | vertical | total |
|---:|---:|---:|---:|---:|
| 13 | 6,938 | 1.55179108e-4 | 1.36373798e-5 | 1.55777192e-4 |
| 15 | 7,966 | 1.35790538e-4 | 1.73494181e-5 | 1.36894385e-4 |
| 17 | 8,994 | 1.20534010e-4 | 1.94932468e-5 | 1.22100100e-4 |

The final-to-baseline ratios are

~~~text
horizontal   0.7767412211
vertical     1.4293982526
total        0.7838124325
vertical/total at Ny=17   0.1596497200
~~~

Both horizontal and total components pass the consecutive 5% gates:

~~~text
Ny 13 -> 15   horizontal 0.8750568271   total 0.8787832333
Ny 15 -> 17   horizontal 0.8876466042   total 0.8919292072
~~~

The branch remains coherent:

| step | low overlap | common high | nested full | retained defect | admitted energy |
|:---|---:|---:|---:|---:|---:|
| 13 to 15 | 0.9999972732 | 0.9986494460 | 0.9998139322 | 0.01943408 | 1.47254e-4 |
| 15 to 17 | 0.9999933402 | 0.9989466763 | 0.9998502010 | 0.01740842 | 9.10019e-5 |

Selected singular gaps decrease from 20.59 to 14.88 to 11.84 but remain
above the frozen lower bound. Nyquist-edge fractions stay below 3.89e-26.

## 3. Exact analytic tail at the enlarged support

B239's support-only Young bound is affine in Ny:

\[
B(N_y)=2\sum_{p=1}^{3}C_p
\left(128S_0+\frac{N_y}{p}S_1\right).
\tag{1}
\]

The same exact rational profile constants and asymmetric vertical moments
therefore apply after recomputing (1) at Ny=17. The resulting rational has
canonical numerator/denominator digest

~~~text
5392faa3f534d55676507aadd9d455d2b2ef039882a18938ae2ee65aa7f743c7
~~~

and exact integer comparison proves

\[
B(17)<10^{-152}.
\tag{2}
\]

Because (1) increases with Ny, (2) covers all three B240 supports. This is an
exact theorem for the infinite analytic B234 operator outside the signed 8192
grid.

It still does not bind the retained-grid sampled/circulant action to the
infinite analytic operator. Consequently the finite residuals in section 2
are not a full analytic-operator residual enclosure.

## 4. Interpretation

B238 reduced the vertical collar while horizontal leakage grew. B240 reduces
horizontal leakage while the vertical collar grows. The total nevertheless
falls by 21.6% because horizontal leakage is dominant at these cutoffs. This
is the first completed alternating-direction rectangle after B238, but three
finite rows do not establish a cofinal sequence or a limit.

The next finite falsifier holds Ny=17 and increases Nz beyond 128. It must
reduce the enlarged vertical collar without returning the total residual. The
next proof gate remains a directed retained-grid comparison among the
infinite analytic profile, exact 96-term analytic profile, and sampled
binary64 DFT operator.

B240 proves no adjoint kernel, external-source incompatibility, stationary
root, trajectory control, global Navier--Stokes regularity, or Clay solution.
