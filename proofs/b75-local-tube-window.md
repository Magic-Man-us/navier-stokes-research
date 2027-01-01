# B75: an exact local tube extends the two-cutoff window

## Exact result and boundary

Let `c_0` be the normalized 44-mode B56/B57 datum at common dilation `L_c=4394`, and retain the
two B74 cutoff charts, exact signed Gram matrix, center Taylor polynomial, analytic remainder,
multi-tail bounds, and primitive interval formulas.  B75 changes only the scalar tail closure and
the radius supplied to those transfer formulas.  It first eliminates dissipation and the nonlinear
term together by an exact complete square.  It then replaces the single horizon-wide radius
polynomial by 256 exact rational local barriers.

The resulting two-chart certificate extends the B74 common interval to

```text
1/500,000,000 <= s <= 12,281,092,031,359,765/10^21.     (1)
```

Both charts pass `X,P,T,G,H_gamma,P2,D,-F` and all 32 B65 corner inequalities on every slab of an
18-slab gap-free rational partition.  The adjacent `10^-21` grid point has its own independently
rebuilt 256-row tube.  The adjacent rejection evaluates only the `T` lower enclosure, which is
negative in both charts.  Every other adjacent gate, `H_gamma` vertex, and corner is unassessed.

This is a short-time theorem for one fixed datum and two fixed diagnostic charts.  The endpoint is
relative to the exact grid, 256-row tube ledger, quantization, transfer formulas, and interval
schedule stated below.  It is not a continuum-optimal time and is not asserted to be optimal over
other partitions, row counts, quantizations, norms, tube constructions, or diagnostic enclosures.
The adjacent `T`-only rejection is not an opposite-sign theorem.  Nothing here proves a crossing,
recurrence, open-ball result, arbitrary-data continuation, blowup exclusion, or global regularity
theorem.  It proves no Clay Millennium problem solution.

## Locked predecessor

B75 is defined against these exact B74 source bytes:

| source | SHA-256 |
| --- | --- |
| `proofs/b74-joint-gram-parameter-window.md` | `f9553803ee2140c1f0ba3e13ade68b01499151c74d0e8cfbb18513a36caa26e2` |
| `tests/test_b74_joint_gram_parameter_window.py` | `f1d85e0dca6d3173736d371908763fb4290f634b47d12a9aa5e63aa1f1941a4b` |

The B74 deferred test already supplies the transitive B73 chain.  In particular, B75 does not
alter the datum geometry, Gram normalization, Taylor degree accounting, or physical `L_c` powers.

## Exact complete-square envelope

Retain B72's sharp rational nonlinear constant

```text
C=C_N^*=32,954,415/8.                                    (2)
```

B70's pre-absorption Galerkin error inequality is

```text
(1/2)(Y^2)' + Z^2
 <= mu(s)Y^2 + C Y^2 sqrt(Y^2+Z^2) + d(s)Y,              (3)
```

where

```text
Y=||(I+Lambda/L_c^2)e||_2,
Z=||(Lambda/L_c^2)^(1/2)(I+Lambda/L_c^2)e||_2,
mu(s)=sum_(n=0)^4 kappa_n s^n,
d(s)=sum_(j=4)^8 rho_j s^j.                              (4)
```

All `kappa_n` and `rho_j` in the locked B70 ledger are strictly positive.  Thus `mu`, `d`, and the
scalar comparison field introduced below are nondecreasing on the certified nonnegative interval.

For `Y>0`, put `x=Z/Y`, `theta=CY`, and `w=sqrt(1+x^2)>=1`.  After division by `Y`, the exact
combination of the nonlinear term and the full dissipation is

```text
Y[theta sqrt(1+x^2)-x^2]
 =Y[1+theta^2/4-(w-theta/2)^2].                          (5)
```

The unconstrained vertex `w=theta/2` belongs to `w>=1` exactly when `theta>=2`.  Therefore the
pointwise supremum in (5) is

```text
Phi_C(Y) = C Y^2,                    CY<=2,
           Y+(C^2/4)Y^3,            CY>=2.               (6)
```

The two formulas agree at `CY=2`; `Phi_C` is nonnegative, increasing, continuously differentiable,
and convex.  Consequently (3) implies

```text
Y' <= mu(s)Y+d(s)+Phi_C(Y)                              (7)
```

wherever division by `Y` is legitimate.

Equation (6) is also the exact envelope of B73's Young family.  Indeed, for
`alpha=beta+1/(4beta)` and `0<beta<=1/2`, dropping the retained dissipation below a radius `R`
requires `beta<=1/(CR)`.  Since `alpha` decreases on `(0,1/2]`, minimizing over the admissible
`beta` gives `beta=1/2` when `CR<=2` and the limiting choice `beta=1/(CR)` when `CR>=2`.  The two
resulting nonlinear terms are precisely (6).  Thus changing a fixed or horizon-dependent Young
parameter cannot improve (6) without using information absent from (3).

For ledger checking only, each quadratic row may attach the witness `beta=1/2`, while each cubic
row may attach `beta=1/(CR_i)`.  These reproduce the corresponding value of (6) through B73's
exact square identity.  They are rowwise algebraic witnesses, not one fixed parameter used to
derive (7).  On a cubic row the witness has zero boundary dissipation at `R_i`; this is not a loss
of first-exit coercivity because (10)--(13) use the strict row residual, not a retained `Z^2`
coefficient.

## Division-free local row barrier

The finite-dimensional proof does not divide by a possibly vanishing norm.  For `epsilon>0`, set

```text
R_epsilon=(Y^2+epsilon^2)^(1/2).                         (8)
```

Divide (3) by `R_epsilon`.  Positivity of `mu` and `d`, together with
`Y<=R_epsilon`, gives

```text
R_epsilon' + Z^2/R_epsilon
 <=mu(s)R_epsilon+d(s)
   +C R_epsilon sqrt(R_epsilon^2+Z^2).                   (9)
```

Applying the same square (5), now with `x=Z/R_epsilon`, proves directly

```text
R_epsilon' <=f(s,R_epsilon),
f(s,r):=mu(s)r+d(s)+Phi_C(r).                            (10)
```

No auxiliary `eta`, state-dependent Young parameter, or positive retained-dissipation coefficient
is used in (8)--(10).

Let `0=t_0<t_1<...<t_N=H`, let `R_0=0<R_1<...<R_N`, and suppose every exact row satisfies

```text
R_i-R_(i-1)-(t_i-t_(i-1)) f(t_i,R_i)>0.                 (11)
```

Choose `epsilon` smaller than the first strict row margin.  If `R_epsilon` first reached `R_1`
on the first row, integration of (10), monotonicity of `f`, and `R_epsilon(0)=epsilon` would give

```text
R_1 <=epsilon+(t_1-t_0)f(t_1,R_1),                      (12)
```

contradicting (11).  Inductively, the preceding row gives
`R_epsilon(t_(i-1))<R_(i-1)`.  A first reach of `R_i` on row `i` would then give

```text
R_i < R_(i-1)+(t_i-t_(i-1))f(t_i,R_i),                  (13)
```

again contradicting (11).  Letting `epsilon` decrease to zero proves `Y(s)<R_i` on row `i`, hence
`Y(s)<=R_N` on `[0,H]`.  This is an exact local first-exit argument, not a numerical ODE solver or
an assumed a priori tube.

## Deterministic 256-row rational tube

At the terminal horizon `H_*` in (1), set

```text
N=256,
Q=10^40,
Delta=H_*/256,
t_i=i Delta.                                             (14)
```

Given `R_(i-1)`, define

```text
G_i(r)=r-R_(i-1)-Delta f(t_i,r),
U=3/C.                                                    (15)
```

Starting above the integer `Q R_(i-1)`, the executable selects the least integer `n_i` for which
`G_i(n_i/Q)>0`, and sets `R_i=n_i/Q`.  The exact common search bracket checks
`G_i(R_(i-1))<0` and `G_i(floor(QU)/Q)>0`.  The function `G_i` is concave because `Phi_C` is
convex; therefore its positive set is an interval.  An exact doubling bracket followed by integer
bisection finds the first positive grid value rather than sampling an unproved root.  The stored
lower neighbor `(n_i-1)/Q` has nonpositive residual.  The executable also checks the exact slope

```text
1-Delta[mu(t_i)+Phi_C'(R_i)]>0.                          (15a)
```

and proves that the one-grid-unit root bracket does not cross `CR=2`.  Each row therefore locks
the root direction, branch, and strict barrier margin directly from the source coefficients.

All 256 rows pass.  Rows 1 through 250 lie strictly below `CR_i=2`; rows 251 through 256 have even
their lower root neighbor strictly above `CR=2`.  The
terminal radius is

```text
R_*=1359875459941971152611828327992623
    /2500000000000000000000000000000000000000
   =5.439501839767885...e-7,
C R_*=2.24069501276218... .                              (16)
```

Its fraction digest is
`701b623f969c28d3062cc0203fecf35f7194b5510c79bd5113d283cf5e83144f`.
With canonical `numerator/denominator;` serialization, the ordered rows
`(t_i,R_i,G_i(R_i),chi_i)`, where `chi_i` is zero on the low branch and one on the high branch,
have digest
`5cdb8e7d64272f8a25a2788cf8ef214c65996a9033d846101ff56ddfae8847cb`.
The 256 margin digest is
`4934cb2a232882a59dd59abae84c1ea31de18e63fec15bf1871854621a100fc3`.
The smallest row margin is approximately `2.78594e-43`, but every decision uses its exact positive
fraction.  Across the complete row ledger the largest numerator and denominator have 808 and 941
bits, respectively, for the canonical digest tuple stated above.

## Posterior dissipation and compactness

The local barrier did not retain a positive multiple of `Z^2`, so compactness is recovered after
the uniform `Y<=R_*` bound rather than assumed during its proof.  From
`sqrt(Y^2+Z^2)<=Y+Z` and Young's inequality,

```text
C Y^2 Z <=(1/2)Z^2+(C^2/2)Y^4.                          (17)
```

Substitution into (3) gives

```text
(1/2)(Y^2)' +(1/2)Z^2
 <=mu(s)Y^2+C Y^3+(C^2/2)Y^4+d(s)Y.                     (18)
```

Every term on the right is integrable and bounded independently of Galerkin dimension by the
exact tube and the locked polynomial coefficients.  Thus (18) supplies a uniform time-integrated
`Z^2` bound.  The existing weak compactness, lower semicontinuity, and finite-mode strong
convergence passage then recovers the same bound for the sealed strong solution.  This order is
essential: no pointwise `Z` bound and no tail Wiener norm is assumed to prove the tube.

## Fixed terminal-radius transfer schedule

The terminal radius `R_*`, not a separately reconstructed right-endpoint radius, is supplied to
every transfer enclosure on the B75 extension.  This is valid because the row proof gives
`Y(s)<=R_*` throughout `[0,H_*]`.  It also prevents an accidental mismatch between the tube used
for compactness and the radius used in an earlier diagnostic slab.

On each slab `[a,b]`, B74's joint-Gram stretching term remains

```text
L_c^3[ceil(sqrt(q(a)))+b^2 K_2+b^3 K_3]R_*,             (19)
```

and its analytic and multi-tail term remains

```text
L_c^6[(1/2)Q_>3(b)R_*+(1/2)P(b)R_*^2+C_lat R_*^3].      (20)
```

The generic and flux transfers are likewise rebuilt from their unchanged B74 formulas with
`R_*`.  The signed Gram ceiling is still taken at the correct slab endpoint dictated by the exact
convexity/monotonicity check.  No Taylor degree is moved between (19), (20), or the locked
finite-center remainder.

In units of `10^-21`, the gap-free B75 extension is

```text
[12280647058036572,12281003101787999],
[12281003101787999,12281074258660730],
[12281074258660730,12281088479469296],
[12281088479469296,12281091321511473],
[12281091321511473,12281091889496001],
[12281091889496001,12281092003008176],
[12281092003008176,12281092025693677],
[12281092025693677,12281092030227393],
[12281092030227393,12281092031133460],
[12281092031133460,12281092031314538],
[12281092031314538,12281092031350726],
[12281092031350726,12281092031357959],
[12281092031357959,12281092031359404],
[12281092031359404,12281092031359693],
[12281092031359693,12281092031359751],
[12281092031359751,12281092031359762],
[12281092031359762,12281092031359764],
[12281092031359764,12281092031359765].                  (21)
```

Each slab passes both charts, all eight required margins, and all 32 B65 corners by exact interval
arithmetic.  In slab order and then chart order, the margin and corner digests are

```text
a16427b67e88a5d4bb4321702a70a1ad335b13fad73fe4fe473c57dedf2878a3,
3b321c83415e0fda8465fd4e86ae09c7a1df3c26ce705dc63e169f49e6beb508. (22)
```

The smallest accepted schedule margin is approximately `4.00609e4`; its sign is decided from the
stored exact fraction.

## Endpoint and adjacent grid rejection

At `H_*`, exact point evaluation with the terminal tube gives positive values for all eight gates
and all 32 corners in both charts.  The point margin and corner digests are

```text
357be9565588642975b761157de830623ae66430d98d6df17f848fc6cb6bc6ff,
a4728448b79a8e53de2a8dca661fdb4005a77be1bdbedf3b6730d70b57952c4c. (23)
```

The `T` lower enclosure is approximately `+2.5769542266609485e5` in both charts.

At the adjacent point

```text
H_next=12,281,092,031,359,766/10^21,                    (24)
```

B75 rebuilds all 256 rows rather than reusing `R_*`.  The adjacent terminal-radius digest is
`a8a5a09412f5d587f5a7d28f773393e9359cb4fc1011ebdc571f6397f3152541`,
and its row digest is
`adee3d23cb11399f9454374ba7a28455e947ef92e49e6f5f79197f52641cf622`.
The boundary check evaluates only the two chart copies of the `T` lower enclosure.  They are
exactly equal, and the single common fraction has digest

```text
bc323df469ed4c09ae993ee35fe56bbcd94e28c8a28c8fbd9c7e571cc1aa1855. (25)
```

Both assessed values are negative, at approximately `-1.2833171154880032e5`.  The other gate
names, `H_gamma` vertex values, and all corners are deliberately not evaluated at (24), so B75
makes no claim about any of their adjacent signs.  This is only failure of the frozen
rational-grid tube-plus-`T`-enclosure construction at the adjacent point.  A negative lower
enclosure does not prove that the exact diagnostic is negative, and (24) proves neither an
opposite sign nor failure on any open time interval.  It does not establish a continuum maximum
or exclude a stronger ledger, norm, transfer estimate, or interval partition.

## Executable evidence and fail-closed boundary

The companion executable is
[test_b75_local_tube_window.py](../tests/test_b75_local_tube_window.py).  It is required to lock the
two B74 source hashes above; reconstruct `Phi_C` and its complete-square branches; rebuild every
rational tube row from `mu`, `d`, and the integer-grid rule; verify the posterior compactness
inequality; reconstruct every fixed-radius transfer, slab, gate, and corner; and reject coordinated
source, row, branch, radius, schedule, endpoint, adjacent-boundary, and scope forgeries through
fail-closed Pydantic v2 models.  Its deferred test must replay B74's transitive certificate.

B75 certifies only the fixed datum, charts, exact interval, 256-row `Q=10^40` ledger, and schedule
stated here.  It makes no parameter-optimal, ledger-optimal, grid-optimal, norm-optimal,
continuum-optimal, invariant-neighborhood, arbitrary-data, global-regularity, or Clay claim.
More specifically, the adjacent failure is only a terminal-radius rational-grid enclosure
boundary; the rowwise barrier parameter is not one fixed parameter for the whole interval; and
zero boundary coercivity on a cubic row is not a loss of strict first-exit coercivity.  No
continuum-optimal endpoint or parameter theorem is claimed.  No crossing, recurrence, open-ball,
or P1 conclusion is proved.  No arbitrary-data continuation or blowup exclusion is proved.  No
global regularity theorem is claimed, and no Clay Millennium problem solution is claimed.
