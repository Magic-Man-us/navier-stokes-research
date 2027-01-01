# B106: exact directed intermediate-time handoff frontier

Date: 2026-08-29

## Verdict and exact scope

This reconstruction proves two new finite first-Picard center enclosures from
the frozen B96 implementation:

```text
T35 = 7/20000000 = 3.5e-7:
  A(c(T35)) < 22/9,
  D(c(T35)) < 26/9,
  R(c(T35)) < 13/25.

T4 = 1/2500000 = 4e-7:
  A(c(T4)) < 22/9,
  D(c(T4)) < 26/9,
  R(c(T4)) < 7/50.
```

Here `c=H+D1` is the 658-mode first-Picard center, not the Navier--Stokes
solution.  The exact B95 arithmetic below proves conditional handoff theorems:
if the complete remainder `w=u-c` exists through an endpoint and satisfies any
one of the stated full-tail boxes, the B95 gate is strict at that endpoint.

No remainder box is proved here.  In particular, B92's explicit first slab has
length only `1/1024000000000`, far shorter than either new time.  B106 therefore
does not itself prove that the B56 solution exists through `T35` or `T4`, enters
B95, or continues globally.  A future full trajectory/remainder validator must
own that missing interval and every Fourier mode.

The exact primitive `c7` pair is evaluated only as a formal `t^7` diagnostic.
There is no proved Taylor convergence or Taylor remainder at either endpoint,
so that diagnostic is not an actual primitive-shell bound and is not used in
any center cap or B95 gate.

## Frozen permanent provenance

Every proof-critical input used here matched its SHA-256 lock:

| artifact | SHA-256 |
| --- | --- |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `tests/test_finite_support_clean_edge_obstruction.py` | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |
| `proofs/b92-decreasing-radius-first-slab.md` | `910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e` |
| `tests/test_b92_decreasing_radius_first_slab.py` | `47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195` |
| `proofs/b95-lattice-shear-wiener-basin.md` | `29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e` |
| `tests/test_b95_lattice_shear_wiener_basin.py` | `7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04` |
| `research/b95-final-certificate-review.md` | `014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8` |
| `proofs/b96-first-picard-entry-frontier.md` | `c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `research/b96-final-certificate-review.md` | `d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a` |

The B96 reconstruction regenerated the 44-mode launch and all 630 nonzero exact
rate groups.  Their permanent digests were again

```text
launch field:
  090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4

rate groups:
  fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed.
```

All 630 groups were retained and no `D1` group had horizontal-mean output.
Thus `A(c)=A(H)` and `D(c)=D(H)`, while `R(c)` is bounded without assumed
cancellation by the directed triangle sum `R(H)^+ + R(D1)^+`.

The current repository `HEAD` has advanced beyond the historical commit named
inside B96.  This handoff relies on the exact permanent byte locks above, not on
an assertion that current `HEAD` still equals B96's historical writing commit.

## Directed arithmetic reconstruction

B106 calls B96's proof-bearing arithmetic directly:

1. all modes, rates, and Gaussian-rational grouped coefficients are exact;
2. coefficient Euclidean norms use B96's rational upward square-root ceiling
   with denominator `10^12`;
3. each exact endpoint time is converted to a terminating Decimal;
4. every 90-digit exponential is correctly rounded to nearest-even and widened
   by one adjacent representable Decimal on both sides;
5. nonresonant Duhamel factors use slow-exponential upper minus
   fast-exponential lower, then upward division by the exact positive gap;
6. resonant factors use an upward product of exact time and exponential upper;
7. every nonnegative product and accumulation, including the final
   `R(H)^+ + R(D1)^+`, uses B96's `ROUND_CEILING` `_multiply_up` and `_add_up`.

The largest reconstructed output and input rates remain `2431226564` and
`1448042700`.  Their products with `T35` and `T4` terminate exactly well inside
the ambient 28-digit context before the 90-digit exponential call.  Therefore
the earlier B96 outwardness audit applies unchanged at these two rational times.

The pytest deliberately compares the 90-digit directed result against a
default 28-digit Decimal `heat_R + D1_R` and requires them to differ.  Merely
combining the two long Decimals with the ambient default context cannot satisfy
the frozen center values.

## Exact finite-center enclosures

### `T35=7/20000000`

The directed reconstruction gives:

```text
A(H)^+
 =2.44444312222433583093800622646460423405052048996665327602278935687039843584409823946304911

D(H)^+
 =2.88888694444854916189030411834535438897082754030682575559343647513438778831808919418366925

R(H)^+
 =0.0780760838545007057848208129158983249324637567757874229937989548137774527067353039686122248

R(D1)^+
 =0.437223388239452511099944751799375528671247296934964365305315466981821421614147719002567927

R(c)^+=_add_up(R(H)^+,R(D1)^+)
 =0.515299472093953216884765564715273853603711053710751788299114421795598874320883022971180152.
```

Converting each terminating Decimal exactly to a rational proves

```text
A(H)^+ < 22/9,
D(H)^+ < 26/9,
R(c)^+ < 13/25,

13/25-R(c)^+
 =0.004700527906046783115234435284726146396288946289248211700885578204401125679116977028819848.
```

The canonical B106 center payload digest is

```text
8c5e896b823f08512904328cd78d018421337205d5d56dedc305ca81c99db146.
```

### `T4=1/2500000`

The directed reconstruction gives:

```text
A(H)^+
 =2.44444293333561777496415026275445462324995273084151481576497823243230161129024441981056906

D(H)^+
 =2.88888666667107554994963385670890941716656075057256867911649614884908288260165496230825740

R(H)^+
 =0.00698859325762752573594642169995246912583006302208183074318960147423359581169608459705377364

R(D1)^+
 =0.130785098720195211852560447057681846264868010537485220465738716598673038128160545373554741

R(c)^+=_add_up(R(H)^+,R(D1)^+)
 =0.137773691977822737588506868757634315390698073559567051208928318072906633939856629970608515.
```

Exact rational comparison proves

```text
A(H)^+ < 22/9,
D(H)^+ < 26/9,
R(c)^+ < 7/50,

7/50-R(c)^+
 =0.002226308022177262411493131242365684609301926440432948791071681927093366060143370029391485.
```

The canonical B106 center payload digest is

```text
12fcb9f7b77b232fd2b00cc75db89f12596fae58f6f0374557298a64ad5fab10.
```

These are rigorous finite-center upper enclosures.  They do not enclose `w`.

## Exact B95 gate and the `c` optimization

For total endpoint values `A,D,R`, B95 requires some `0<c<1` such that

```text
G(c)
 =c+(A+R+R^2/(23c))/23+2(D+4R^2/c)/2197
 <1.
```

The `c` in this section is B95's scalar bootstrap parameter, not the
first-Picard center `c(t)=H(t)+D1(t)`.

Collecting the two quadratic charges gives exactly

```text
1/23^2+8/2197
 =1/529+8/2197
 =6429/1162213,

G(c)
 =c+(A+R)/23+2D/2197+(6429/1162213)R^2/c.                 (1)
```

For fixed `A,D,R>0`, the `c`-dependent part is `c+qR^2/c`, with
`q=6429/1162213`.  It is strictly convex on `c>0`:

```text
G'(c)=1-qR^2/c^2,
G''(c)=2qR^2/c^3>0,
c_*=R sqrt(q).
```

Here `sqrt(q)=0.0743753201899530200...`.  The exact rational choices below are
near the corresponding optima while keeping every terminal gate rational.  This
optimization concerns only the free B95 bootstrap parameter for a fixed total
box; it does not prove that the endpoint lies in that box.

The gate is increasing in each of `A,D,R` for fixed positive `c`.  Therefore a
strict positive margin at a rational upper corner is sufficient for every
actual endpoint below that corner.

## Conditional full-remainder boxes

Let

```text
w(T)=u(T)-[H(T)+D1(T)].
```

Every error cap below must include the complete infinite-dimensional remainder:
all shear and non-horizontal modes, retained and unresolved modes, and every
truncation, timestep, and roundoff contribution.  The boxes are not finite-grid
budgets.

### Original conservative boxes

The four originally proposed boxes are all exact and strict:

| time | required `(A(w),D(w),R(w))` | total upper corner `(A,D,R)` | `c` | exact margin `1-G(c)` |
| --- | --- | --- | --- | --- |
| `T35` | `(3,10,13/4)` | `(49/9,116/9,377/100)` | `3/10` | `89145349/3486639000` |
| `T35` | `(1/2,1,15/4)` | `(53/18,35/9,427/100)` | `1/3` | `544831877/11622130000` |
| `T4` | `(3,10,7/2)` | `(49/9,116/9,91/25)` | `3/10` | `42695749/871659750` |
| `T4` | `(1/2,1,17/4)` | `(53/18,35/9,439/100)` | `1/3` | `283764173/11622130000` |

For example, the first row has exact gate left
`3397493651/3486639000`; the displayed margin is its complement to one.
The other gate-left fractions are frozen in the pytest as well.

### Preferred balanced boxes with wider `R`

Using common total-state targets makes the two times directly comparable:

| time | required `(A(w),D(w),R(w))` | total upper corner `(A,D,R)` | `c` | exact margin |
| --- | --- | --- | --- | --- |
| `T35` | `(3,10,82/25)` | `(49/9,116/9,19/5)` | `3/10` | `699973/34866390` |
| `T4` | `(3,10,183/50)` | `(49/9,116/9,19/5)` | `3/10` | `699973/34866390` |
| `T35` | `(1/2,1,97/25)` | `(53/18,35/9,22/5)` | `1/3` | `1308789/58110650` |
| `T4` | `(1/2,1,213/50)` | `(53/18,35/9,22/5)` | `1/3` | `1308789/58110650` |

All four are strictly wider in remainder `R` than their corresponding original
boxes:

```text
T35 large-AD:  82/25-13/4 =3/100,
T35 small-AD:  97/25-15/4 =13/100,
T4  large-AD: 183/50-7/2  =4/25,
T4  small-AD: 213/50-17/4 =1/100.
```

For the large-AD total `R=19/5`, `c_*=0.2826262167...`; the rational
choice `3/10` leaves margin `699973/34866390>0`.  For the small-AD total
`R=22/5`, `c_*=0.3272514088...`; `c=1/3` leaves margin
`1308789/58110650>0`.

Consequently, if a full validator proves any balanced endpoint error box, then
subadditivity and the strict center cap put the complete endpoint strictly below
the displayed total corner.  Equation (1) passes with the displayed margin, so
the locked B95 theorem applies.  This is the core conditional handoff theorem;
it remains an implication because its antecedent is unproved.

### Optional aggressive round targets

Two closer-to-frontier total boxes also pass exactly:

| family | total upper corner `(A,D,R)` | `c` | exact margin |
| --- | --- | --- | --- |
| large-AD | `(49/9,116/9,39/10)` | `29/100` | `18798071/10111253100` |
| small-AD | `(53/18,35/9,9/2)` | `1/3` | `15829/4648852` |

Their corresponding remainder-`R` caps would be

```text
                    T35       T4
large-AD:          169/50     94/25
small-AD:          199/50    109/25.
```

The margins are positive but appreciably thinner.  These are optional aggressive
targets for a later validator, not necessary assumptions for the core balanced
handoff theorem and not evidence that such remainder bounds hold.

## Formal primitive-pair diagnostic only

B96 exactly constructs the targeted Hermitian pair in `c7` at
`(9,46,0)` and `(-9,-46,0)`, with common positive vertical coefficient `C`.
Evaluating only this formal term gives the exact rational diagnostic

```text
F7(t)=2 C t^7.
```

At the two new times:

| time | `F7(t)` decimal display | exact-fraction digest |
| --- | ---: | --- |
| `T35` | `0.06333506507058796041061444554513264226996802628269...` | `8967cb0b023cc72cacafc0d8888a16a9d0c293c7ad879bea1a5a0e5f9925d77f` |
| `T4` | `0.16128272401430609251859454297330681093974204899417...` | `1017e238c8ef0688c170307bd7fe573d11f76b86527f8a7c486fcb134594ff45` |

The digest is SHA-256 of the reduced exact text `numerator/denominator`; the
pytest reconstructs it from B96's exact Gaussian-rational coefficient.

This table proves only an evaluation of one formal coefficient.  It proves no
Taylor radius, convergence at either time, higher-coefficient sum, remainder,
or cancellation control.  It therefore supplies no lower or upper bound on the
actual primitive shell, no bound on `w`, and no evidence for or against B95
entry.  A theorem promotion would require a full Taylor convergence and
remainder closure owning every coefficient and Fourier mode.

## Falsifiable verification artifact

The pre-promotion exact test artifact was:

```text
/tmp/test_b106_intermediate_handoff_frontier.py
SHA-256
  9422268b8081788a7013b8093e04b253cfc7a1a3ae624e92b03c8156a506f304
```

It is promoted permanently as
`tests/test_b106_intermediate_handoff_frontier.py`.  The permanent executable
also locks this proof.  Its final stable hash is recorded in `README.md`, the
research journal, and the final hostile review; it is intentionally not
embedded here, avoiding a circular proof/test hash dependency.

Its behavior matrix is:

| risk | owning exact gate |
| --- | --- |
| stale B56/B92/B95/B96 source or B106 proof | all eleven upstream permanent SHA-256 locks, the B106 proof lock, and launch/rate-group reconstruction |
| default Decimal addition masquerading as directed arithmetic | exact 90-digit values, canonical digests, explicit inequality against a 28-digit default sum |
| lost endpoint strictness | exact `Fraction(Decimal)` comparisons against all six center caps |
| missing B95 factor | equality of expanded and collected formulas with `q=6429/1162213` |
| incorrect original, balanced, or aggressive corner | exact full-corner reconstruction and exact positive margin |
| widening mislabeled | exact comparison of all four balanced `R(w)` caps against the original caps |
| formal `c7` promoted to trajectory evidence | exact fraction digests plus locked B96 Taylor-remainder nonclaim |

The bounded verification commands were:

```text
.venv/bin/python -m pytest -q tests/test_b106_intermediate_handoff_frontier.py
  16 passed in 0.55s

.venv/bin/ruff check tests/test_b106_intermediate_handoff_frontier.py
  All checks passed!

.venv/bin/ruff format --check tests/test_b106_intermediate_handoff_frontier.py
  1 file already formatted

.venv/bin/python -m py_compile tests/test_b106_intermediate_handoff_frontier.py
  passed
```

The proof, executable, and hostile review are now permanent repository
artifacts.  The historical hostile probe remains a hashed `/tmp` review
artifact and is not promoted as theorem machinery.  Pre-existing unrelated
untracked artifacts are outside this packet.

## Final theorem/non-theorem boundary

Proved here:

1. the locked 44-mode launch and complete 630-row first-Duhamel rate ledger
   reconstruct;
2. the finite first-Picard center satisfies the six directed strict caps at
   `T35` and `T4`;
3. the exact B95 formula has collected coefficient `6429/1162213` and the stated
   rational `c` optimization;
4. all original, balanced, and optional aggressive total corners have the exact
   positive margins displayed; and
5. each error box is a sufficient conditional antecedent for B95, provided it
   is proved for the complete remainder of the same lattice-supported solution.

Not proved here:

- existence or validated evolution of the B56 solution from B92's first-slab
  endpoint to `T35` or `T4`;
- any complete `A(w),D(w),R(w)` remainder box;
- that a retained finite grid is the full Fourier tail;
- actual B95 entry or unconditional global continuation of B56;
- Taylor convergence, a Taylor remainder, or an actual primitive-shell value;
- any arbitrary-data regularity, singularity, blowup, maximality, or Clay
  Millennium problem conclusion.
