# B211 research record: the horizontal gate is exact but not sufficient

## Question

B210 proves that a convergent sequence of finite-support nonzero-
\(\beta\) roots must escape to arbitrarily high frequency. The next question
was whether the first low-output compatibility equation itself forbids that
escape.

It does not. The horizontal projection can be solved exactly by two Hermitian
high pairs whose amplitudes vanish at a chosen algebraic rate. The same full
convolution calculation that proves the cancellation also finds a nonzero
nonhorizontal output. This is useful negative evidence: the low gate is not
the missing global obstruction, and the constructed family is not a root.

## Exact result retained

For (v=S+r), where (S=\Pi_hv), the full horizontal shear has zero Euler
nonlinearity and every shear/high cross term has nonzero horizontal
wavevector. Therefore

\[
\Pi_hN(v)=\Pi_hN(r).
\]

Pairing the horizontal root equation with

\[
g_0=(L-5/2)v_0=\tfrac32(\cos2z-\cos z)e_1
\]

gives the explicit local estimate

\[
|\beta|\le2\|Q(v-v_0)\|_2^2
\]

for every root satisfying the explicit weak threshold

\[
\ell((L-\lambda(v))v)\ge1/2,
\qquad
\ell(y)=\frac{(\Pi_hy,g_0)}{\|g_0\|_2^2}.
\]

The strict set where the left side is greater than (1/2) is an open
neighborhood of (v_0). The constant follows from
(\|g_0\|_2^2=9/4),
(\|g_0'\|_\infty\le9/2), and
(|r_1r_3|\le(r_1^2+r_3^2)/2).

## High-pair scout closed with exact arithmetic

The retained modes and polarizations are

\[
\begin{array}{ll}
p_1=(N,0,-N),&a_{p_1}=(1,0,1),\\
q_1=(-N,0,N+1),&a_{q_1}=(1,0,N/(N+1)),\\
p_2=(0,N,-N),&a_{p_2}=(0,1,1),\\
q_2=(0,-N,N+2),&a_{q_2}=e_1.
\end{array}
\]

Their coefficients are (A_1a_{p_1},-iA_1a_{q_1},A_2a_{p_2},
iA_2a_{q_2}), plus conjugates. Independent enumeration of all ordered
convolution pairs finds exactly four nonzero horizontal outputs:

\[
N(r)_{\pm e_3}=-\frac{2N+1}{N+1}A_1^2e_1,
\qquad
N(r)_{\pm2e_3}=2A_2^2e_1.
\]

The zero output vanishes. The enumeration also finds

\[
N(r)_{(N,N,-2N)}=\frac{4i}{3}NA_1A_2(1,1,1).
\]

This last coefficient survives after adding the horizontal shear.

The exact family chooses the target and first shear amplitude

\[
S_N=5/2,\qquad a_{1,N}=1+N^{-2d+2},
\]

then uses the horizontal shear

\[
\sigma_N=(a_{1,N}\cos z+\cos2z)e_1
\]

and the rational squared amplitudes defined in the proof. They give

\[
\lambda(\sigma_N+r_N)=S_N=5/2,
\qquad
\Pi_hF(\sigma_N+r_N,\beta_N)=0
\]

exactly, while the ((N,N,-2N)) residual is nonzero. The exact asymptotics are

\[
A_1^2,A_2^2\sim\frac3{56}N^{-2d},
\qquad
\beta_N\sim\frac17N^{-2d},
\qquad
\|r_N\|_{H^{s+2}}=\Theta(N^{s+2-d}).
\]

Thus the family can approach (v_0) in the B209/B210 topology while solving
the entire horizontal projection. It does not solve the other outputs.

## Stronger exact necessary condition for any root sequence

For exact nonzero-(\beta_j) roots tending to the base, set

\[
r_j=Q(v_j-v_0),\qquad \epsilon_j=\|r_j\|_X.
\]

The new conclusion is

\[
\frac{\beta_j}{\epsilon_j^2}\to0.
\]

After normalization (q_j=r_j/\epsilon_j), the (Q)-equation forces
(DN(v_0)q_j\to0). Rellich compactness and the sealed B208 kernel theorem
identify every strong (H^{s+1}) limit as (H(y,z)e_1) with zero (y)-mean.
Its nonlinearity is zero. Returning to the exact scalar horizontal equation
then improves the coarse (O(\epsilon_j^2)) estimate to (o(\epsilon_j^2)).

The argument also checks that (\epsilon_j\) cannot vanish eventually: a
nonzero-(\beta) horizontal root would have to occupy a single vertical
Stokes shell, but no vertical square lies near (5/2).

## Why a uniform inverse route fails

Toroidal packets localized at the double zero (z=\pi),

\[
h_\delta=(0,\phi((z-\pi)/\delta)\sin x,0),
\]

have (N(h_\delta)=0) and

\[
DN(v_0)h_\delta=(0,-f\phi_\delta\cos x,0).
\]

Because (f(\pi+x)=-(3/2)x^2+O(x^4)), their
(H^s/H^{s+2}) ratio is (\Theta(\delta^4)). This is proved by localized
Sobolev scaling, not by numerical sampling.

The compact-operator proof is even simpler: the linearization gains one
derivative relative to the selected (X\to Y) scale, hence factors through a
compact Sobolev embedding. B208 gives injectivity on streamwise-nonzero
blocks, but a compact injective operator on an infinite-dimensional space
cannot have closed range and a bounded inverse.

The exact Fourier sequence (h_N=\cos(Nx)e_2) independently gives a norm
ratio (\Theta(N^{-1})).

## Logical countermodel and tail information

The weighted-\(\ell^2) degree-two map

\[
G_0=\beta-\sum n^2x_n^2,
\qquad G_n=(1-n\beta)x_n
\]

has roots
((x^{(n)},\beta_n)=(n^{-3/2}e_n,1/n)\to(0,0)), while each fixed finite
coordinate set has a punctured neighborhood free of nonzero-
\(\beta) roots and every analytic branch through the base is trivial. This
separates the exact B209/B210 logic from the still-missing PDE obstruction.

For any genuine nonzero-
\(\beta) root with absolutely summable Fourier coefficients, the exact
envelope

\[
T_1(2R)\le\frac{4A_0}{|\beta|R}T_1(R)
\]

gives supergeometric dyadic decay after (R\gtrsim A_0/|\beta|). Its onset
degenerates at the precise scale that permits frequency escape, so it is not
a closure theorem.

## Failed route retained as heuristic only

A pure poloidal critical-layer scaling would require both
(\beta\sim\delta^4) and
(\beta\sim\epsilon^2\delta^{2s+5}), which are incompatible as
(\epsilon,\delta\to0). This does not exclude a mixed low-kernel/high
correction whose cross interactions change the stress scale. That loophole
is explicitly open.

## Truth boundary

- The horizontal projection is solved exactly; the nonhorizontal equations
  are not.
- The displayed family is not a root.
- No nonzero-\(\beta) root, branch, or continuation is constructed.
- Infinite-support roots and smooth flat branches are not excluded.
- No all-data regularity theorem or Clay claim is made.
- No literature-novelty claim is made.

The packet directly pins and re-verifies the sealed B208 and B210 artifacts,
binds the runtime source, and independently anchors the proof, this record,
and the evidence README.
