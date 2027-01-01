# B211: exact horizontal-gate escape and inverse no-go

## Theorem statement

Let

\[
F(v,\beta)=N(v)-\beta(L-\lambda(v))v,
\qquad
N(v)=-P((v\cdot\nabla)v),
\qquad L=-\Delta,
\]

on the standard (2\pi)-periodic cubic torus, with normalized (L^2)
inner product, and let

\[
v_0=(\cos z+\cos2z)e_1,qquad \lambda(v_0)=\frac52.
\]

Write (\Pi_h) for full averaging in (x,y), (Q=I-\Pi_h), and
(r=Q(v-v_0)=Qv). For every fixed (s>3/2), put
(X=H^{s+2}_{\sigma,0}) and (Y=H^s_{\sigma,0}).

B211 proves the following exact statements.

1. There is the explicit open neighborhood
   \[
   \mathcal U=\{v\ne0:\ell((L-\lambda(v))v)>\tfrac12\},
   \quad
   \ell(y)=\frac{(\Pi_hy,g_0)}{\|g_0\|_2^2},
   \]
   where (g_0=(L-5/2)v_0). More generally, every root satisfying the weak
   threshold (\ell((L-\lambda(v))v)\ge1/2) obeys
   \[
   |\beta|\le 2\|r\|_2^2.
   \tag{1}
   \]
2. An exact Hermitian high-pair family solves (\Pi_hF=0), has
   (\lambda(v)=5/2), converges to (v_0) for a suitable amplitude exponent,
   and has a certified nonzero nonhorizontal residual. It is not a root of
   (F=0).
3. If exact roots with (\beta_j\ne0) obey
   ((v_j,\beta_j)\to(v_0,0)) in (X\times\mathbb R), then, with
   (r_j=Q(v_j-v_0)) and (\epsilon_j=\|r_j\|_X),
   \[
   \epsilon_j>0\quad\hbox{eventually},
   \qquad
   \frac{\beta_j}{\epsilon_j^2}\longrightarrow0.
   \tag{2}
   \]
4. (DN(v_0):X\to Y) has no uniform inverse on the streamwise-nonzero
   subspace. Exact toroidal quasimodes give an (O(\delta^4)) ratio, and the
   elementary Fourier witnesses (h_N=\cos(Nx)e_2) give an (O(N^{-1}))
   ratio.
5. Fixed finite-support isolation and analytic-branch rigidity do not alone
   exclude frequency-escaping roots. A continuous degree-two polynomial map
   on a weighted (\ell^2) space gives an exact abstract countermodel.

## 1. The exact quadratic horizontal gate

Set (S=\Pi_hv), so (v=S+r). Incompressibility and zero mean give

\[
S=(S_1(z),S_2(z),0).
\]

Therefore (N(S)=0). Each term in the bilinear cross interaction between
(S) and (r) retains the nonzero horizontal Fourier wavevector of (r).
Consequently

\[
\boxed{\Pi_hN(v)=\Pi_hN(r).}
\tag{3}
\]

At the base point,

\[
g_0=(L-\tfrac52)v_0
=\frac32(\cos2z-\cos z)e_1,
\qquad \|g_0\|_2^2=\frac94.
\tag{4}
\]

Using that (P) is self-adjoint and (g_0) is divergence-free,
periodic integration by parts gives

\[
\begin{aligned}
(N(r),g_0)
&=-((r\cdot\nabla)r,g_0)\\
&=((r\cdot\nabla)g_0,r)
=\langle g_0'(z)r_3r_1\rangle.
\end{aligned}
\tag{5}
\]

Here (\|g_0'\|_\infty\le 9/2). Since
(|r_1r_3|\le(r_1^2+r_3^2)/2),

\[
|(N(r),g_0)|\le\frac94\|r\|_2^2,
\qquad
|\ell(N(r))|\le\|r\|_2^2.
\tag{6}
\]

The set (\mathcal U) in the theorem, defined with a strict inequality, is
open in (X), because
(v\mapsto\lambda(v)) is continuous away from zero, and it contains (v_0)
because (\ell(g_0)=1). The following estimate holds on the larger weak
threshold set (\ell((L-\lambda(v))v)\ge1/2). Applying (\ell\) to
(F(v,\beta)=0), then using (3) and (6), yields

\[
|\beta|\,\ell((L-\lambda(v))v)
=|\ell(N(r))|\le\|r\|_2^2.
\]

This proves (1). The constant (2) comes from the explicit threshold
(\ell((L-\lambda(v))v)\ge1/2); no unspecified neighborhood constant is used.

## 2. Full exact convolution of the high pairs

For an integer (N\ge2), define

\[
\begin{array}{ll}
p_1=(N,0,-N),&a_{p_1}=(1,0,1),\\
q_1=(-N,0,N+1),&a_{q_1}=(1,0,N/(N+1)),\\
p_2=(0,N,-N),&a_{p_2}=(0,1,1),\\
q_2=(0,-N,N+2),&a_{q_2}=e_1.
\end{array}
\tag{7}
\]

Set

\[
r_{p_1}=A_1a_{p_1},\quad
r_{q_1}=-iA_1a_{q_1},\quad
r_{p_2}=A_2a_{p_2},\quad
r_{q_2}=iA_2a_{q_2},
\tag{8}
\]

and (r_{-k}=\overline{r_k}). Every coefficient is perpendicular to its
wavevector, so (r) is real and divergence-free.

The source enumerates every ordered pair in the exact formula

\[
N(r)_k=-iP_k\sum_{p+q=k}(r_p\cdot q)r_q
\tag{9}
\]

over all eight active modes. Filtering that full enumeration by zero
horizontal wavevector leaves exactly

\[
k=\pm e_3,\quad k=\pm2e_3,
\]

and gives, with (C_N=(2N+1)/(N+1)),

\[
N(r)_{\pm e_3}=-C_NA_1^2e_1,
\qquad
N(r)_{\pm2e_3}=2A_2^2e_1.
\tag{10}
\]

The zero output is exactly zero. This also follows generally from
periodicity and incompressibility, but it is independently present in the
enumerated convolution.

The same full enumeration exposes a decisive nonhorizontal output. At

\[
k_*=p_1+p_2=(N,N,-2N),
\]

only the ordered pairs ((p_1,p_2)) and ((p_2,p_1)) contribute, and

\[
\boxed{N(r)_{k_*}=\frac{4i}{3}NA_1A_2(1,1,1).}
\tag{11}
\]

A horizontal shear can shift vertical frequency but cannot create horizontal
wavevector ((N,N)) from a single high mode. Thus the shear/high cross terms
do not alter (11).

## 3. An exact solution of the horizontal projection

Let `d>=2` be an integer. Choose the centered Stokes target and the first
horizontal amplitude by

\[
S_N=\frac52,\qquad a_{1,N}=1+N^{-2d+2},
\]

and define the horizontal shear

\[
\sigma_N=(a_{1,N}\cos z+\cos2z)e_1.
\tag{12}
\]

The normalized mass and Stokes moment coefficients of the first high pair are

\[
H_1=2\left(3+\frac{N^2}{(N+1)^2}\right),
\]

\[
D_1=8N^2+2\frac{(N^2+(N+1)^2)^2}{(N+1)^2},
\qquad E_1=D_1-\frac52H_1.
\tag{13}
\]

For the second pair they are

\[
H_2=6,qquad D_2=12N^2+8N+8,
\qquad E_2=D_2-\frac52H_2=12N^2+8N-7.
\tag{14}
\]

Choose the positive square roots of

\[
A_1^2=
\frac{\frac34(a_{1,N}^2-1)}{E_1+C_NE_2/(2a_{1,N})},
\qquad
A_2^2=\frac{C_NA_1^2}{2a_{1,N}},
\qquad
\beta_N=\frac83A_2^2.
\tag{15}
\]

All quantities under the square roots are positive for `N>=2`. The
horizontal part has

\[
H_h=\frac{a_{1,N}^2+1}{2},\qquad D_h=\frac{a_{1,N}^2+4}{2},
\qquad D_h-S_NH_h=\frac34(1-a_{1,N}^2).
\tag{16}
\]

Equations (13)--(15) therefore give

\[
(D_h+A_1^2D_1+A_2^2D_2)
-S_N(H_h+A_1^2H_1+A_2^2H_2)=0.
\]

Thus the full field `v_N=sigma_N+r_N` has exactly

\[
\lambda(v_N)=\frac52.
\tag{17}
\]

Using (10), the only horizontal equations reduce to

\[
-C_NA_1^2+\frac34\beta_Na_{1,N}=0,
\qquad
2A_2^2-\frac34\beta_N=0.
\tag{18}
\]

Hence

\[
\boxed{\Pi_hF(v_N,\beta_N)=0}
\tag{19}
\]

exactly. However, (v_{N,k_*}=0), so the linear centered-Stokes term at
(k_*) is zero, while (11) is nonzero. In particular,

\[
|F(v_N,\beta_N)_{k_*}|^2
=\frac{16}{3}N^2A_1^2A_2^2>0.
\tag{20}
\]

The family is a horizontal-gate solution and is never asserted to be a root.

The exact asymptotic ledger is

\[
A_1^2\sim\frac3{56}N^{-2d},
\quad A_2^2\sim\frac3{56}N^{-2d},
\quad \beta_N\sim\frac17N^{-2d},
\tag{21}
\]

and

\[
\|r_N\|_{H^{s+2}}=\Theta(N^{s+2-d}).
\tag{22}
\]

Thus every integer (d>s+2) gives (v_N\to v_0) in (X) and
(\beta_N\to0). If (s+4) is integral, the suggested choice (d=s+4)
gives (\|r_N\|_X=\Theta(N^{-2})). More generally one may take any integer
(d\ge\lceil s+4\rceil).

## 4. Exact sequential superquadratic no-go

Let exact roots ((v_j,\beta_j)\to(v_0,0)) in (X\times\mathbb R) satisfy
(\beta_j\ne0). Write

\[
S_j=\Pi_hv_j,qquad r_j=Q(v_j-v_0),qquad
\epsilon_j=\|r_j\|_X.
\]

First, (\epsilon_j>0) eventually. If (r_j=0), then (v_j) is a
horizontal shear and (N(v_j)=0). Since (\beta_j\ne0), the root equation
forces ((L-\lambda(v_j))v_j=0), so that shear is supported on one vertical
Stokes shell (n^2). Continuity puts (\lambda(v_j)) strictly between (2)
and (4) for large (j), where there is no vertical square. This is
impossible.

Estimate (1) gives (\beta_j=O(\epsilon_j^2)). Put
(q_j=r_j/\epsilon_j). Expanding the (Q)-equation about (v_0), using
(N(S_j)=0), gives the exact identity

\[
DN(v_0)q_j+QB(S_j-v_0,q_j)+\epsilon_jQN(q_j)
=\beta_j(L-\lambda(v_j))q_j.
\tag{23}
\]

The last three terms tend to zero in (Y), so

\[
DN(v_0)q_j\to0\quad\hbox{in }Y.
\tag{24}
\]

The unit sequence (q_j) is weakly compact in (X). Along every subsequence,
Rellich compactness supplies a further subsequence converging strongly in
(H^{s+1}). Every such limit (h) satisfies (DN(v_0)h=0) and (Qh=h).
The sealed B208 kernel theorem states

\[
\ker DN(v_0)=\{(H(y,z),G(z),0)\}.
\]

Intersecting with the range of (Q) removes (G) and forces (H) to have
zero (y)-mean. Thus (h=H(y,z)e_1), and (N(h)=0). Continuity of
(N:H^{s+1}\to H^s) shows that every subsequential limit of
(\Pi_hN(q_j)) is zero. Hence

\[
\Pi_hN(q_j)\to0\quad\hbox{in }Y.
\tag{25}
\]

Finally, the exact scalar gate equation is

\[
\epsilon_j^2\ell(\Pi_hN(q_j))
=\beta_j\ell((L-\lambda(v_j))v_j).
\tag{26}
\]

The second factor on the right tends to (\ell(g_0)=1), while the first
factor on the left tends to zero. Dividing (26) proves (2).

This is stronger than the neighborhood estimate (\beta=O(\epsilon^2)), but
it is sequential. It does not provide a quantitative modulus uniform over
all escaping frequencies.

## 5. Exact inverse obstructions

Let (f(z)=\cos z+\cos2z), and choose nonzero
(\phi\in C_c^\infty((-1,1))). For sufficiently small (\delta>0), define
periodically

\[
h_\delta=(0,\phi((z-\pi)/\delta)\sin x,0).
\tag{27}
\]

It is divergence-free, and (N(h_\delta)=0) because it has only an (e_2)
component and is independent of (y). The vector before the Leray projection
is already divergence-free, so

\[
DN(v_0)h_\delta
=(0,-f(z)\phi((z-\pi)/\delta)\cos x,0).
\tag{28}
\]

At the critical layer,

\[
f(\pi+x)=-\frac32x^2+O(x^4).
\tag{29}
\]

Standard localized Sobolev rescaling, applied to (27)--(29), gives constants
(0<c<C<\infty), depending on (s,\phi) but not (\delta), such that

\[
c\delta^4\le
\frac{\|DN(v_0)h_\delta\|_{H^s}}
     {\|h_\delta\|_{H^{s+2}}}
\le C\delta^4.
\tag{30}
\]

This is an analytic scaling statement; sampled inequalities are not used as
its proof.

There is also a structural proof. On the streamwise-nonzero subspace,
(DN(v_0):H^{s+2}\to H^s) factors through (H^{s+1}\), so it is compact.
B208 proves that its kernel on every streamwise-nonzero block is zero. If its
range were closed, the inverse from its range to (H^{s+2}) would be bounded,
making the identity on an infinite-dimensional space compact. Therefore the
range is not closed and no uniform inverse exists.

For a simpler exact Fourier witness, let

\[
h_N=\cos(Nx)e_2.
\]

Then (N(h_N)=0) and

\[
DN(v_0)h_N=Nf(z)\sin(Nx)e_2.
\]

With the inhomogeneous Fourier definition of (H^s), the squared norm ratio
is exactly

\[
\frac{N^2\big((1+N^2+1)^s+(1+N^2+4)^s\big)}
{2(1+N^2)^{s+2}}
=\Theta(N^{-2}),
\tag{31}
\]

so the ratio is (\Theta(N^{-1})).

## 6. Abstract polynomial escape model

Let

\[
X=\left\{x:\sum_{n\ge1}n^2x_n^2<\infty\right\},
\qquad Y=\mathbb R\times\ell^2,
\]

and define the continuous degree-two polynomial map

\[
G_0(x,\beta)=\beta-\sum_{n\ge1}n^2x_n^2,
\qquad
G_n(x,\beta)=(1-n\beta)x_n.
\tag{32}
\]

For every (n),

\[
\beta_n=\frac1n,
\qquad x^{(n)}=n^{-3/2}e_n
\tag{33}
\]

is an exact root, while

\[
\|x^{(n)}\|_X=n^{-1/2}\to0,
\qquad \beta_n\to0.
\]

On any fixed finite coordinate set (K), a nonzero coordinate forces
(\beta=1/n) for some (n\in K). Hence nonzero-(\beta) roots on that fixed
support are isolated away from ((0,0)).

Every continuous, hence every real-analytic, root branch through ((0,0))
has (\beta\equiv0): wherever (\beta\ne0), its value must lie in the
countable set ({1/n}), and continuity on a connected interval makes a
nonzero such value locally constant, which cannot approach zero at the base.
Then (32) forces (x\equiv0).

Thus the two logical ingredients sealed by B209 and B210 are compatible with
an escaping sequence in an infinite-dimensional polynomial problem. This is
a logical countermodel, not a Navier--Stokes root construction.

## 7. Exact tail envelope for any genuine root

Suppose (v) is an exact root with (\beta\ne0), and define

\[
A_0=\sum_k|v_k|,
\qquad
T_1(R)=\sum_{|k|\ge R}|k|\,|v_k|.
\]

The symmetrized convolution bound gives

\[
|N_k|\le |k|\sum_{p+q=k}|v_p||v_q|.
\tag{34}
\]

If ((2R)^2\ge2\lambda(v)), the root equation for (|k|\ge2R) implies

\[
|k||v_k|\le\frac2{|\beta|}\sum_{p+q=k}|v_p||v_q|.
\]

For (p+q=k) with (|k|\ge2R), at least one of (|p|,|q|) is at least
(R). Summing, using symmetry, and then
(\sum_{|p|\ge R}|v_p|\le T_1(R)/R), yields

\[
\boxed{T_1(2R)\le\frac{4A_0}{|\beta|R}T_1(R).}
\tag{35}
\]

If (R_0\ge8A_0/|\beta|) also satisfies the spectral condition, iteration
gives

\[
T_1(2^jR_0)\le2^{-j(j+1)/2}T_1(R_0).
\tag{36}
\]

This proves supergeometric dyadic decay only beyond an onset
(R_0=O(|\beta|^{-1})). That onset degenerates as (\beta\to0), so (36) is
fully compatible with B210 frequency escape and is not a uniform tail cutoff.

## 8. Heuristic boundary and exact truth boundary

A pure poloidal critical layer of width (\delta) and (X)-size (\epsilon)
suggests the linear balance (\beta\sim\delta^4), while its horizontal stress
suggests

\[
\beta\sim\epsilon^2\delta^{2s+5}.
\]

Equating the two would require
(1\sim\epsilon^2\delta^{2s+1}), incompatible with
(\epsilon,\delta\to0). This scaling is heuristic only. A mixed low-kernel
component and high-frequency correction can generate cross terms of a
different size; B211 does not exclude that loophole.

The full nonhorizontal equations remain unsolved. B211 constructs no exact
nonzero-(\beta) Navier--Stokes root, no branch, no continuation theorem, and
no regularity result. It makes no literature-novelty claim and does not solve
the Clay problem.

## Dependency boundary

The executable certificate verifies the complete sealed B208 and B210
artifact closures, invokes both canonical summary verifiers, checks their
mathematical digests and verdicts, binds its runtime source through
`Path(__file__).resolve()`, and independently anchors this proof, the research
record, and the evidence README.
