# Primary-source index

See [full citations](../REFERENCES.md) and the [file inventory](../provenance/source-files.csv) for the five papers used in the original archive. File hashes and line references identify those versions. Follow the primary links to obtain the papers.

## Ayala--Protas, instantaneous fixed-enstrophy predecessor

- Primary source: <https://arxiv.org/abs/1605.05742>
- Verified TeX SHA-256: `55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7`
- Lines 592--609: the instantaneous fixed-enstrophy maximizing branch.
- Lines 625--638: the zero-mean, divergence-free `H^2` constraint and optimization problem.
- Lines 863--904: derivative-free line search and continuous optimize-then-discretize method.
- Lines 1055--1069: the printed unit-enstrophy seed and equal `1/(48 pi^2)` coefficients.
- Lines 1905--1917: pseudo-spectral evolution, semi-implicit RK3, filtering, and resolution range.
- Lines 2420--2437: the proposed finite-time terminal-enstrophy successor problem.

The paper supplies the instantaneous predecessor and continuation seed for Gate 8A. Direct
Parseval normalization of the printed equal coefficients is a repository check, not an author
claim; the archived source is not treated as a normalized numerical fixture.

## Kang--Yun--Protas, finite-time terminal-enstrophy optimization

- Primary source: <https://arxiv.org/abs/1909.00041>
- Verified TeX SHA-256: `d2f28ea33226428a44e526b0766ac151b75d5e3d8d8cb904418084ed79afa384`
- Lines 571--604: periodic unit cube, unforced equation, `nu=0.01`, and energy/enstrophy definitions.
- Lines 788--814: fixed-`E0`, fixed-`T` terminal-enstrophy objective and constraint.
- Lines 891--936: directional derivative and linearized Navier--Stokes system.
- Lines 911--920 and 960--970: printed terminal `+Delta u` sign used by the source adjoint.
- Lines 1171--1195: pseudo-spectral spatial method, semi-implicit RK4, Gaussian filtering, and grids.
- Lines 1207--1225: the source's forward finite-difference gradient validation.
- Lines 1365--1377: directional enstrophy definitions and the printed sum identity.
- Lines 1479--1524: asymmetric-branch least-squares fit `0.224 E0^1.490` on `100 <= E0 <= 1000`.
- Lines 1341--1345, 1386--1389, 1886--1893, and 1957--1964: inconsistent `T=0.12`/`T=0.13`
  labels for `E0=1000`.

Gate 8A differentiates this repository's strict-dealiased integrating-factor RK4 map. Its terminal
sign, component normalization, exact six-node schedule, and numerical method are repository
derivations or preregistrations and are not attributed to the paper. See
[`research/g2-primary-source-audit.md`](../research/g2-primary-source-audit.md).

## Chemin--Gallagher, periodic large-data regularity

- Primary source: <https://www.numdam.org/article/ASENS_2006_4_39_4_679_0.pdf>
- Verified PDF SHA-256: `2a6d5b40821f5e0e818a3dee70dd34159d068a34112f18cd6188238a2dcb23b4`
- Verified text SHA-256: `4e38cafc1dac6279a063d3dc87d5bc6cd0b06ca16b185f5ccf37f31cff8dc2b1`
- Lines 87--103: vertical mean operator and its heat-semiflow evolution.
- Lines 125--149: the bilinear term, hypotheses, forced remainder, and 2D background.
- Lines 151--159: Theorem 1 and its non-explicit constant and exponential gate.
- Lines 241--249: the perturbed Navier--Stokes system and exact forcing.
- Lines 568--584: Theorem 4.
- Lines 591--610: the Duhamel formulation.
- Lines 615--635: the fixed-point map.
- Lines 640--665: the weighted solution space.
- Lines 675--687: the exponential operator bound and fixed-point estimate.
- Lines 939--966: the application with zero initial remainder and cross forcing.

This source selects the B88 split into a global 2D3C background, vertical heat shear, and forced
three-dimensional remainder.  Its general theorem is not applied as a certificate for the frozen
datum: the published constant is non-explicit and its exponential stability loss is far too coarse
for the available scalar bounds.  B88 must replace that loss with a validated mode-resolved
propagator and a fully charged finite-time enclosure.

## Lessard, verified discrete convolutions

- Primary source: <https://www.math.mcgill.ca/jplessard/Publications_files/rig_FFT.pdf>
- Verified PDF SHA-256: `7aa95cd14c5114d6d437169fb30b9229028f76eee9ee3cf6a922d877badf726f`
- Verified text SHA-256: `227ec1edd27f68ad3953d2d408d07a1304c967e4f8bfec22b18a573137af08b8`
- Lines 46--77: weighted `ell^1` spaces, admissible weights, and the Banach-algebra motivation.
- Lines 138--185: the finite convolution problem and its multidimensional extension.
- Lines 200--398: zero-padded DFT convolution and the interval-FFT requirement.
- Lines 401--485: the weighted Banach-algebra convolution bound.
- Lines 488--520: intersection of verified finite enclosures with analytic tail bounds.
- Lines 689--739: the a posteriori steady-PDE example and radii-polynomial context.

This source supports B89's separation between a verified finite center convolution and a distinct
analytic infinite-tail estimate.  B89 proposes exact integer NTT/CRT in place of the source's
interval FFT for the finite dyadic center only.  It does not attribute time propagation, a
Navier--Stokes tail enclosure, or a B87 handoff to this paper.

## Cyranka, rigorous forward integration of dissipative PDEs

- Primary source: <https://doi.org/10.1007/s10915-013-9749-1>
- Verified PDF SHA-256: `ed490d3cb6f2287f6046cc61f592956e7b3328d2003f19ac7235400813a1b77d`
- Verified text SHA-256: `0f74f03fdf6922ccc91aa1aa986773bfc72af1f8f4cc01c759bd2b0db52f1658`
- Lines 19--29: abstract and definition of a rigorous set-valued output.
- Lines 40--57: propagation of a connected set guaranteed to contain the exact solution.
- Lines 94--112: the infinite Fourier ODE representation.
- Lines 123--136: higher-dimensional Navier--Stokes is prospective rather than executed here.
- Lines 145--157: interval FFT, wrapping, derivatives, and aliasing obligations.
- Lines 462--528: set propagation, Taylor expansion, and Lohner representation.
- Lines 879--914: Galerkin versus full differential-inclusion calculations and tail influence.
- Lines 1295--1311: conclusion and the stated future higher-dimensional objective.

This paper supplies a primary standard for what a rigorous trajectory means: the computation must
propagate sets containing the exact solution, not only floating centers.  Its reported tests do not
provide a ready-made three-dimensional Navier--Stokes validator, so B89 keeps the time-slab,
wrapping, differential-inclusion, and tail obligations open.

## Okumura, inhomogeneous Sobolev profile decomposition

- Primary source: <https://arxiv.org/abs/2109.08176v3>
- Downloaded from: <https://export.arxiv.org/e-print/2109.08176>
- Verified TeX SHA-256: `b532d8d0498abb011eab5deb533b0fd2791b43bc0f2e1bbd8894799b8d088f92`
- Lines 1945--2025: Theorem 3.8, including translation-separated profiles, weak limits,
  the Sobolev energy estimate, and residual vanishing in every subcritical Lebesgue space.
- Lines 2026--2032: the exact Hilbert-space norm decomposition available when `p=2`.
- Lines 1880--1943: the translation cocompactness lemmas behind the residual estimate.

The TeX was downloaded and checked locally but is not redistributed by this repository. The
Euclidean stretching proof uses Theorem 3.8 with `m=1`, `p=2`, `N=3`, and `q=3`, through its
finite-dimensional product extension. Its stretching decoupling, solenoidal passage, equality
analysis, and Euler--Lagrange regularity are derived here rather than attributed to the source.

## Bradshaw--Grujic, frequency-localized regularity criteria

- Primary source: <https://arxiv.org/abs/1501.01043>
- Downloaded from: <https://export.arxiv.org/e-print/1501.01043>
- Verified TeX SHA-256: `23643190036d0f98f8c0f9da5f506b138cf2363278b2a352537ba8c2b10184de`
- Lines 111--151: the upper and lower essential frequency indices and the finite-time regularity
  criterion.
- Lines 208--223: the subcritical lifespan `T_*`, smoothing bounds, and second-half interval.
- Lines 258--284: suppression of frequencies outside the essential window.

The TeX was downloaded and checked locally but is not redistributed by this repository. The exact
parabolic scale cancellation between `J_high` and `T_*` is derived in this repository rather than
attributed to the source. The cited theorem is stated on `R^3`; this repository does not silently
treat it as a periodic theorem.

## Balakrishna--Biswas, current finite-observation reformulation

- Primary source: <https://arxiv.org/abs/2603.17322>
- Downloaded from: <https://arxiv.org/src/2603.17322>
- Verified source-archive SHA-256: `1170f25a5887c05a576004ec4bbb4c47587809a137a2538c9b2eb5390f869e2f`
- Verified main-TeX SHA-256: `a1bc852056a73e7a60aed852e75d5aeee22516b35d98c07735c08c7e4a507790`
- Lines 255--280: abstract, periodic cube, time-independent force, regularity definition, and
  finite-observation aim.
- Lines 282--301: `L2`/`H1` norm notation, zero-mean solenoidal spaces, Stokes eigenvalues, and
  the functional Navier--Stokes equation.
- Lines 337--343: modal interpolant `I_h=P_N` and `h` comparable to `lambda_N^(-1/2)`.
- Lines 421--427: the displayed modal `H1` observation and its Fourier form.
- Lines 453--464: the modal/nodal definition of `M_h,[t_0,T]` by an essential supremum.
- Lines 466--480: Section 5's two theorems, including Theorem 5.2's initial regular interval,
  fixed-`h` necessary-and-sufficient criterion, and its factor `4`.
- Lines 481--517: proof and interpretation of the criterion.

This March 2026 reformulation is the primary finite-observation comparison used by the amplitude
bridge. Its modal sum has one Stokes-eigenvalue weight, consistent with the squared `H1` norm, but
line 426 prints `||grad Iu||=|grad P_Nu|^2`, whose two sides have different homogeneity. Theorem
5.2 also prints `W_h` in its maximum and defines `W_tilde_h` immediately afterward. The bridge
records both defects and derives its unforced thresholds conditional on reading the latter symbols
as the intended same quantity. No author correction for that symbol mismatch is claimed.

The TeX was downloaded and checked locally but is not redistributed by this repository.

## Balakrishna--Biswas, historical 2022 finite-observation criterion

- Primary source: <https://arxiv.org/abs/2211.15048>
- Downloaded from: <https://arxiv.org/src/2211.15048>
- Verified TeX SHA-256: `b6d55165d1229f4bf7b4dd82015fc71e1817a4db76d2ca4506248a617d179c3c`
- Lines 271--294: the introductory `ess sup` definition of `M_h` and the stated criterion.
- Lines 300--320: the periodic cube, zero-mean boundary condition, spaces, and `H1` norm.
- Lines 322--357: type-I and type-II interpolants, including modal, volume, and nodal data.
- Lines 451--465: weak, Leray--Hopf, and regular solution classes on `[0,T]`.
- Lines 517--533: the formal `sup` definition of modal, volume, and nodal `M_h`.
- Lines 695--708: Theorem 4.1, its sufficient regularity condition, and the type-I remark.
- Lines 729--757: the converse claim and necessary-and-sufficient discussion.

This historical formulation is retained for provenance; its constants are not used for the B28
threshold. The source defines the `V` norm as the `H1` gradient norm and defines `lambda_k` as a Stokes
eigenvalue, but its displayed modal Fourier form uses `|lambda_k|^2`. The repository's amplitude
bridge therefore cites the invariant primary quantity `||P_Nu||_V` and records, rather than
silently resolves, the Fourier-form mismatch. The source also alternates between `ess sup` and
`sup`; this distinction is harmless for finite-dimensional modal coefficient representatives but
is not silently generalized to nodal observations of an arbitrary weak solution.

## Cheskidov--Dai--Kavlie, determining modes for 3D Navier--Stokes

- Primary source: <https://arxiv.org/abs/1507.05908v2>
- Downloaded from: <https://arxiv.org/src/1507.05908>
- Verified TeX SHA-256: `2f8c16ecd004fd4f97d912047dd8a9a2f03560795d4bf91c537c59d72a190789`
- Lines 277--288: the zero-mean forced Navier--Stokes equations on the torus.
- Lines 311--343: the solution-dependent determining wavenumber and its high- and low-mode
  Reynolds conditions.
- Lines 350--378: asymptotic determining-mode theorems and the enstrophy upper bound.
- Lines 432--452: the Leray--Hopf solution class and energy inequality.
- Lines 899--929: the pointwise determining-wavenumber estimate.
- Lines 1101--1116: the energy-equality variant of the determining theorem.

This source is used only to delimit a possible route. Its hypotheses require every velocity shell
above a dynamic cutoff and a low-velocity `Linf` bound, while its conclusion is asymptotic
synchronization rather than a finite-interval regularity criterion. The repository does not
attribute either missing velocity estimate to the B27 shape-covector history.
