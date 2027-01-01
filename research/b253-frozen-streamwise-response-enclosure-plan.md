# B253 frozen streamwise response enclosure plan

## Starting theorem

B252 proves that the current-profile adjoint

\[
L_\beta=-A_q+\beta D:\mathcal D\to\mathscr H,
\qquad
\mathcal D=H^2(\mathbb T^2)\cap L^2_0,
\qquad
\mathscr H=L^2_0(\mathbb T^2),
\]

is invertible. B233 proves that the frozen forward streamwise operator is
`P_beta=L_beta*`. Closed-operator adjoint duality therefore makes
`P_beta:mathcal D->mathscr H` invertible as well. Every mean-zero `L2` source
is compatible and has a unique `H2` response.

This is an existence theorem for one frozen linear streamwise equation. It
does not construct its response or solve the other stationary equations.

## Objective

Build an exact/directed certificate for a selected source `s` and finite center
`h_N` with

\[
\|P_\beta^{-1}s-h_N\|_2\le C_0 r_+,
\qquad
\|P_\beta^{-1}s-h_N\|_{H^2}\le C_2 r_+,
\]

where `r_+` rigorously bounds `||s-P_beta h_N||_2`. The response may be used
in a later stationary residual, but B253 must not promote a stationary-root
claim.

## Exact low-to-high coupling certificate

Let `P` project onto the eight B233 modes and `Q=I-P`. For
`K=Q A_q P`, the current-profile entry from low mode `(n,m)` to
`(n+p,m+j)` is

\[
(Ke_{n,m})_{n+p,m+j}
=i\left(m-\frac{nj}{p}\right)q_{|p|,j},
\qquad p\in\{-3,-2,-1,1,2,3\},
\]

followed by removal of the eight low output modes. Multiplication by six
clears every planar denominator.

Define the retained binary operator on output `s in [-4096,4095]` using

\[
j=\operatorname{wrap}_{8192}(s-m)\in[-4096,4095].
\]

Thus a coefficient that crosses the positive Nyquist endpoint re-enters at
`-4096`; it must not be discarded or evaluated at the unwrapped shift.
Interpret every sealed B234 binary64 coefficient as an exact Gaussian dyadic,
remove the mean and eight low output rows, bucket collisions at the retained
row `(n+p,s)`, and accumulate with Python integers

\[
G_{\rm bin}=K_{\rm bin}^*K_{\rm bin},
\qquad
G_D=K_{\rm bin}^*D_Q^{-1}K_{\rm bin}.
\]

For a Hermitian Gaussian-rational matrix `G`, use the rational Gershgorin
majorant

\[
g(G)=\max_\alpha\left[G_{\alpha\alpha}
+\sum_{\delta\ne\alpha}
\left(|\Re G_{\alpha\delta}|+|\Im G_{\alpha\delta}|\right)\right].
\]

Choose dyadic rationals `u_bin` and `u_D` by integer square-root bracketing so
that

\[
u_{\rm bin}^2\ge g(G_{\rm bin}),
\qquad
u_D^2\ge g(G_D).
\]

B242's persisted exact retained-operator bridge applies to the eight-mode low
space and gives

\[
\varepsilon_{242}
=4.2975972335394926\ldots\,10^{-12}.
\]

B239 gives the exterior vertical action bound

\[
\varepsilon_{239}<5773\,10^{-156}.
\]

Projection by `Q` cannot increase these errors. Therefore certify

\[
k=\|K\|\le
k_+:=u_{\rm bin}+\varepsilon_{242}+\varepsilon_{239},
\]

and, using `D_Q>=3/2`,

\[
c=\|D_Q^{-1/2}K\|\le
c_+:=u_D+\sqrt{2/3}(\varepsilon_{242}+\varepsilon_{239}).
\]

The square root in the last expression must be replaced by a rational upper
bracket. Reconnaissance only, not certified values:

```text
||K_bin||_2                         0.0031861277940099944
sqrt(g(G_bin))                     0.003453862079463207
k_+                                approximately 3.454e-3
||D_Q^-1/2 K_bin||_2               1.4834401188670157e-4
c_+                                approximately 1.5430355511051756e-4
```

## L2 inverse bound

B252 supplies

\[
\mu=
\frac{6045645202385743765684691537659297013}
{45671926435285412840817505683057934174670290944},
\qquad
a=\mu^{-1}.
\]

B233 supplies

\[
b=\|B^{-1}\|\le\frac{2}{3\beta}=\frac{200000000}{3}.
\]

The exact block inverse is bounded componentwise by

\[
R=
\begin{pmatrix}
a&abk_+\\
abk_+&b+ab^2k_+^2
\end{pmatrix}.
\]

Use the exact rational row-sum bound

\[
C_0=
\max\{a+abk_+,\;abk_++b+ab^2k_+^2\}.
\]

Reconnaissance gives `C_0` near `4.00531e20`.

## H2 inverse bound

The same exact coefficient arrays and B239/B242 bridges must also certify a
rational Fourier-l1 upper bound `q_+>=||q||_infinity`. Reconnaissance gives
`q_+` near `0.02993719204`.

Put

\[
\rho=\sqrt{2/3},\qquad
\sigma=\sqrt{8/3},\qquad
d_+=\rho c_+/\beta,
\]

using rational upper brackets for both square roots, and define

\[
C_Q=\beta^{-1}+\frac43q_+\beta^{-2}+\frac72b,
\]

\[
C_K=\beta^{-1}k_+
+\sigma q_+c_+\beta^{-2}
+\frac72\rho c_+\beta^{-1}.
\]

Then use

\[
A_P=(3+C_K)a,
\qquad
A_Q=C_Q+(3+C_K)ad_+,
\]

and the rational majorant

\[
C_2=A_P+A_Q.
\]

Reconnaissance places the sharper Euclidean combination near `7.18e24`; the
certified rational row-sum value will be somewhat larger.

## Source freeze

No unique response artifact exists until one source is selected. The report
must freeze exactly one of:

1. `H_seed=0` and `s=-f'Q`; or
2. a canonical exact `H_seed` and
   `s=-f'Q-P_beta H_seed`.

The source choice, coefficient encoding, mean-zero proof, and source hash are
part of the certificate. Source compatibility is already proved by B252; the
new gate concerns explicit construction and radius.

## Finite response and fail-closed gate

Compute a numerical primal center using the primal `B*` and `F*` blocks, then
quantize it to exact Gaussian dyadics. Numerical convergence is not evidence.
Recompute the complete residual with directed convolution and B239 exterior
tails:

\[
r=s-P_\beta h_N,
\qquad
\|r\|_2\le r_+.
\]

The report must declare a rational `H2` response-width target `eta_H2` before
the production run and accept only if

\[
C_2r_+<\eta_{H^2}
\]

by integer cross-multiplication. It must also report the `L2` radius `C_0r_+`,
the exact finite-center `H2` norm enclosure, and all tail components.

## Truth boundary

The final report must distinguish:

- frozen streamwise `P_beta` is an isomorphism: already true;
- selected source is frozen and mean-zero: true after source freeze;
- unique selected-source response explicitly enclosed: true only after the
  radius gate passes;
- other stationary equations solved: false;
- nonlinear stationary root constructed: false;
- trajectory controlled: false;
- Navier--Stokes regularity proved: false;
- Clay problem solved: false;
- literature novelty claimed: false.

## Implementation packets

Packet A seals `G_bin`, `k_+`, and `C_0`. It may use the conservative spectral
gap estimate `c_+<=sqrt(2/3) k_+`; this already gives an exact `L2` inverse
certificate and is independent of the source choice.

Packet A accepts only if the B242+B239 bridge is below `5e-12`, `k_+<1/200`,
and `C_0<1e21`, all by exact cross-multiplication. It asserts that every
retained high row has `2n^2+2s^2-5>=3` and includes a mutation sentinel for
the `+4096 -> -4096` wrap.

Packet B seals the sharper `G_D`, `c_+`, `q_+`, and `C_2`. Packet C freezes the
source and response center. Packet D evaluates the remaining stationary
residual. Each packet can fail without weakening the B252 theorem.
