# Pressure--Riccati dangerous-region subquadratic storage no-go Python findings

Status: implemented, independently audited, and sealed for commit.

## Existing authority

Commit bd21566 seals the negative heat-layer kinetic-ball packet with
mathematical payload SHA-256
26c5d54a1fb25ceee461c2b8cf6ea85dd7090b9948fde1cb474875108879ad1a.
The authenticated positive Fourier witness has, per torus volume,

    K=12, E=18, P=60, R=4, Q_p=536/3, Q_nu=-16,
    r=2/9, H=268/27, G=-4/27.

No existing packet combines integer dilation, the positive dangerous region,
and an endpoint envelope subquadratic in the kinetic radius.

## New exact gate

Fix theta below 201, choose eta above 3/(201-theta), and put

    b_n=nu eta n,
    V_s=Delta V+eta N(V),  V(0)=v,
    u_n(t,x)=b_n V(nu n^2 t,nx).

For positive integer n, this is an exact same-torus Navier--Stokes solution.
While r(V) is positive,

    Qcal_nu(u_n)-theta r_+(u_n)^2
      =nu^2 n^4 {eta^2[H(V)-theta r(V)^2]+eta G(V)}.

At rescaled time zero, the brace equals

    (4 eta/81)[eta(201-theta)-3] > 0.

Ordinary continuity of this one fixed-eta local trajectory therefore preserves
positive r and a positive margin on some fixed rescaled interval. The physical
integral is order nu n^2; the kinetic radius is order nu eta n. Any storage
envelope M_Z(R)=o(R^2) has an endpoint difference o(n^2) and cannot close
either orientation.

## Exact ceiling

This scaling does not exclude arbitrary O(R^2) storage; that is the same
frequency order as the adverse integral. It says nothing for theta at least
201, the threshold equality, derivative-sensitive storage unbounded on L2
balls, history terms, fixed positive physical horizons, global regularity,
blowup, or a Clay case. Unlike the preceding negative theorem, this uses no
heat limit: eta is fixed and the local interval may depend on eta and theta.

## Red--green record

The first focused collection failed with exit code 2 because
`pressure_riccati_dangerous_subquadratic_storage_no_go` did not exist. After
implementation, the focused packet passed 22 tests. The final adjacent gate
passed 126 tests across the dangerous-subquadratic, kinetic-storage,
turnover-window, instantaneous pressure--Riccati, and quartic pressure
coercivity packets.

The canonical summary replayed from the repository root and from the clean-copy
fixture. Targeted Ruff, Ruff formatting, and strict mypy passed. The general
Python scanner parsed 459 files with no parse errors. Its eight target findings
are scanner false positives on fully annotated methods returning `Self`; manual
inspection and strict mypy confirm the annotations. The Pydantic scanner parsed
459 files with no parse errors and reported no target finding; its 374 findings
are pre-existing repository review items.

## Independent review record

The mathematical audit independently checked equations (17)--(27), the
normalization by torus volume, fixed-eta local continuity, endpoint estimate,
and quantifier order. The implementation audit checked strict inputs, exact
Fourier reconstruction, transitive source authentication, canonical artifact
ordering, and clean-copy replay. A final hostile review re-derived every
scaling power and recomputed an independent rational instance directly from
the Fourier engine. All three reviews returned no actionable finding.

The final mathematical payload SHA-256 is
`5997e9794f4f7f745db848afce2b0b8911c0e7fe546c71a7caed8ed91f41f077`.
The canonical certificate and evidence-summary file SHA-256 values are,
respectively,
`1aecaf04c14ca6dd7c0600c20d301d5a572a1d136a6055ec55a60a78b3f78e98`
and
`dad3810836978edc95f63493a9ab63f1601e7b189c6a3dbaba545d8e863dc6a7`.
