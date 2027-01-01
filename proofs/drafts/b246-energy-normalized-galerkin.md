# B246 draft: energy-normalized compact Galerkin theorem and ideal-sampling tail no-go

## Status

B246 proves an exact operator theorem for the B233 high block. After diffusion
normalization, transport is a compact skew-adjoint operator. Jointly exhausting
Fourier Galerkin responses therefore converge in the exact B244
primal-dual Schur norm, and one directed finite inequality is sufficient to
prove invertibility of the full B233 operator.

B246 also proves that values on one fixed vertical sampling grid cannot, by
themselves, bound the analytic profile tail over B233's abstract smooth
divergence-free coefficient class. This does not assert that the intended B234
analytic profile has a large tail. It proves that its formula and complete
Fourier tail must enter any rigorous certificate.

No current-profile gate is closed.

## 1. Energy normalization

Use B233's high space

\[
 H_Q=Q L^2_0(\mathbb T^2;\mathbb C)
\]

with inner product conjugate-linear in the first argument. Let

\[
 D_Q=Q\left(-\Delta-\frac52\right)Q\ge\frac32 I,
 \qquad
 A=QA_qQ,
\tag{1}
\]

where the profile is smooth, real, and divergence-free. Periodic integration
by parts gives `A*=-A`. B233's high block and its adjoint are

\[
 \mathcal B=\beta D_Q-A,
 \qquad
 \mathcal B^*=\beta D_Q+A.
\tag{2}
\]

Define the bounded operator

\[
 T=D_Q^{-1/2}AD_Q^{-1/2}:H_Q\to H_Q.
\tag{3}
\]

Indeed, `D_Q^(-1/2)` maps `L2` boundedly into `H1`, and the first-order
operator `A` maps `H1` boundedly into `L2`. The left factor
`D_Q^(-1/2):L2->L2` is compact: in the Fourier basis its diagonal entries tend
to zero. Therefore `T` is compact. Since `D_Q^(-1/2)` is self-adjoint,

\[
 T^*=-T.
\tag{4}
\]

In the form sense, and on the corresponding operator domains,

\[
 \boxed{
 \mathcal B=D_Q^{1/2}(\beta I-T)D_Q^{1/2},
 \qquad
 \mathcal B^*=D_Q^{1/2}(\beta I+T)D_Q^{1/2}.
 }
\tag{5}
\]

This places the unbounded elliptic operator into the bounded form
`beta I` plus or minus a compact skew-adjoint perturbation.

## 2. Exact normalized Galerkin equations

Let `Pi_N` be a finite Fourier projection in `H_Q` that commutes with `D_Q`,
and put `E_N=I-Pi_N`. Let B233's cross block be

\[
 K:P\mathscr H\to H_Q,
 \qquad
 f=D_Q^{-1/2}K.
\tag{6}
\]

Solve the exact finite primal and genuine adjoint equations

\[
 (\beta I-\Pi_NT\Pi_N)x_N=\Pi_Nf,
\tag{7}
\]

\[
 (\beta I+\Pi_NT\Pi_N)y_N=\Pi_Nf,
\tag{8}
\]

where `x_N,y_N` have range in `Pi_N H_Q`. Their unnormalized responses are

\[
 Y_N=D_Q^{-1/2}x_N,
 \qquad
 W_N=D_Q^{-1/2}y_N.
\tag{9}
\]

Equations (7)--(9) are exactly the finite Galerkin systems

\[
 \Pi_N\mathcal B\Pi_NY_N=\Pi_NK,
 \qquad
 \Pi_N\mathcal B^*\Pi_NW_N=\Pi_NK.
\]

Skew-adjointness gives

\[
 \operatorname{Re}\langle x,(\beta I\mp\Pi_NT\Pi_N)x\rangle
 =\beta\|x\|^2.
\tag{10}
\]

Thus both finite equations are invertible and, with

\[
 \kappa_N=\|\Pi_Nf\|,
\]

their operator responses obey

\[
 \boxed{
 \|x_N\|\le\frac{\kappa_N}{\beta},
 \qquad
 \|y_N\|\le\frac{\kappa_N}{\beta}.
 }
\tag{11}
\]

## 3. Full residual identities

Define the full high-space residuals, not only their retained parts,

\[
 R_N=K-\mathcal BY_N,
 \qquad
 R_N^\dagger=K-\mathcal B^*W_N.
\tag{12}
\]

Using (5), (7), and `x_N=Pi_N x_N`,

\[
\begin{aligned}
 D_Q^{-1/2}R_N
 &=f-(\beta I-T)x_N\\
 &=E_Nf+E_NT\Pi_Nx_N.
\end{aligned}
\tag{13}
\]

The adjoint sign in (8) gives the distinct identity

\[
 \boxed{
 D_Q^{-1/2}R_N^\dagger
 =E_Nf-E_NT\Pi_Ny_N.
 }
\tag{14}
\]

Put

\[
 \varepsilon_N=\|E_Nf\|,
 \qquad
 \eta_N=\|E_NT\Pi_N\|,
\]

Here `epsilon_N` and `kappa_N` are synthesis-operator norms from the
eight-dimensional low space. In contrast,

\[
 \eta_N=\|E_NT\Pi_N\|_{\Pi_NH_Q\to E_NH_Q}
\]

is the full high-to-high operator norm, not a norm tested only on the eight
response columns. Equations (11)--(14) imply

\[
 \boxed{
 \|D_Q^{-1/2}R_N\|,
 \|D_Q^{-1/2}R_N^\dagger\|
 \le
 \delta_N:=\varepsilon_N+\frac{\eta_N\kappa_N}{\beta}.
 }
\tag{15}
\]

Separate directed primal and dual estimates may replace the common right side
by `delta_N` and `delta_N^dagger`.

## 4. Norm convergence and the finite promotion gate

B244 defines

\[
 \widehat{\mathcal F}_{pd,N}
 =M+K^*Y_N+W_N^*R_N
\]

and proves exactly

\[
 \mathcal F-\widehat{\mathcal F}_{pd,N}
 =(R_N^\dagger)^*\mathcal B^{-1}R_N.
\tag{16}
\]

Its diffusion-weighted energy estimate and (15) give

\[
 \boxed{
 \|\mathcal F-\widehat{\mathcal F}_{pd,N}\|
 \le\frac{\delta_N^\dagger\delta_N}{\beta}.
 }
\tag{17}
\]

Now take a sequence of jointly exhausting Fourier rectangles. Then `Pi_N->I`
strongly. Because `f` has finite-dimensional domain,

\[
 \|E_Nf\|\to0.
\]

Because `T` is compact, strong convergence of `E_N` implies

\[
 \|E_NT\|\to0,
 \qquad
 \eta_N\le\|E_NT\|\to0.
\]

Also `kappa_N<=||f||`. Hence `delta_N->0` and (17) proves

\[
 \boxed{
 \widehat{\mathcal F}_{pd,N}\longrightarrow\mathcal F
 \quad\hbox{in operator norm}.
 }
\tag{18}
\]

This is qualitative convergence, not a computable rate. It nevertheless
isolates one exact finite certification gate. If directed arithmetic proves

\[
 \sigma_{\min}(\widehat{\mathcal F}_{pd,N})\ge\mu_N>0
\]

and directed residual estimates prove

\[
 \boxed{
 \delta_N^\dagger\delta_N<\beta\mu_N,
 }
\tag{19}

then (17) and the singular-value perturbation inequality prove that
`mathcal F` is invertible. B233's exact block equivalence then proves that
`L_beta` is invertible.

Holding `Ny=129` and sending only `Nz` to infinity is not the exhaustion used
above: modes such as `(130,0)` are excluded forever. A vertical ladder alone
therefore cannot invoke (18).

## 5. Exact ideal-sampling tail no-go

The following construction proves why ideal exact uniform nodal values are not,
by themselves, analytic tail bounds under B233's abstract hypotheses. It uses
the same grid size as B234 but not B234's binary64 node arithmetic.

Let a vertical grid have size `G`, choose an integer multiple `L` of `G`, and
for any real amplitude `a` add

\[
 \delta Q(y,z)=a\cos y\sin(Lz),
 \qquad
 \delta V(y,z)=-aL\sin y\cos(Lz).
\tag{20}
\]

This perturbation is real and smooth, has only horizontal shifts `+1,-1`, and
has B233's even-`Q`, odd-`V` reflection. Moreover,

\[
 \partial_y\delta V+\partial_z\delta Q=0.
\tag{21}
\]

At every grid node `z_j=2 pi j/G`,

\[
 \delta Q(y,z_j)=a\cos y\sin(2\pi jL/G)=0.
\tag{22}
\]

Thus, in the ideal exact nodal-data model, adding (20) leaves every exact
sampled `Q_p` value and its exact discrete Fourier transform unchanged.

The analytic operator does change. In B233's Fourier convention, use the low
input `(n,m)=(1,0)`, horizontal shift `p=-1`, and vertical shift `j=L`. The
output is `(0,L)`. The corresponding `Q` coefficient has magnitude `|a|/4`,
while the exact transport multiplier has magnitude `L`. Thus

\[
 \left|(L_\beta)_{(0,L),(1,0)}\right|
 =\frac{|a|L}{4}.
\tag{23}
\]

After diffusion weighting, its magnitude is

\[
 \frac{|a|L}{4\sqrt{L^2-5/2}}
 >\frac{|a|}{4},
\tag{24}
\]

and it tends to `|a|/4` as `L->infinity`. For the canonical `G=L=8192` and
`a=1`, (23) is exactly `2048`, while the square of (24) is exactly

\[
 \frac{8\,388\,608}{134\,217\,723}>\frac1{16}.
\tag{25}
\]

The ideal exact sample data are identical while the analytic exterior response
can be scaled arbitrarily through `a`. Hence no bound depending only on one
fixed grid's ideal exact `Q` nodal values can uniformly bound the analytic
residual over the full B233 smooth divergence-free class.

B234's implemented nodes are binary64 evaluations of `2*pi*j/G`. They are not
the exact real numbers in (22): direct evaluation of `sin(8192 z_j)` on that
runtime path has 8,191 nonzero entries and maximum magnitude about
`5.63e-12`. B246 therefore does **not** claim that (20) preserves B234's
sampled bytes. The implemented arrays remain nondirected numerical data, and
the exact ideal-sampling no-go cannot be promoted to byte identity.

This no-go does not apply after the intended B234 coefficient functions are
fixed analytically and their complete Fourier tails are bounded. That is the
required repair.

## 6. Relation to the sealed B245 row

At B245's final nondirected sampled row,

\[
 \beta=10^{-8},
 \qquad
 \mu_{129,224}=7.56563177597209\times10^{-8}.
\]

The balanced weighted-residual target suggested by (19) is

\[
 \sqrt{\beta\mu}=2.7505693548740213\times10^{-8}.
\]

The sampled vertical components are about 216 and 220 times that target. Even
if those vertical components vanished, the sampled horizontal components alone
have product ratio

\[
 \frac{(7.4777463414\times10^{-7})(7.5325391471\times10^{-7})}
 {\beta\mu}
 =744.5038129792787.
\]

These numbers explain why vertical-only continuation cannot close the present
sampled gate. They are nondirected binary64 diagnostics and are not inserted
into (19) as analytic bounds.

## Scope boundary

B246 proves (3)--(19) under B233's stated smooth real divergence-free profile
hypotheses and proves the ideal-exact-sampling no-go (20)--(25) over that
abstract class. It does not establish byte identity for the B234 binary64
sampler, direct the Fourier tail of the intended B234 formula, direct
the finite corrected margin, satisfy (19), decide the current adjoint kernel,
test source compatibility, construct a stationary root, control a
Navier--Stokes trajectory, prove regularity, or solve the Clay problem.
