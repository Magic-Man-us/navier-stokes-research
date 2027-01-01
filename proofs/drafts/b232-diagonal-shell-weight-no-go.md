# B232 draft: universal shell weights collapse to ordinary energy

## Status and scope

**EXACT OPERATOR-THEORETIC NO-GO FOR UNIVERSAL DIAGONAL AND LINEAR SHELL
TELESCOPES.** The full `xi=0` streamwise cascade is the Fourier representation
of planar transport `q dot grad H`. B232 proves that a real diagonal shell
multiplier can make this transport invisible for every streamwise field only
when its weights are constant. Because the B225/B228 planar profile contains
the `p=1` harmonic, there is no nonconstant Sobolev, polynomial, exponential,
alternating, or other universal diagonal telescope.

The constant weight gives only the ordinary `L2` energy identity. A separate
linear-shell calculation identifies the first term that defeats B225's
special constant-`H2` flux when the streamwise coefficient varies in `z`.
A profile-dependent linear adjoint is exactly the full adjoint PDE, while a
non-diagonal quadratic multiplier must solve a joint commutant problem with
diffusion.

The homogeneous Rayleigh identity below applies only when the displayed
`xi=0` streamwise equation has no external source from other horizontal
blocks. In the source-driven B218 construction, the source pairing remains
on the right side. Nothing below closes the planar equations, constructs or
isolates a stationary root, controls a trajectory, proves regularity, or
solves a Clay problem.

## 1. The shell representation of planar transport

Let

\[
 H(y,z)=\sum_{n\in\mathbb Z}H_n(z)e^{iny}
\tag{1}
\]

and let `q=(V,Q)` be a smooth real periodic planar field satisfying

\[
 \partial_yV+\partial_zQ=0.
\tag{2}
\]

For a nonzero planar harmonic `p`, incompressibility gives

\[
 V_p=\frac{i}{p}Q_p'.
\tag{3}
\]

Define

\[
 A_qH=q\mathbin\cdot\nabla_{y,z}H.
\tag{4}
\]

The block from input shell `n` to output shell `n+p` is

\[
 \boxed{
 (A_q)_{n+p,n}=Q_p\partial_z-\frac npQ_p'.
 }
\tag{5}
\]

Thus (5) acting on `H_n` is exactly B223's coefficient

\[
 Q_pH_n'-\frac npQ_p'H_n.
\tag{6}
\]

Real periodic divergence-free transport is skew-adjoint:

\[
 A_q^*=-A_q.
\tag{7}
\]

## 2. Classification of universal diagonal weights

Let `mathcal W` be a real self-adjoint diagonal shell multiplier,

\[
 (\mathcal WH)_n=w_nH_n.
\tag{8}
\]

Assume that its transport pairing vanishes for every smooth finite-shell
real field:

\[
 \operatorname{Re}\langle\mathcal WH,A_qH\rangle=0.
\tag{9}
\]

Equations (7)--(9) give

\[
 2\operatorname{Re}\langle\mathcal WH,A_qH\rangle
 =\langle H,[\mathcal W,A_q]H\rangle.
\tag{10}
\]

The commutator is self-adjoint. Since its quadratic form vanishes for every
`H`, it is the zero operator. Its `(n+p,n)` block is

\[
 \boxed{
 (w_{n+p}-w_n)
 \left(Q_p\partial_z-\frac npQ_p'\right).
 }
\tag{11}
\]

Every active planar harmonic therefore forces

\[
 w_{n+p}=w_n\qquad\hbox{for every }n.
\tag{12}
\]

The B225/B228 profile has nonzero `p=1` coefficient `Q_1=W`. Hence

\[
 \boxed{w_n\equiv w.}
\tag{13}
\]

This proves the claimed classification. It is universal in `H` for the
fixed nonzero `p=1` transport channel; it does not classify a multiplier
designed for one preselected solution.

## 3. Truncated boundary flux and the beta term

Let `P_N` project onto shells `|n|<=N`. For the constant weight,
skew-adjointness gives

\[
 \operatorname{Re}\langle P_NH,A_qP_NH\rangle=0.
\tag{14}
\]

The exact truncated flux is therefore

\[
 \boxed{
 \Phi_N=\operatorname{Re}\langle P_NH,A_q(I-P_N)H\rangle.
 }
\tag{15}
\]

If `q` is smooth and `H in H^(s+2)`, `s>3/2`, then

\[
 A_q(I-P_N)H\longrightarrow0\quad\hbox{in }L^2,
\tag{16}
\]

so `Phi_N->0`. For finite planar bandwidth, (15) contains only shell pairs
crossing the boundary `|n|=N`.

Put

\[
 D_n=-\partial_z^2+n^2-\lambda.
\tag{17}
\]

For the homogeneous streamwise equation

\[
 A_qH+\beta DH=0,
\tag{18}
\]

pairing the truncated equation with `P_NH` gives

\[
 \Phi_N+\beta\sum_{|n|\le N}\int
 \left(|H_n'|^2+(n^2-\lambda)|H_n|^2\right)dz=0.
\tag{19}
\]

Passing to the limit yields

\[
 \boxed{
 \beta\sum_n\int
 \left(|H_n'|^2+(n^2-\lambda)|H_n|^2\right)dz=0.
 }
\tag{20}
\]

For nonzero `H,beta`, this is only the Rayleigh quotient

\[
 \boxed{
 \lambda=
 \frac{\sum_n\int(|H_n'|^2+n^2|H_n|^2)dz}
 {\sum_n\int|H_n|^2dz}.
 }
\tag{21}
\]

At `lambda=5/2`, shell `n=1` can balance shells `n>=2`; (21) is not a
contradiction. If (18) has an external source `S`, its pairing
`Re<H,S>` appears on the right of (20), so even the quotient conclusion is
not available without controlling that source.

## 4. Why the B225 linear telescope is exceptional

For one real streamwise pair `H_(+-r)=H_r`, direct use of (6) gives its
contribution to output shell `n` as

\[
 T_n^{(r)}=J_{n+r}^{(r)}-J_{n-r}^{(r)}
 +H_r'(Q_{n-r}+Q_{n+r}),
\tag{22}
\]

where

\[
 J_p^{(r)}=\frac{rH_r}{p}Q_p'.
\tag{23}
\]

Here `p` ranges only over nonzero active planar harmonics; the mean vertical
coefficient is zero by incompressibility and the ambient mean condition.

For scalar weights `a_n`, summation gives

\[
 \sum_na_nT_n^{(r)}
 =\sum_p(a_{p-r}-a_{p+r})J_p^{(r)}
 +H_r'\sum_p(a_{p+r}+a_{p-r})Q_p.
\tag{24}
\]

The first bulk term telescopes only if

\[
 a_{p-r}=a_{p+r},
\tag{25}
\]

whereas the new term vanishes universally only if

\[
 a_{p-r}=-a_{p+r}.
\tag{26}
\]

Thus a variable `H_r` forces the connected weights to vanish. The first exact
non-telescoping term is

\[
 \boxed{H_r'(Q_{n-r}+Q_{n+r}).}
\tag{27}
\]

B225 is exceptional because `r=2` and `H_2=h` is constant, so (27) is zero.

## 5. Adjoint and non-diagonal boundary

Allowing `z`-dependent linear shell weights does not produce a shell-only
recurrence. For a sequence `a`, integration by parts gives

\[
 \langle a,(A_q+\beta D)H\rangle
 =\langle(-A_q+\beta D)a,H\rangle.
\tag{28}
\]

An annihilating sequence must therefore solve the full periodic adjoint PDE

\[
 \boxed{(-A_q+\beta D)a=0.}
\tag{29}
\]

A non-diagonal self-adjoint quadratic multiplier `mathcal P` removes
transport only if `[mathcal P,A_q]=0`. Profile-dependent examples exist, but
diffusion then introduces the commutator

\[
 [A_q,D]H=(\Delta q)\mathbin\cdot\nabla H
 +2\,\partial_iq_j\,\partial_{ij}H,
\tag{30}
\]

which is nonzero for the nonconstant B225/B228 planar profile. A useful
non-diagonal certificate must therefore solve a joint transport-diffusion
spectral problem, not merely reweight shells.

The next falsifiable gate is a certified kernel or resolvent statement for
the full periodic adjoint, or a quantitative estimate that controls the
external source pairing in (20).
