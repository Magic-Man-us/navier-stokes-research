# B214 research record: a uniform supercubic modulus without a graph inverse

## Question

B213 proves a compensated diagonal estimate at

\[
v_0=(\cos z+\cos2z)e_1,
\qquad A=DN(v_0),
\]

and therefore the cubic stationary-root bound
`|beta|<=C*norm(v-v0)_X^3`.  B208 separately proves that the cubic Taylor
coefficient vanishes along every sufficiently smooth exact solution curve.
The B214 question is whether these two facts can be combined uniformly over
all nearby exact roots, including roots that do not lie on a preselected
smooth curve.

The answer is yes at the level of a qualitative little-`o` improvement, but
not at the level of a quartic power law.

## Design before implementation

The analytic proof is independent of the certificate code.  Its dependency
boundary is explicit:

```text
B208 exact kernel and cubic polarization
    + B211 double-root toroidal quasimode scaling
    + B213 diagonal compensated estimate
    -> B214 compactness modulus and direct polarized cancellation
```

The certificate models are immutable output records.  They use strict
Pydantic v2 validation, reject unknown fields, and recompute the exact
rational normalization data.  Validators perform no I/O.  The builder and
verifier alone own filesystem hashing.  The certificate intentionally does
not encode a numerical value or power rate for the compactness modulus,
because the proof supplies neither.

The implementation environment is Python 3.14.3 with Pydantic 2.12.5; the
project contract has a Python 3.12 syntax floor.  Before B214, the adjacent
B213 packet passed 26 tests.  The repository scanners reported 840 general
review sites and 198 Pydantic review sites, both with zero parse errors.
Those broad pre-existing findings are not altered or suppressed here.

## Behavior and evidence matrix

| Contract | Risk | Owning evidence |
|---|---:|---|
| exact coefficients and critical-root values do not drift | high | rational replay and certificate validators |
| B213 is used only diagonally | high | proof text, literal ledger, hostile mutation test |
| the cross term uses explicit `xi=0` extraction | high | proof text and cancellation ledger |
| compactness proves only `omega_s(t)->0` | high | compactness ledger and overclaim rejection |
| exact roots obey uniform supercubic little-`o` | high | theorem proof and exact-root ledger |
| quartic, isolation, trajectory, and Clay claims remain false | critical | `Literal[False]` truth boundary and mutation tests |
| artifacts rebuild byte for byte and cannot be jointly resigned | high | canonical CLI replay and independent hash anchors |

The suite is deterministic.  It uses exact arithmetic and temporary local
files only; there is no random seed, clock, network, or long numerical solve.

## Exact normalization

With normalized real `L2` pairing, put

\[
g_0=(L-5/2)v_0=\frac32(\cos2z-\cos z)e_1,
\qquad \|g_0\|_2^2=\frac94,
\]

and

\[
\ell(\psi)=\frac{(\Pi_h\psi,g_0)}{\|g_0\|_2^2}.
\]

For `Q_h=I-Pi_h` and `r in Q_h X`,

\[
\mathcal Q(r)=\ell(N(r))
=\frac49\langle g_0'r_3r_1\rangle,
\]

with polarization

\[
\mathcal Q_2(r,w)
=\frac29\langle g_0'(r_3w_1+w_3r_1)\rangle,
\qquad 2\mathcal Q_2(r,w)=\ell(B(r,w)).
\]

B213 is used only through

\[
|\mathcal Q(r)|\le C_s\|r\|_{L^2}\|Ar\|_{H^s},
\qquad s>3/2.
\]

Its smooth statement extends to `Q_h X` by solenoidal density, continuity of
`A:X->H^s`, and continuity of `mathcal Q` under `L2` convergence.  No bounded
linear graph factor and no polarization of such a factor are assumed.

## Kernel quotient and compactness modulus

For

\[
X=H^{s+2}_{\sigma,0},\qquad
Z=H^{s+1}_{\sigma,0},\qquad
Y=H^s_{\sigma,0},
\]

let `P_K` retain the `xi=0` first component.  B208 gives

\[
\ker(A|_{Q_hX})=\operatorname{Range}P_K
=\{H(y,z)e_1:\langle H\rangle_y=0\}.
\]

Define

\[
\omega_s(t)=\sup\{\|(I-P_K)q\|_Z:
\|q\|_X\le1,\ \|Aq\|_Y\le t,\ q\in Q_hX\}.
\]

Rellich compactness proves `omega_s(t)->0`: a violating unit-ball sequence
has a weak `X` and strong `Z` subsequential limit in the exact kernel, while
the bounded projection removes that limit.  This is a compactness argument,
not a quantitative inverse estimate; it supplies no power rate.

## Direct critical-root cancellation

Write the normalized nonhorizontal part as `rho=h+p`, where
`h=P_K rho` and `p=(I-P_K)rho`.  For a normalized horizontal shear
`alpha=(U,G,0)` and `tau>0`, set `mathfrak_y=Ap/tau`.

The `x` average in the explicit formula for `Q_2` first gives

\[
\mathcal Q_2(h,p)=\mathcal Q_2(h,P_xp),
\]

where `P_x` extracts the `xi=0` block.  On that block,

\[
(A(P_xp/\tau))_1=-f'(P_xp/\tau)_3,
\qquad B(\alpha,h)=-G\partial_yH\,e_1.
\]

If

\[
E(z)=\langle H(P_x\mathfrak y+B(\alpha,h))_1\rangle_y,
\]

periodicity gives

\[
E=-f'\langle H(P_xp/\tau)_3\rangle_y.
\]

Hence

\[
\frac2\tau\mathcal Q_2(h,p)
=-\frac49\left\langle\frac{g_0'}{f'}E\right\rangle_z.
\]

The ratio is smooth at `z=0,pi`, with values `9/10` and `5/2`, and has
simple poles only where `cos z=-1/4`.  The exact trace zero of `E` at every
zero of `f'`, followed by one-dimensional Hardy and `s>3/2` multiplication,
proves

\[
\left|\frac2\tau\mathcal Q_2(h,p)\right|
\le C_s\|h\|_Z
\|\mathfrak y+B(\alpha,h)\|_Y.
\]

This is a direct scalar calculation.  It does not split an unavailable graph
pairing.

## Uniform exact-root theorem

For an exact stationary root write

\[
v=v_0+a+r,\qquad
\delta=\|v-v_0\|_X,
\qquad a=\Pi_h(v-v_0),\quad r=Q_hv.
\]

The horizontal and nonhorizontal equations are

\[
\beta d(v)=\mathcal Q(r),
\]

\[
Ar=\beta(L-\lambda(v))r-B(a,r)-Q_hN(r),
\]

where `d(v)=ell((L-lambda(v))*v)` and `d(v0)=1`.  B213 first yields
`|beta|<=C_s*delta^3`.  Normalize

\[
\alpha=a/\delta,\qquad \rho=r/\delta,\qquad
h=P_K\rho,\qquad p=(I-P_K)\rho.
\]

Then

\[
\|p\|_Z\le\omega_s(C_s\delta),
\]

and, for `mathfrak_y=A rho/delta`,

\[
\|\mathfrak y+B(\alpha,h)\|_Y
\le C_s(\delta^2+\omega_s(C_s\delta)).
\]

The decisive identity contains only the explicit scalar polarization:

\[
\frac{\beta d(v)}{\delta^3}
=\frac{2\mathcal Q_2(h,p)}\delta
+\frac{\mathcal Q(p)}\delta.
\]

The cancellation lemma controls the first term.  B213 applies diagonally to
the second because `Ap=A rho=delta*mathfrak_y`.  Therefore every sufficiently
nearby exact root satisfies

\[
\boxed{
|\beta|\le C_s\delta^3
\left(\omega_s(C_s\delta)+\delta^2\right)=o(\delta^3).
}
\]

The little-`o` is uniform over all exact roots in a shrinking `X` ball.

## Why this is not a quartic theorem

The field-level formal corrector would require

\[
W=-\frac{G\partial_yH}{f'}.
\]

For `G=cos z` and `H=sin y`, the numerator does not vanish at
`cos z=-1/4`; no continuous corrector exists.  Even with the necessary trace
zero, division by a simple root loses one Sobolev derivative, and the
divergence correction loses a vertical derivative not recovered by
`partial_y^{-1}`.  Thus this formula is not a bounded bilinear map
`X times X -> X` on a full neighborhood.

There is also an exact no-go for a linear rate of the generic compactness
modulus.  The normalized B211 toroidal layer near the double root satisfies

\[
\|Aq_\varepsilon\|_Y\asymp\varepsilon^4,
\qquad \|q_\varepsilon\|_Z\asymp\varepsilon,
\]

so `omega_s(t)>=c*t^(1/4)` along a sequence.  These layers have
`N(q_epsilon)=Q(q_epsilon)=0`; they obstruct the generic inverse-modulus
proof, not a future stress-aware quartic argument.

## Next falsifiable gate

Either prove a stress-aware linear modulus after removing the exact kernel
and toroidal nonlinear-null sector, or construct a mixed poloidal/kernel
quasimode whose polarized stress decays sublinearly in its residual.  The
first result would support a quartic route; the second would obstruct it.

## Truth boundary

- The uniform supercubic stationary-root modulus is the only new theorem.
- The result is qualitative beyond cubic; no explicit exponent above three is proved.
- A quartic stationary-root bound is not proved.
- Smooth flat roots or branches are not excluded.
- No local isolation radius is proved.
- No Navier--Stokes trajectory is controlled.
- No all-data global regularity theorem or Clay solution is claimed.
- No literature-novelty claim is made.
