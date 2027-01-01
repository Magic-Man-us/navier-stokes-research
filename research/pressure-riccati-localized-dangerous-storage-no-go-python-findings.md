# Pressure--Riccati localized dangerous-storage no-go Python findings

Status: implemented, independently audited, and sealed for commit.

## Existing authority

Commit `cb5c934` seals the positive dangerous-region joint-scaling theorem
with mathematical payload SHA-256
`5997e9794f4f7f745db848afce2b0b8911c0e7fe546c71a7caed8ed91f41f077`.
It proves an adverse integral of order `n^2` but uses a global integer cover,
so its kinetic radius is order `n` and its endpoint conclusion stops at
`o(R^2)` storage.

The repository already contains two ingredients needed outside that global
cover: uniform Sobolev, multiplier, and local-time estimates on expanding
tori, and Fourier-multiplier localization arguments for periodic fields.
Neither existing packet applies those ingredients to the nonlocal
pressure-Hessian term in the pressure--Riccati observable.

## New exact gate

Fix `theta<201` and `eta>3/(201-theta)`. First localize the authenticated
periodic witness at an independent large scale `L`:

    W_L=curl(chi_L A_per),

where `curl A_per=v` and `chi_L` is one on an integer-period cube with a
boundary layer of volume `o(L^3)`. Local polynomial observables converge per
unit volume to their periodic values. The load-bearing nonlocal lemma is the
same convergence for the pressure-Hessian contribution. It uses the zero cell
mean of the pressure-Poisson source and normalized Fourier concentration of a
Følner cutoff at every nonzero periodic mode. After the strict signs survive,
freeze one compactly supported divergence-free witness `W`.

For large positive integers `n`, periodize that one fixed `W` on the expanding
torus of side `2*pi*n`, solve

    (V_n)_s=Delta V_n+eta N(V_n),  V_n(0)=W,

and pull the solution back to the fixed torus by

    b_n=nu eta n,
    u_n(t,x)=b_n V_n(nu n^2 t,n(x-x_0)).

This map is an exact diffeomorphism between differently sized tori, not the
many-to-one fixed-torus cover used by the preceding theorem. Its Jacobian is
`n^-3`. Consequently

    K(u_n)=b_n^2 n^-3 K(V_n)=nu^2 eta^2 K(V_n)/n,

while the pressure--Riccati margin still scales as `b_n^2 n^2` and its
physical-time integral as `nu eta^2 n^2`. Uniform expanding-torus local theory
must preserve positive `r` and positive margin for one common rescaled time.
Energy then confines both endpoints to an `L2` ball whose squared radius is
`nu^2 eta^2 ||W||_2^2/n` and whose radius tends to zero. Entry into a ball of
radius `R_*` requires this expression to be at most `R_*^2`. Any one endpoint
functional uniformly bounded on some whole `L2` neighborhood of zero
contributes `O(1)` and cannot repair either orientation.

## Exact ceiling

The localization scale is selected and frozen before `n`; setting `L=n`
would make the compact witness energy grow like `n^3`, destroy the shrinking
kinetic radius, and lose the uniform local interval. Pointwise finiteness of
storage is insufficient: uniform boundedness on one whole `L2` neighborhood
is required. Derivative-sensitive or frequency-sensitive storage unbounded on
every such ball, history terms, a fixed positive physical horizon, a
continuation norm, global regularity, blowup, and the Clay conclusion all
remain outside the theorem.

The finite certificate can authenticate the exact periodic witness and every
scaling/Jacobian identity. It records the localization lemmas only as analytic
proof claims. The existence of a sufficiently large compact witness and the
common local interval are analytic, existential inputs and must not be
represented as numerically enclosed.

## Red--green record

The first focused collection failed with exit code 2 because
`pressure_riccati_localized_dangerous_storage_no_go` did not exist. After
implementation and review repairs, the focused packet passed 19 tests. The
final adjacent gate passed 145 tests across the localized-dangerous,
dangerous-subquadratic, kinetic-storage, turnover-window, instantaneous
pressure--Riccati, and quartic pressure-coercivity packets.

The canonical summary replayed from the repository root and from the
clean-copy fixture. Targeted Ruff, Ruff formatting, and strict mypy passed.
The general Python scanner parsed 461 files with no parse errors. Its seven
target findings are scanner false positives on fully annotated methods
returning `Self`; manual inspection and strict mypy confirm the annotations.
The Pydantic scanner parsed 461 files with no parse errors and reported no
target finding; its 374 findings are pre-existing repository review items.

## Independent review record

The mathematical audit independently checked the Følner cutoff, pressure
multiplier limit, fixed compact-witness quantifier order, expanding-torus
pressure convergence, uniform local interval, and endpoint contradiction. The
implementation audit checked the nonzero-`theta` subtraction, the exact
radius-squared floor boundary, strict inputs, transitive source
authentication, canonical artifact ordering, and clean-copy replay. The final
hostile review re-derived every scaling power and found no actionable
mathematical, certificate, scope, or test defect.

The final mathematical payload SHA-256 is
`76204b35f812762f9c566af28ace851de9115ce014e7ce75982346d626191a68`.
The canonical certificate and evidence-summary file SHA-256 values are,
respectively,
`6ffa234e93aedc07e4208475e962d5ae3c1ad28a5ff68545701a6e25b3be51bf`
and
`8505f08763ce628f7a58486739c51103a960946f098cf9db0a5fb9390a29fd97`.
