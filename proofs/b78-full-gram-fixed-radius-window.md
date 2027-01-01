# B78: an exact fixed-radius full-Gram window

## Claim and scope

For the one explicit genuinely three-dimensional periodic datum fixed in the preceding
certificates, the B77 diagnostic window extends from

\[
s_0=12{,}281{,}092{,}071{,}034{,}951/10^{21}
\]

through

\[
s_*=12{,}281{,}092{,}098{,}032{,}386/10^{21}.
\]

The extension uses one exact B75 256-row tube built at `s_*`; its terminal radius is then held
fixed on every diagnostic slab.  A deterministic geometric schedule followed by fail-closed
midpoint refinement produces fourteen accepted domains in seventeen exact evaluations.  The
accepted domains are gap-free, join B77 at `s_0`, and include `s_*`.

This is a fixed-datum local interval theorem.  It is not an arbitrary-data continuation theorem,
not a blowup-exclusion theorem, and not a solution of the general three-dimensional problem.

## Sealed predecessor

The executable locks and reconstructs the complete B77 certificate before constructing B78:

- B77 proof SHA-256:
  `bffcef57a970752ca6826aa45f32faf4e33d7822fb73decd1e7f736ae7f07b8c`
- B77 executable SHA-256:
  `0d4cf284e51aff26e3aca9b8680792d8ccceabe642f6c1975be650db94716065`

The ordinary B78 certificate transitively calls `b77._certificate_values()`.  The separate
`test_deferred_full_b77_transitive_source_certificate` also invokes B77's complete deferred B76
chain and all six independent cross-action replays.  That test is deliberately named deferred
because it is the expensive source-to-source replay, not because the mathematical dependency is
optional.

## One global full-Gram monotonicity certificate

Let the four B77 adapted Riesz representers be `u_0,u_1,u_2,u_3`, and put

\[
U(s)=u_0+s u_1+s^2u_2+s^3u_3,
\qquad q(s)=\lVert U(s)\rVert_2^2.
\]

B77 reconstructs the exact degree-six coefficients of `q`.  B78 differentiates this polynomial
exactly, converts the resulting quintic to Bernstein form on the single containing interval

`[1/500,000,000, 13/1,000,000]`,

and checks that every Bernstein coefficient is strictly negative.  The ordered coefficient
digest is

`9ed20507a56f1005825b84a0fd46ad828c3f9e8831ffffe4375f037211d1db59`.

Consequently `q` is strictly decreasing on the entire containing interval.  On any B78 domain
`[a,b]`, the exact upper bound is therefore `q(a)`, and the executable takes the least integer
`K(a)` satisfying

\[
(K(a)-1)^2<q(a)\le K(a)^2.
\]

This global Bernstein step is what licenses the parameterized per-domain Gram ceiling; no sampled
point-monotonicity assumption is used.

## One canonical target tube

The B75 recurrence is rebuilt canonically at `s_*`, with all 256 exact rational rows checked.  Its
terminal radius is

\[
R_*=
\frac{2719750994688587632043889877154947}
     {5000000000000000000000000000000000000000}.
\]

The same `R_*` is passed to every accepted proposal, every rejected parent enclosure, the two
terminal children, and the endpoint point box.  There is no per-slab tube substitution.

The frozen tube fingerprints are:

- terminal radius: `b5a92f42fbfc86b33811fa39ad7b65a939045db348ae6aae57215e2f680bf66a`
- interleaved rows: `7492c51b9345dd2332939c668cbfaa3220c9932be6d31205ea81163d07f7f1f3`
- root margins: `c04eaca033537d0a235239b5d394c13acc53b0dfc39cafd7f2ecef6d052bee48`
- slope margins: `544391d68131a4f2bfa22a31b82a1f20a7d99397cc016e7eb05271812d0de791`
- row parameters: `7c5db67b02b27815bdb71ec4b8de8efdbb797dcba972e1a075e57da824024048`
- branch sequence: `fcde657510dc3f0b7c7e38e664b3d6a05f0e58e33a7d633d7c36d6d4496f2336`
- minimum exact root margin:
  `042e0fa7de4d4a54efaa36adfc766361bfbccd3374f66e2a5c1b33feb42d980f`

## Deterministic schedule and refinement

Starting at the B77 endpoint, the initial recurrence is

\[
r_n=s_*-\ell_n,
\qquad
u_n=s_*-\lfloor r_n/5\rfloor,
\qquad
\ell_{n+1}=u_n,
\]

in integer `10^-21` grid units.  This generates eleven gap-free proposals.  Each proposal is
evaluated in queue order using both charts, all eight gates per chart, and all 32 B65 corners per
chart.  A passing proposal is accepted.  A failing proposal is replaced by its exact integer
midpoint children, left child first; a failing one-tick proposal would stop the certificate.

Exactly three parent enclosures require refinement: widths 56, 11, and 2.  Each is rejected at the
first fail-closed test because flattened gate index 2, the high-chart `T` lower enclosure, is
strictly negative.  The B65 vertex/`H_gamma` lemma is not invoked on these parents, and their
`H_gamma` values and corners are unassessed.  Only accepted domains carry the `H_gamma` and B65
corner positivity assertions below.  The procedure therefore performs seventeen exact evaluations
and returns these fourteen accepted domains, all denominated by `10^21`:

1. `[12281092071034951, 12281092092632899]`
2. `[12281092092632899, 12281092096952489]`
3. `[12281092096952489, 12281092097816407]`
4. `[12281092097816407, 12281092097989191]`
5. `[12281092097989191, 12281092098023747]`
6. `[12281092098023747, 12281092098030659]`
7. `[12281092098030659, 12281092098032041]`
8. `[12281092098032041, 12281092098032317]`
9. `[12281092098032317, 12281092098032345]`
10. `[12281092098032345, 12281092098032373]`
11. `[12281092098032373, 12281092098032378]`
12. `[12281092098032378, 12281092098032384]`
13. `[12281092098032384, 12281092098032385]`
14. `[12281092098032385, 12281092098032386]`

The executable checks adjacency of every consecutive pair rather than inferring it from this
printed list.  It evaluates 224 ordered gate margins, 896 B65 corner values, 140 transfer values,
and 70 B76-high values.  Every accepted margin and corner is strictly positive.

The aggregate fingerprints are:

- accepted domains: `8c18bcaf7694c3da5da4a27fb0c9761af724cd72f1d40929b603586b4961f432`
- gate margins: `5d5bc9c28f47c229612fbfb4b0dcff2d1cafdd0c7b77efbac74314effd96c4a1`
- B65 corners: `a491b4f7b875b4d2acbc8f3aec55c0324b4f7834ddce07b9c8d69acd1659ff8d`
- transfer values: `4af536bf00e4ceb4ddc7942604d73a85b674fdcca919e3985ef0175b08719273`
- B76-high values: `fe5e87846c28d0c7fcf9a845abb1b1137b9e61e6fded22f08e70cd69f30d7aa1`
- Gram ceilings: `0b0ac4d921227ab812f26f56ca9e96c40dd65fcd786c9ff0b202523c2a1a0163`
- minimum accepted margin or corner:
  `23f72a3887a6d984b5d020636bcc4f8e8bf8191a79c48d7f8186741a326c9df1`

The ordered Gram ceilings are `7,096,044,103,136`, `7,096,044,103,130`, followed by twelve
copies of `7,096,044,103,128`.

## What changed in the estimate

For each chart and each domain, the executable first reconstructs the B75 transfer quintet.  It
then replaces only the full linear stretching bracket

\[
K_{01}+s^2K_2+s^3K_3
\]

by the B77 full-Gram ceiling `K(a)`.  It checks exactly that the first three transfer components
and the flux component are byte-for-byte equal to their B75 values, while the stretching component
is reduced by

\[
L^3R_*\left(K_{01}+b^2K_2+b^3K_3-K(a)\right)>0.
\]

Thus the `Q>3`, two-tail, three-tail, generic, flux, B76-high, and tube terms are unchanged.

## Terminal enclosure semantics

The point box `[s_*,s_*]` passes.  Its margin, corner, and minimum fingerprints are respectively

- `fe2a8e50af267fcdc9de1c98dd6c6feede702d4feb7e260bc41918cf45156f36`
- `08b915c019a1317ada924a49b28456d14fa884a35ad1bc81d06f4669c8dc7f99`
- `23cf5bbb6fbe19d888e4768628849cb2cea99c6ec04d0afc8f2161d30ce1b7c3`.

The two-tick parent `[s_*-2/10^21,s_*]` has a negative high-chart `T` lower enclosure, with exact
`T`-value digest `006dfe07e08260c8446746441fd10cead75367bd382876f33f41ba24cce9265b`.
The B65 vertex/`H_gamma` step and corner positivity are unassessed on this rejected parent.  Its
two passing one-tick children have minimum digests
`c9259a3cc4cd91cba76a31719761b5d0002309f349b237810a3437cb10b4baaf` and
`23f72a3887a6d984b5d020636bcc4f8e8bf8191a79c48d7f8186741a326c9df1`.

This is a failed interval enclosure, not evidence that any point in the parent fails.  Interval
dependency can make a wider box fail while a partition of that same box passes.  The two children
are the proof-bearing objects.  The parent failure is recorded so the refinement semantics cannot
later be rewritten as a physical sign change.

For a narrow external diagnostic only, the executable independently rebuilds the canonical B75
tube at the adjacent grid point `(s_*+10^-21)`.  Its tube fingerprints are:

- radius: `969c689d5578ec50e9fe39182961b479919abb5489389770163fa44a340feb1e`
- rows: `ccd4cf412514a0020504cd73609a3bb8b4f840d45a18804bc6605c06b75a1441`
- root margins: `4b6de66ccbe233a46ef6c2f289f0b1ffcc720cae8cd49d97c9656ed6bba9106b`
- slopes: `1c5249e4fc32cef626f2b50e1c8e8a555f92cb23cc78aea8d4b284fda816fc33`
- parameters: `ef44a49c7568e21df543b809469f3d60767a6952670e140a145e3dedacb2063c`
- branches: `fcde657510dc3f0b7c7e38e664b3d6a05f0e58e33a7d633d7c36d6d4496f2336`
- minimum tube-row margin:
  `9f640eb0701f6d379b45ee548dece0afae4fcaf3510289bc267c2aa2415a63d7`.

Only the two chart `T` lower enclosures are assessed there.  They are exactly equal and negative;
their pair digest is `7ca6b7f535a72711c76cceec2c4ddf586314b8fc2279bb62417d63dd02da7891`
and the single-value digest is
`0b8118dc56e06da58d9233a7a659612b00209353838aa6c6cdf4c1c189a5ef1a`.
All other adjacent gates, `H_gamma`, and B65 corners are explicitly unassessed.  This adjacent
T-only fact is not used to certify the accepted window.

Accordingly, B78 is not an endpoint-maximality theorem, proves no continuum-optimal endpoint, is
no global point-monotonicity theorem, and does not exclude later reentry of any point predicate.

## Reproduction

From the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q \
  tests/test_b78_full_gram_fixed_radius_window.py -k 'not deferred'
```

The complete transitive source replay, including the expensive B77 deferred chain, is:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q \
  tests/test_b78_full_gram_fixed_radius_window.py
```

The executable uses exact `Fraction` arithmetic for every theorem-bearing comparison.  Decimal
values are not acceptance criteria.

## Explicit nonclaims

- The certificate proves only this fixed-datum, fixed-radius local extension.
- A failed parent enclosure is not a pointwise failure.
- Rejected parents assess high-chart `T` only; they make no `H_gamma` or corner claim.
- The adjacent point assesses only the two chart `T` lower enclosures.
- There is no endpoint-maximality, continuum-optimality, or later-reentry theorem.
- There is no crossing, recurrence, open-ball, or `P1` conclusion.
- There is no arbitrary-data continuation theorem or blowup exclusion.
- There is no global regularity theorem.
- There is no Clay Millennium problem solution.
