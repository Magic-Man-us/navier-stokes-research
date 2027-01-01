# Pressure--Riccati kinetic-ball storage no-go Python findings

Status: implemented, independently reviewed, and sealed for commit.

## Existing authority

Commit `d5ad79e` seals the turnover-window source packet with mathematical
payload SHA-256
`e41ebb884755c0ec46fb77ad093ac4724df5a529b9f53d9d74152b28a2995b61`.
For its negative witness `-v`, the rescaled initial coefficients are

```text
r(-v)=-2/9,
H(-v)=Q_p(-v)/E(-v)=268/27,
G(-v)=Q_nu(-v)/E(-v)+r(-v)P(-v)/E(-v)=4/27.
```

The last identity is also the coefficient of `epsilon` in
`Qcal_epsilon(-v)=268/27+(4/27)epsilon`.

## Repository search

No existing packet rules out endpoint or storage terms uniformly bounded on
kinetic-energy balls for this true-Navier--Stokes pressure--Riccati density.
The closest exact records concern normalized kinetic crossing tolls, abstract
history countermodels, and periodic-dilation warnings. None uses the
high-frequency heat limit and the exact positive `G(-v)` sign.

## New exact scaling

Fix physical amplitude `a>0`, viscosity `nu>0`, and integer frequency `n>=1`.
For

```text
u_(a,n)(t,x)=a V^eta(nu n^2 t,nx),
eta=a/(nu n),
V_s=Delta V+eta N(V),
V(0)=-v,
```

integer periodicity makes the transformation exact on the same torus. The
pressure--Riccati correction is

```text
Qcal_nu(u)=a^2 n^2 H(V)+nu a n^3 G(V).
```

As `n` grows, `eta` tends to zero and the rescaled solution converges locally
to the heat flow. Continuity preserves `r<0`, `G>0`, and bounded `H` on a
fixed rescaled interval. The physical unweighted integral then grows like
`a n`, while the additive constant contributes `O(n^-2)`.

Kinetic energy is nonincreasing and integer dilation preserves the spatial
average, so every endpoint stays in the fixed ball
`||u||_2<=a||v||_2`. Any storage functional uniformly bounded on that ball has
an `O(1)` endpoint difference and cannot close the inequality.

## Exact ceiling

The result applies to the literal all-state positive-part formulation and is
independent of finite `theta`, because `r_+=0` on the constructed interval.
It does not address a bound stated only on `r>=0`, storage unbounded on fixed
`L2` balls, derivative-sensitive storage, delayed/fixed-horizon estimates,
global regularity, blowup, or a Clay case.

The existing turnover-window artifacts are hash-bound and remain
byte-unchanged. The new packet will authenticate rather than edit them.

## Red-green record

The first focused invocation was run before the owned module existed. Pytest
failed during collection with `ModuleNotFoundError` and exit code `2`. That was
the required real red: no placeholder module or pre-passing test existed.

The first complete focused run after implementation found one documentation
failure: the proof used capitalized `Integer frequency is essential`, while the
scope test required the exact lower-case phrase. After repairing the document
and regenerating the summary, the focused suite passed `25` tests.

A later mathematical review found that JavaScript string escaping had removed
several inline TeX delimiters, converted `theta` to a literal tab plus `heta`,
and dropped some `qquad` backslashes. It also found that per-volume values had
been displayed as raw integrals. The proof now writes, for example,
`K(v)/V0=12`; all malformed markup was repaired; and the focused test scans the
raw documents for tabs, the malformed `,qquad` token, and the normalized
kinetic-energy formula.

## Independent review repairs

The first implementation review found a material certificate weakness. The
new invariant validator compared its fields only to constants in the same new
module. A mutation of the claimed kinetic energy from `12` to `13` could
therefore be made self-consistent while retaining the authenticated upstream
digest. The final implementation removes that circular trust:

- it authenticates both the turnover-window and instantaneous mathematical
  payload digests;
- it invokes the upstream Gaussian-rational Fourier reconstruction;
- it computes kinetic energy from the authenticated Fourier field;
- it derives the negative-ray signs and then `r`, `H`, and `G`;
- a re-signed certificate with kinetic energy `13` is rejected.

The same review found that Boolean values were accepted as rational scalar
inputs by the public exact helper. Every rational input now must be an actual
`Fraction`, and Boolean cases are tested separately. It also requested explicit
definitions of `H` and `G`, fixed-finite `C0`, the full dependence of `n0`, and
uniform definitions of `g` and `h`; each is now part of the mathematical
payload and proof.

Two independent mathematical passes found no error in the final covariance,
signs, Sobolev continuity, or endpoint argument. They confirmed that the bound
must be uniform on the entire fixed `L2` ball; pointwise boundedness or an
informal local-boundedness statement would not suffice in infinite dimensions.

## Verification record

The completed focused suite passes `25` tests. The adjacent pressure chain
passes `104` tests across the kinetic-storage, turnover-window, instantaneous
pressure--Riccati, and quartic-strain packets. Ruff check, Ruff format check,
and strict mypy pass on the owned module and test.

The general Python scanner parsed `457` files with zero parse errors and
reported `1,465` repository-wide review prompts: `1,407` incomplete-annotation
prompts and `58` broad-exception prompts. Its seven prompts in the new module
are false positives on fully annotated Pydantic methods with `Self` returns.
The Pydantic scanner found `374` repository-wide baseline findings and no
finding in the new module or test.

The final hostile review independently re-derived the covariance, recomputed
the exact invariants at a nontrivial amplitude and frequency, audited the local
analytic and storage quantifiers, replayed the canonical verifier, reran all
focused and adjacent tests, and returned no actionable findings.

Final hashes:

```text
mathematical payload  26c5d54a1fb25ceee461c2b8cf6ea85dd7090b9948fde1cb474875108879ad1a
certificate file      4ededfe2ad02206c0285abd911bdf03c9d03451c2aba711ca54395d130221d0a
summary file          b85fc28c3e6b9c0f9116a8eb6f95f85e6b99dd2ebade04091103cf871097e545
```
