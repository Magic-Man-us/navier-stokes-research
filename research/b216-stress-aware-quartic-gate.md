# B216 research record: the stress-aware quartic gate remains open

## Question

B214 proves the uniform exact-root modulus

\[
|\beta|
\le C_s\delta^3
\left(\omega_s(C_s\delta)+\delta^2\right)
=o(\delta^3),
\qquad
\delta=\|v-v_0\|_{H^{s+2}}.
\]

The B216 question was whether the ordinary compactness modulus can be
replaced by a stress-aware estimate strong enough to obtain
\(O(\delta^4)\).

The scout found no counterexample, but it did not close the estimate. It
reduced the problem to one diagonal block estimate and one independent
root-compatible mixed estimate.

All torus integrals and averages below use normalized Haar measure.

## Proved scalar lemma

For every \(s>3/2\) and smooth periodic scalars \(u,v\),

\[
\left|\int g_0'uv\right|
\le C_s\|fu\|_{H^s}\|fv\|_{H^s}.
\]

The proof is local. At a simple zero of \(f\), both \(fu\) and \(fv\) remove
the \(q^{-2}\) coefficient. At the double zero,

\[
f\sim q^2,\qquad g_0'\sim q,
\]

so the coefficient is \(q^{-3}\). Both \(fu\) and \(fv\), together with
their first derivatives, vanish at the root. For
\(0<\alpha<s-3/2\), the embedding
\(H^s\hookrightarrow C^{1,\alpha}\) leaves the integrable power
\(q^{-1+2\alpha}\).

This is an exact explanation of the regularity threshold, but it does not
control \(fp_1\) and \(fp_3\) by \(Ap\).

## Exact diagonal reduction

On a block with \(\xi\ne0\), write

\[
p=\frac{iw'}\kappa e_\parallel+t e_\perp+w e_3
\]

and define

\[
\tau=(Ap)_\perp=-i\xi f t+\frac\eta\kappa f'w,
\]

\[
R_\kappa w=f(w''-\kappa^2w)-f''w.
\]

The transverse stress has the exact form

\[
Z=\operatorname{Re}(w\overline t)
=\frac1{\xi f}\operatorname{Im}(w\overline\tau).
\]

The component of \(t\) which cancels \(f'w\) contributes no stress. The
numerator vanishes at every pole of \(g_0'/f\): at simple roots it is a real
multiple of \(|w|^2\), and at the double root \(\tau=0\).

The phase current obeys

\[
\int g_0'J
=-\int\frac{g_0-3}{f}
\operatorname{Im}(R_\kappa w\,\overline w).
\]

Its two simple-pole traces vanish because
\(R_\kappa w=-(3/2)w\) there. The same cancellation survives symmetric
polarization.

With

\[
a_\kappa=\|\tau\|_{H^s_\kappa},
\qquad
b_\kappa=\frac{|\xi|}{\kappa}
\|R_\kappa w\|_{H^{s-1}_\kappa},
\]

both \(a_\kappa\) and \(b_\kappa\) are controlled by the block norm of
\(Ap\).

## Unproved diagonal estimate

The exact missing estimate is

\[
\frac{|\xi|}{\kappa^2}\left|\int g_0'J\right|
+
\frac{|\eta|}{\kappa|\xi|}
\left|\int\frac{g_0'}f
\operatorname{Im}(w\overline\tau)\right|
\le C_s(a_\kappa^2+b_\kappa^2).
\tag{D}
\]

Its constant must be independent of every horizontal block and vertical
cutoff.

On the streamwise-zero complement of the B214 kernel projection,
\(p_1=0\), so the scalar stress is exactly zero. Therefore (D) would imply

\[
|\mathcal Q(p)|\le C_s\|Ap\|_{H^s}^2
\]

after half-lattice summation. Since \(Ap=O(\delta)\) for normalized exact
roots, the diagonal part of the B214 normal form would then be \(O(\delta)\)
after division by \(\delta\).

The trace cancellations make (D) plausible but do not prove its
residual-only norm bound.

## Why component coercivity was rejected

The stronger shortcut

\[
\|fp_1\|_{H^s}+\|fp_3\|_{H^s}
\lesssim\|Ap\|_{H^s}
\]

would combine immediately with the scalar lemma. Finite-block generalized
quotients grow strongly with horizontal and vertical cutoffs. For
\(s=1.6\), \((\xi,\eta)=(1,16)\), and
\(M=8,16,32,64\), the squared quotients were

\[
18.76,\quad48.56,\quad106.96,\quad174.86.
\]

This is non-load-bearing numerical evidence, not an exact counterexample.
It shows that componentwise coercivity discards precisely the cancellation
which the stress quotient retains.

## Independent mixed gate

For B214's normalized decomposition

\[
\rho=h+p,\qquad h=H(y,z)e_1,
\]

put

\[
z=Ap+\delta B(\alpha,h).
\]

Define

\[
\mathfrak T_h(z)
=-\frac49\int\frac{g_0'}{f'}
\langle H(P_xz)_1\rangle_y.
\]

The exact block identity and periodic \(y\)-integration give

\[
\mathfrak T_h(z)=2\mathcal Q_2(h,p).
\]

For an exact root,

\[
z=\beta(L-\lambda(v))\rho
-\delta\left[
B(\alpha,p)+Q_hB(h,p)+Q_hN(p)
\right].
\]

The bracketed terms are not individually pole compatible. They must remain
combined with the beta term so that the exact trace cancellation is
preserved.

The second missing estimate is

\[
|\mathfrak T_h(z)|
\le C_s\|h\|_{H^{s+1}}
\left(|\beta|+\delta\|Ap\|_{H^s}\right).
\tag{M}
\]

If (M) held, \(|\beta|=O(\delta^3)\) and
\(\|Ap\|=O(\delta)\) would make the mixed B214 term \(O(\delta)\) after
division by \(\delta\).

Both (D) and (M) are needed. The diagonal estimate alone does not prove a
quartic root bound.

## Non-load-bearing block scout

For \((\xi,\eta)=(1,0)\), the finite generalized quotients

\[
\sup\frac{|\mathcal Q_{\xi,\eta}(p)|}{\|(Ap)_{\xi,\eta}\|_{H^s}^2}
\]

were:

| \(s\) | \(M=8\) | \(M=16\) | \(M=32\) | \(M=64\) |
|---:|---:|---:|---:|---:|
| 1.51 | 0.267 | 0.332 | 0.383 | 0.429 |
| 1.60 | 0.211 | 0.256 | 0.287 | 0.313 |
| 2.00 | 0.094 | 0.101 | 0.104 | 0.105 |
| 3.00 | 0.017 | 0.018 | 0.018 | 0.019 |

Larger tested \(\eta\) lowered the quotient. The known double-root toroidal
and truncated \(q^{-1}\) Rayleigh packets also have stress-to-residual-product
ratios tending to zero for \(s>3/2\).

These checks are corroboration only. They do not prove cutoff convergence or
a uniform infinite-dimensional estimate.

## Assessment

The B216 route remains viable but open.

1. The scalar double-root weight has exactly enough vanishing for
   \(s>3/2\).
2. Toroidal nonclosed-range packets are stress null and do not obstruct the
   proposed estimate.
3. The exact phase and transverse numerators have the required pole traces.
4. A residual-only polarized Hardy estimate, uniform in horizontal
   frequency, is still missing.
5. The mixed kernel/corrector response requires a separate
   root-compatible estimate which cannot split the nonlinearity before pole
   cancellation.

## Truth boundary

- The scalar weighted Hardy lemma is proved.
- The phase/transverse reductions and pole traces are exact.
- Estimates (D) and (M) are unproved.
- The numerical tables and scaling checks are non-load-bearing.
- No quartic stationary-root bound, isolation theorem, nonzero root, or
  branch is produced.
- No trajectory, global-regularity, Clay, or literature-novelty claim is
  made.
