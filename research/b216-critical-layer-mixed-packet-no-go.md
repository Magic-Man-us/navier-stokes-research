# B216 research record: mixed critical packets do not saturate quartic scaling

## Question

B214 left open a concrete counterexample route: combine a weak
streamwise-nonzero critical-layer packet with a component that carries
nonzero Reynolds stress, then use kernel or nonlinear terms to cancel the
small linear residual.  If the stress decayed more slowly than the square of
that residual, the family could obstruct a quartic stationary-root bound.

This record tests that route at both the simple and double zeros of

\[
f(z)=\cos z+\cos2z.
\]

## Result

The canonical mixed packet fails as a counterexample.  Let `epsilon` be its
critical width, `kappa` its horizontal frequency, and

\[
M=\max\{\kappa,\varepsilon^{-1}\}.
\]

After exact transverse cancellation and `X=H^(s+2)` normalization, the
weakest smoothed transmission branch has residual

\[
D_0\asymp\frac{\varepsilon}{\kappa M^3}.
\]

The unperturbed packet has zero stress because its toroidal and poloidal
components are in exact phase quadrature.  A phase defect is necessary to
create stress.  For a fixed root-chart shape with nonzero weighted moment,
if `D1` is the residual introduced by an off-null defect, its stress obeys

\[
S\lesssim M^{-2s-2}D_1.
\]

There is a second phase channel which must be retained.  Write the base as
`w0=i*W0` with `W0` real.  A real tangent perturbation `V`, together with the
unique toroidal correction which keeps `(Au)_perp=0`, still has zero
transverse stress, but it carries the Wronskian current

\[
J_{\rm cross}=W_0'V-V'W_0.
\]

For a fixed null-compatible bridge of amplitude `W1`, its Rayleigh residual
and stress have the scales

\[
D_T\gtrsim\kappa^{-1}M^{s-1}
\varepsilon^{m-3/2}W_1,
\qquad
S_T\lesssim\kappa^{-2}T W_1\varepsilon^m.
\]

Using `T=M^(-s-2)*epsilon^(-1/2)` gives

\[
\frac{S_T}{D_T}
\lesssim\frac{\varepsilon}{\kappa M^{2s+1}}
\le M^{-2s-2}.
\]

Thus the previously omitted tangent/Wronskian channel obeys the same or a
better quotient than the off-null channel.  The combined calculation uses a
pure toroidal off-null defect plus this tangent profile.  It does not claim a
simultaneous decomposition for arbitrary same-block poloidal defects without
separately checking their cross terms.

The base and tangent Rayleigh residuals lie in orthogonal complex phases, and
the off-null defect is detected by the independent transverse residual.
Optimizing the combined defect norm at size comparable to `D0` gives

\[
\frac{S}{D^2}\lesssim\varepsilon^{2s-3}\longrightarrow0,
\qquad s>\frac32.
\]

The exponent is positive at exactly the regularity threshold used in B213.

## Exact power ledger

At a simple zero, the weakest local pair has

\[
w\sim1+cq\log|q|,
\qquad t\sim q^{-1}.
\]

At the double zero `z=pi`, it has

\[
w\sim q^{-1},
\qquad t\sim q^{-2}.
\]

Despite the different singularities, normalization makes their inner
amplitudes and optimized powers identical:

| Regime | Linear residual `D0` | Largest stress at `D1~D0` | `S/D0^2` |
|---|---:|---:|---:|
| `kappa*epsilon <= 1` | `epsilon^4/kappa` | `epsilon^(2s+6)/kappa` | `kappa*epsilon^(2s-2)` |
| `kappa*epsilon >= 1` | `epsilon/kappa^4` | `epsilon*kappa^(-2s-6)` | `kappa^(2-2s)/epsilon` |

Both last-column expressions are bounded by `epsilon^(2s-3)`.

The calculation grants the weak branch the favorable possibility that its
outer continuation adds no larger residual.  A fixed outer cutoff only makes
the proposed counterexample worse.  What has not been proved is a universal
transmission lower bound for every possible smoothing with the same weak
trace.

## Kernel and root consequences

The exact `Q_h` kernel consists of fields `H(y,z)e1`.  Such fields have
streamwise frequency zero and no vertical component.  Their polarized
stress with a streamwise-nonzero critical packet vanishes exactly by
horizontal frequency selection.  Adding the exact kernel therefore cannot
improve this counterexample route.

For a normalized exact-root ansatz at state distance `tau`, B214's cubic
bound, obtained using B213's compensated-stress estimate, and the
nonhorizontal equation give

\[
\|A\rho\|_{H^s}\lesssim\tau,
\]

while the scalar equation gives

\[
\beta d(v)=\tau^2\mathcal Q(\rho).
\]

For direct sums, this implication is asserted only when the packets occupy
pairwise distinct horizontal conjugate pairs.  Horizontal frequency
selection then kills every cross stress polarization and Parseval makes the
linear residuals orthogonal.  More general same-block collections are not
covered without separately checking both orthogonalities.  Consequently the
packet estimate implies

\[
\frac{|\beta|}{\tau^4}
\lesssim\sup_j\varepsilon_j^{2s-3}\to0.
\]

This remains true even if the nonlinear terms are granted an exact
cancellation of the packet's remaining Rayleigh residual.  The packet is
superquartic rather than quartic-obstructing.

## Streamwise-zero check

There is a useful exact identity for a possible kernel/poloidal alternative.
Let

\[
S=f+\tau H,
\qquad
p=(0,p_2,p_3),
\qquad
\partial_yp_2+\partial_zp_3=0,
\]

and put `E=p2*S_y+p3*S_z`.  Periodic integration gives

\[
\boxed{
\tau\int g_0'Hp_3=-\int g_0E.
}
\]

Thus every exact moving-shear kernel `E=0` has zero compensated stress.
For one real `+-eta` pair, a range-compatible correction is in phase
quadrature and again has zero stress.  A phase-aligned stress component
leaves an uncancelled fundamental `e1` residual; its self-interaction creates
only the zero and `+-2eta` harmonics.  For a fixed rescaled smoothing shape,
a formal `1/f'` correction with nonzero numerator trace has normalized
`H^s` transmission residual of order `epsilon^(1/2-s)` instead of tending to
zero.  This last power is not claimed as a uniform lower bound over every
possible smoothing family.

## Remaining falsifiable gate

This packet does not establish a global square estimate.  The remaining
loophole is a genuinely multiblock `xi=0` Hamiltonian chain.  Several `y`
frequencies could, in principle, convolve back into the phase-aligned
fundamental block.  Any valid construction must close the fundamental
streamwise equation, all generated harmonics, the transverse vorticity
equation, and the scalar mean-stress equation simultaneously.

No such construction is produced here, and the present block argument does
not exclude one.

## Truth boundary

- This is a scoped ansatz no-go, not a global theorem.
- It does not prove a quartic stationary-root estimate.
- It does not construct or exclude every stationary root or flat branch.
- It has no trajectory, global-regularity, Clay, or novelty consequence.
