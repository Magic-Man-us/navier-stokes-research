# B95 final certificate review

## Verdict

**ACCEPT. No actionable findings.**

Reviewed bytes:

```text
29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e
  proofs/b95-lattice-shear-wiener-basin.md
7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04
  tests/test_b95_lattice_shear_wiener_basin.py
```

The proof is a conditional invariant-lattice basin theorem. It does not certify that the frozen
B56/B93 trajectory enters the basin. The executable preserves that boundary with strict frozen
Pydantic ledgers and negative mutation tests.

## Independent source and lattice replay

An independent replay did not import the B95 executable and used its own canonical exact-field
serializer. It reproduced all six direct source locks and the exact B56 launch:

```text
launch support                         44
horizontal-mean shear modes             4
non-horizontal modes                   40
launch field digest
  090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
shear digest
  1626639e018e721fb189ab59a5da85e44753cad37937b47f70722b37d8386690
shear A                              22/9
shear D                              26/9
```

The basis vectors `(-46,9,0)`, `(9,46,0)`, `(0,0,1)` have determinant `-2197`; the horizontal
Gram matrix is `diag(2197,2197)`. Every launch horizontal projection has exact integer coordinates
in that lattice. The independent minima and labels are

```text
invariant nonzero-horizontal gap       2197
integer R1 divisor                       46
launch-occupied horizontal minimum  48268090
```

The proof uses only the invariant gap `2197`. The executable correctly keeps the later B80-center
value `186745` separate and uses it only as a rejected forgery.

## Mathematical review

The horizontal mean is a divergence-free, mean-zero shear, so its self-interaction vanishes.
Horizontal support makes every shear/complement cross output non-horizontal. Pairing the rotational
bilinear form before taking magnitudes gives one output derivative and the exact split factors.

With

```text
A =sum |S_m|,
D =sum |m||S_m|,
R =sum |q_k|,
R1=sum |k||q_k|,
R2=sum |k|^2|q_k|,
```

the independently checked ledger is

```text
R<=R2/2197,
R1<=R2/46,

D^+A<=-A+2R R1,
D^+D<=-D+4R R2,
D^+R<=-[1-(A+R)/23-2D/2197]R2.
```

The factors `2,4,2` are accounted for by the symmetric cross term, the squared output triangle
bound with two ordered slots, and the ordered complement self-convolution. In particular, the
proof carries an independent `D` partial sum with output weight one, heat weight three, and forcing
factor four.

The infinite-dimensional passage is sound at the declared positive-time handoff. On every compact
interval beginning at `t0+epsilon`, parabolic smoothing makes the polynomial coefficient sums
absolutely summable. The proof differentiates only finite output cutoffs, integrates first, and
passes each nonnegative majorant and dissipation monotonically. Wiener continuity preserves the
strict gate at `t0+epsilon` and permits the integrated limit as `epsilon` decreases to zero. No
infinite coefficient sum is differentiated at the handoff.

The general strict gate

```text
c+(A0+R0+R0^2/(23c))/23+2(D0+4R0^2/c)/2197<1
```

returns the bracket strictly above `c`; continuity therefore rules out a first exit. It yields the
stated integrated `R2` cap, uniform `A,D,R` bounds, and decay

```text
R(t)<=R0 exp[-2197c(t-t0)].
```

## Exact box and restart ledger

At the inclusive corner `c=1/2`, `A0=3`, `D0=4`, `R0=4`, exact arithmetic gives

```text
Amax                         101/23
Dmax                            132
total Wiener cap K           193/23
returned bracket use    563677/1162213
full gate left         2289567/2324426
strict gate margin       34859/2324426
```

The zero-radius Wiener restart uses `beta(h)^2<3h/4`. At `h=1/1000`,

```text
[4K sqrt(3h/4)]^2=111747/132250<1,
restart margin=20503/132250.
```

The heat-centered error ball therefore has a common self-map and contraction interval at every
trajectory time. Local Wiener uniqueness glues each restart to the existing solution, so the
bounded unweighted Wiener norm excludes a finite maximal time.

## Executable and mutation review

All certificate models are strict, frozen, and extra-forbidding. The focused mutations reject:

- changed proof or source hashes;
- replacement of the invariant gap by an occupied-center gap;
- changed lattice determinant or launch shear;
- every derivative, forcing, and gap-conversion factor tested;
- changed general-gate or box arithmetic;
- removal of cutoff, independent-`D`, trace-continuity, or epsilon-handoff semantics;
- changed restart norm, horizon, contraction ratio, or margin; and
- expansion of the theorem scope or removal of a nonclaim.

Verification:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v \
  .venv/bin/python -m pytest -q tests/test_b95_lattice_shear_wiener_basin.py
# 7 passed in 5.61s; exit 0; wall 5.84s; peak RSS 130,088 KiB; swaps 0

.venv/bin/ruff check tests/test_b95_lattice_shear_wiener_basin.py
# All checks passed!

.venv/bin/ruff format --check tests/test_b95_lattice_shear_wiener_basin.py
# 1 file already formatted

# independent source/lattice/rational replay
# exit 0; wall 0.21s; peak RSS 62,368 KiB; swaps 0
```

## Truth boundary

B95 proves global continuation only after a lattice-supported handoff satisfies its complete
full-tail `A,D,R` gate. It proves no B56/B93 basin entry, validates no bridge trajectory, accepts no
finite retained grid as the full tail, and covers no support outside the invariant lattice. It is
not an arbitrary-data regularity theorem, a blowup or singularity result, or a Clay Millennium
problem solution.
