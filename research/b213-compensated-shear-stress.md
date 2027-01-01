# B213 research record: compensated shear stress at the two-frequency shear

## Question

B211 left a precise infinite-dimensional gate.  Near

\[
v_0=(\cos z+\cos2z)e_1,
\]

could the horizontally averaged Reynolds stress be controlled by the actual
linearized Euler residual without a uniform inverse for that linearization?
The inverse route cannot work because of weak transmission states and
double-root concentration.  B213 instead proves a quadratic compensated
estimate directly.

## Design before execution

The packet is standalone.  It does not import or trust B211 or the B212
numerical scout.  Its boundary is

```text
audited proof -> exact Fraction checks and strict Pydantic certificate
              -> canonical JSON certificate -> hash-closed summary
```

The Pydantic models are immutable certificate/output records.  They reject
unknown fields and coercion.  Validators recompute exact rational identities;
they perform no I/O.  Filesystem hashing belongs only to the builder and
verifier boundary.  The public schema is new and has no compatibility
consumer outside this packet.

The baseline B211+B212 gate passed 43 tests before implementation.  The
repository scanners reported only pre-existing review sites: the general
scanner found 840 findings, and the Pydantic scanner found 198.  Neither had
parse errors.  No baseline finding is changed or suppressed by B213.

## The theorem

Let \(\Pi_h\) denote full averaging in \((x,y)\), put

\[
g_0=(L-5/2)v_0=\frac32(\cos2z-\cos z)e_1,
\qquad A=DN(v_0),
\]

and let \(h\) be smooth, divergence free, mean zero, and satisfy
\(\Pi_hh=0\).  For every \(s>3/2\),

\[
\boxed{
|\langle\Pi_hN(h),g_0\rangle|
\le C_s\|h\|_{L^2}\|Ah\|_{H^s}.
}
\]

The constant is independent of horizontal frequency, vertical cutoff, and
the smoothing scale of a weak transmission profile.

## Exact multiplier mechanism

For a horizontal block \((\xi,\eta)\), \(\xi\ne0\), let
\(\kappa^2=\xi^2+\eta^2\), write its vertical coefficient as \(w\), and set

\[
R_\kappa w=f(w''-\kappa^2w)-f''w,
\qquad J=\operatorname{Im}(w'\overline w).
\]

The decisive coefficient is

\[
p(z)=\frac{g_0(z)-3}{f(z)}
=\frac32\frac{2\cos z-3}{2\cos z-1}.
\]

The factor \(\cos z+1\) cancels, so the double zero at \(z=\pi\) is harmless.
Only the two simple roots \(z=\pm\pi/3\) remain.  With
\(H=\operatorname{Im}(R_\kappa w\overline w)=fJ'\),

\[
\int g_0'J=-\int pH.
\]

At either pole, \(R_\kappa w=-(3/2)w\), hence \(H=0\).  If
\(1/2<\sigma<\min\{s-1,1\}\), the one-dimensional trace/Hölder estimate and
the product map \(H^\sigma\cdot H^1\to H^\sigma\) give

\[
\left|\int g_0'J\right|
\le C_s\kappa\|w\|_{E_\kappa}
\|R_\kappa w\|_{H^{s-1}},
\]

where

\[
\|w\|_{E_\kappa}^2
=\|w\|_2^2+\kappa^{-2}\|w'\|_2^2.
\]

The phase-current coefficient \(|\xi|/\kappa^2\), this factor \(\kappa\),
and the curl bound \(\|R_\kappa w\|\le(\kappa/|\xi|)\|Ah\|\) cancel exactly.
The transverse term is controlled directly from the pressure-free component
of \(Ah\).  The \(\xi=0\) blocks reduce to a one-dimensional Hardy estimate
for \(f'w\).

For real fields the sum uses the half-lattice

\[
\{(\xi,\eta):\xi>0\}\cup\{(0,\eta):\eta>0\},
\]

so each conjugate pair is counted exactly once.

## Stationary-root corollary

For an exact root

\[
N(v)=\beta(L-\lambda(v))v
\]

near \(v_0\), write \(S=\Pi_hv\), \(r=(I-\Pi_h)v\), and define
\(B(a,r)=DN(a)r\).  The nonzero-horizontal equation and the theorem give,
for \(X=H^{s+2}\),

\[
|\beta|
\le C_s\|r\|_X^2
\bigl(\|S-v_0\|_X+\|r\|_X\bigr)
\le C_s\|v-v_0\|_X^3.
\]

This is a local cubic tangency statement for exact stationary roots.

## Executable evidence

The certificate recomputes with `Fraction` arithmetic:

- the factorizations of \(f\) and \(g_0-3\);
- cancellation of the double root and \(p(\pi)=5/2\);
- \(f''(\pm\pi/3)=3/2\);
- the squared pole residues \(c_\pm^2=3\) and their opposite signs;
- the exact horizontal-frequency cancellation and transverse ratios on a
  deterministic block set;
- the half-lattice convention and every theorem/truth-boundary string.

These checks validate the algebraic skeleton.  The Sobolev pole lemma and
product estimate remain analytic proof steps, recorded in the proof and
strict theorem ledger rather than replaced by finite numerics.

## Failed route retained

A quotient inverse for \(R_\kappa\) is false below \(s=2\).  Truncated
double-root \(q^{-1}\) profiles have unit block energy while their
\(H^{s-1}\) residual tends to zero for \(3/2<s<2\).  The multiplier proof
avoids this false claim because \(p\) is bounded at the double root and
controls only the quadratic phase current.

## Truth boundary

- The compensated inequality and local cubic stationary-root bound are
  certified.
- Smooth flat roots or branches are not excluded.
- No uniform isolation radius is proved.
- No Navier--Stokes trajectory is controlled.
- No all-data regularity theorem or Clay claim is made.
- No literature-novelty claim is made.

