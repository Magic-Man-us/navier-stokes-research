# B255 centered-source and full-field residual audit plan

## Purpose

B254 certifies an `L2 -> H2` inverse bound for the frozen forward streamwise
operator

\[
P_\beta=A_q+\beta D,
\qquad
D=-\Delta-\frac52.
\]

The next planned step was a costly directed enclosure of the B233 response to
`-f'Q`. Before spending that effort, B255 changes coordinates and audits what
that response would mean in the complete streamwise equation.

This packet has two goals:

1. replace the analytic source `-f'Q` by an exactly finite four-mode source;
2. distinguish the B233 correction residual from the residual obtained when
   the recentered coefficient is treated as the total streamwise field.

## Exact recentering

Use the centered vertical coordinate and base shear

\[
f=-\cos z+\cos 2z,
\qquad
f'=\sin z-2\sin 2z.
\]

B233's correction equation is

\[
P_\beta H=-f'Q.
\]

Since `f` is independent of `y`, `A_qf=Qf'`. Set

\[
G=f+H.
\]

Then

\[
P_\beta G=\beta Df,
\qquad
Df=\frac32(\cos z+\cos2z).
\]

The new source has exactly four Fourier coefficients,

\[
(\beta Df)_{0,\pm1}=(\beta Df)_{0,\pm2}=\frac{3\beta}{4},
\]

and, at `beta=10^-8`,

\[
\|\beta Df\|_2=\frac{3\beta}{2}=1.5\,10^{-8}.
\]

## Two residual ledgers that must not be confused

The B233 correction ledger diffuses `H=G-f`:

\[
N_{\rm str}-\beta DH
=-A_qG-\beta D(G-f)
=\beta Df-P_\beta G.
\]

It vanishes when the centered equation is solved.

The full-field ledger diffuses the total streamwise coefficient `G`:

\[
N_{\rm str}-\beta DG=-P_\beta G.
\]

Consequently every exact solution of the recentered B233 equation has the
explicit full-field residual

\[
-\beta Df,
\qquad
\|-\beta Df\|_2=1.5\,10^{-8}.
\]

Fix the complete B234 planar profile `q`, `beta=10^-8`, and `lambda=5/2`.
For an arbitrary mean-zero `G in H2(T2)`, the field `v=G e1+q` is an
`x`-independent 2D3C state and exact streamwise stationarity requires
`P_beta G=0`. B252 invertibility then forces `G=0`. Thus no nonzero total
streamwise field in this complete fixed-profile class satisfies its
streamwise stationary equation.

Adding more `x`-independent streamwise Fourier modes does not escape this
conclusion: all of them are already included in arbitrary `G`. An escape must
instead change the planar profile/operator, use the state-dependent spectral
value, or add `x`-dependent fields whose quadratic interactions force the
zero-`x` streamwise projection.

The original B214 equation uses the state-dependent spectral value

\[
\lambda(v)=\frac{(v,Lv)}{(v,v)}.
\]

Relative to the frozen `lambda=5/2` ledger, the complete full-vector residual
must also include

\[
\beta(\lambda(v)-5/2)v.
\]

Its streamwise component is

\[
\beta(\lambda(v)-5/2)G\,e_1.
\]

B255 does not bound or cancel this term.

## Frozen acceptance gates

- base coefficients are exactly `-1/2` at `(0,+-1)` and `+1/2` at
  `(0,+-2)`;
- all four `Df` coefficients are exactly `+3/4`;
- all four centered-source coefficients are exactly `3/400000000`;
- the source support is exactly `(0,+-1)` and `(0,+-2)` with both signs;
- `||f||_2^2=1`, `||Df||_2^2=9/4`, and
  `||beta Df||_2^2=9/(4*10^16)`;
- the B233 low and high source parts each have squared norm
  `9/(8*10^16)`;
- the correction residual and full-field residual identities are both
  recorded, with different diffusion targets;
- every root, trajectory, regularity, Clay, and novelty field remains false.

## Nondirected response reconnaissance

The finite B245 block solver was used only to decide whether recentering
removed the observed cutoff stiffness. It did not. All entries below are
binary64 discovery values, not proof premises.

| source | `Ny` | `Nz` | source `L2` | response `L2` | response `H2` | residual `L2` | peak RSS |
|---|---:|---:|---:|---:|---:|---:|---:|
| `-f'Q` | 17 | 224 | `2.2360677e-4` | `1.00993` | `29.159` | `2.62e-14` | `2.01 GB` |
| `-f'Q` | 33 | 224 | `2.2360677e-4` | not retained | `30.294` | `9.2e-16` | `3.82 GB` |
| `-f'Q` | 65 | 224 | `2.2360677e-4` | not retained | `30.383` | `4.79e-16` | `7.44 GB` |
| `-f'Q` | 17 | 512 | `2.2360677e-4` | not retained | `59.447` | not retained | `10.09 GB` |
| `-f'Q` | 17 | 1024 | `2.2360677e-4` | `1.01609` | `96.307` | `1.39e-14` | `40.0 GB` |
| `beta Df` | 17 | 224 | `1.5e-8` | `0.0345645` | `28.9156` | `6.24e-16` | `2.01 GB` |
| `beta Df` | 33 | 224 | `1.5e-8` | `0.0364397` | `30.0598` | `4.41e-17` | `3.80 GB` |
| `beta Df` | 65 | 224 | `1.5e-8` | `0.0365492` | `30.1502` | `2.56e-17` | `7.42 GB` |
| `beta Df` | 17 | 512 | `1.5e-8` | `0.0341183` | `59.3265` | `1.29e-15` | `10.07 GB` |

Recentring reduces the source norm by about `1.49e4` and the response `L2`
norm by about thirty at the smallest common cutoff. It does not remove the
vertical `H2` cutoff growth. The displayed binary64 solves do not satisfy the
B254 useful-radius threshold `r_+<1.0544220354e-25`.

## Decision after B255

Do not yet build the expensive source-specific directed response. First write
one complete stationary residual ledger containing:

1. the total streamwise field rather than a correction-only field;
2. every `x`-dependent or changed-profile nonlinear channel intended to
   cancel `beta Df` in the zero-`x` streamwise projection;
3. the state-dependent `lambda(v)-5/2` contribution;
4. the planar equations and every generated shell.

If no additional term can cancel the four-mode residual, the current route is
closed exactly. If a term can cancel it, that complete source—not the isolated
B233 source—is the correct target for the next directed inverse enclosure.
