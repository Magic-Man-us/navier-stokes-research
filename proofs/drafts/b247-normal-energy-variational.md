# B247 draft: one-sided normal-energy variational Schur certificate

## Status

B247 proves an exact variational lower bound for the Hermitian part of the
B233 Feshbach operator. It replaces B246's product of full primal and dual
residual norms by a one-sided finite trial energy. Nested trial spaces improve
the lower bound monotonically in Loewner order.

The theorem is exact. A separate binary64 scout found a positive candidate for
the intended B234 sampled profile, but that computation is not a directed
analytic certificate. In particular, it truncates transport output between
successive actions and does not enclose the analytic Fourier tail.

No current-profile invertibility or Navier--Stokes regularity claim is made.

## 1. Normalized high block

Use B246's high space and normalized transport

\[
 H_Q=Q L^2_0(\mathbb T^2;\mathbb C),
 \qquad
 T=D_Q^{-1/2}Q A_q QD_Q^{-1/2},
 \qquad T^*=-T,
\tag{1}
\]

where

\[
 D_Q=Q\left(-\Delta-\frac52\right)Q\ge\frac32 I.
\tag{2}
\]

Let `P` be B233's eight-dimensional low space and set

\[
 f=D_Q^{-1/2}K:P\to H_Q.
\tag{3}
\]

The normalized high block is `beta I-T`. Define

\[
 H=(\beta I-T)^*(\beta I-T)
   =(\beta I+T)(\beta I-T)
   =\beta^2I-T^2
   =\beta^2I+T^*T.
\tag{4}
\]

For every `u` in `H_Q`,

\[
 \langle u,Hu\rangle
 =\beta^2\|u\|^2+\|Tu\|^2
 \ge\beta^2\|u\|^2.
\tag{5}
\]

Thus `H` is bounded, self-adjoint, strictly positive, and invertible. This
argument needs bounded skew-adjointness of `T`; compactness is not needed.

## 2. Exact Hermitian inverse identity

Because `H` is a polynomial in `T`, it commutes with `T`. Direct multiplication
gives

\[
 (\beta I-T)^{-1}=(\beta I+T)H^{-1},
 \qquad
 (\beta I+T)^{-1}=(\beta I-T)H^{-1}.
\tag{6}
\]

Taking their average yields

\[
 \boxed{
 \operatorname{Herm}\bigl((\beta I-T)^{-1}\bigr)
 =\beta H^{-1}.
 }
\tag{7}
\]

In B233's sign convention the exact normalized Feshbach operator is

\[
 \mathcal F=\beta D_P-PA_qP+f^*(\beta I-T)^{-1}f.
\tag{8}
\]

The low--low transport compression is skew-adjoint:

\[
 (PA_qP)^*=-PA_qP.
\]

Combining this fact with (7) and (8),

\[
 \boxed{
 \operatorname{Herm}(\mathcal F)
 =\beta\left(D_P+f^*H^{-1}f\right).
 }
\tag{9}
\]

This is an identity, not an estimate. It shows that the skew resolvent's
Hermitian contribution is a positive normal energy.

## 3. Finite trial lower bound

Let

\[
 V:\mathbb C^r\to H_Q
\]

be any injective finite-rank trial map and define

\[
 M_V=V^*HV
 =\beta^2V^*V+(TV)^*(TV),
 \qquad
 C_V=V^*f.
\tag{10}
\]

Equation (5) makes `M_V` strictly positive. Let

\[
 W=H^{1/2}V.
\]

Then

\[
 V(V^*HV)^{-1}V^*
 =H^{-1/2}W(W^*W)^{-1}W^*H^{-1/2}.
\tag{11}
\]

The middle factor is the orthogonal projection onto `Ran(W)`. Hence

\[
 0\preceq V(V^*HV)^{-1}V^*\preceq H^{-1}.
\tag{12}
\]

Sandwiching by `f` proves

\[
 \boxed{
 \operatorname{Herm}(\mathcal F)
 \succeq
 L_V:=\beta\left[D_P+C_V^*M_V^{-1}C_V\right].
 }
\tag{13}
\]

Only the finite Grams `V*V`, `(TV)*(TV)`, and `V*f` occur in `L_V`. A directed
proof that `L_V` is strictly positive therefore proves that the exact
eight-dimensional Feshbach operator is strictly accretive and invertible. By
B233's exact block equivalence, the full adjoint operator is then invertible.

For unnormalized trial columns `U` with `V=D_Q^(1/2)U`, (13) is equivalently

\[
 L_U=\beta D_P+
 \beta K^*U
 \left[\beta^2U^*D_QU+(AU)^*D_Q^{-1}(AU)\right]^{-1}
 U^*K.
\tag{14}
\]

## 4. Nested trial spaces are monotone

If `Ran(V)` is contained in `Ran(W)`, their transformed spaces satisfy

\[
 \operatorname{Ran}(H^{1/2}V)
 \subseteq
 \operatorname{Ran}(H^{1/2}W).
\]

Orthogonal projections onto nested subspaces are ordered. Equation (11)
therefore gives

\[
 \boxed{L_V\preceq L_W\preceq\operatorname{Herm}(\mathcal F).}
\tag{15}
\]

This is the monotonicity absent from the ordinary first-order Galerkin
resolvent. It applies only after all eight low right-hand sides are jointly
reoptimized over the enlarged common trial space.

Because `f` has finite-dimensional domain, any nested trial family whose union
is dense in `H_Q` makes the projection in (11) converge uniformly on the eight
columns of `H^(-1/2)f`. Consequently

\[
 L_{V_N}\longrightarrow\operatorname{Herm}(\mathcal F)
\]

in the norm of operators on `P`.

## 5. Exact residual gap and targeted enrichment

The optimized trial response and its normal residual are

\[
 X_V=V M_V^{-1}C_V,
 \qquad
 R_V=f-HX_V.
\tag{16}
\]

The normal equations give

\[
 V^*R_V=0.
\tag{17}
\]

Expanding the square and using (17) proves the exact matrix identity

\[
 \boxed{
 f^*H^{-1}f-C_V^*M_V^{-1}C_V
 =R_V^*H^{-1}R_V\succeq0.
 }
\tag{18}
\]

Let `c` be a low vector for which the current lower form is weakest. Put

\[
 v=X_Vc,
 \qquad
 r=R_Vc.
\]

Since `T*=-T`, the residual can be generated without applying `H` as a dense
operator:

\[
 \boxed{
 r=fc-\beta^2v+T(Tv).
 }
\tag{19}
\]

The plus sign before `T(Tv)` is essential.

For any new column `p`, set

\[
 h=V^*Hp,
 \quad d=p^*Hp,
 \quad b=p^*f,
 \quad s=d-h^*M_V^{-1}h,
 \quad g=b-h^*M_V^{-1}C_V.
\tag{20}
\]

If `p` is independent modulo `Ran(V)`, then `s>0`. Block inversion gives

\[
 \boxed{
 C_{[V,p]}^*M_{[V,p]}^{-1}C_{[V,p]}
 =C_V^*M_V^{-1}C_V+g^*s^{-1}g.
 }
\tag{21}
\]

Thus the gain is explicitly positive semidefinite. For the exact targeted
choice `p=r=R_Vc`, let

\[
 p_\perp=p-VM_V^{-1}h.
\]

Then `s=p_perp*H p_perp`, and (17) gives

\[
 gc=p_\perp^*fc=p_\perp^*r=\|r\|^2.
\]

Therefore

\[
 \boxed{
 c^*\left[
 C_{[V,r]}^*M_{[V,r]}^{-1}C_{[V,r]}
 -C_V^*M_V^{-1}C_V
 \right]c
 =\frac{|gc|^2}{s}
 =\frac{\|r\|^4}{s}>0
 }
\tag{22}
\]

whenever `r` is nonzero. This justifies residual-directed trial enrichment.

## 6. Ordinary Galerkin is not a lower method

The exterior-flux term cannot be omitted. In general,

\[
 P_VHP_V
 =\beta^2P_V-(P_VTP_V)^2+(E_VTP_V)^*(E_VTP_V).
\tag{23}
\]

The last term is positive semidefinite. Replacing `H` by
`beta^2-(P_VTP_V)^2` underestimates the normal metric, overestimates its
inverse, and can manufacture positivity.

An exact two-dimensional counterexample is

\[
 \beta=1,
 \qquad
 T=\begin{pmatrix}0&-2\\2&0\end{pmatrix},
 \qquad
 f=\begin{pmatrix}1\\1\end{pmatrix}.
\tag{24}
\]

For the nested coordinate projections `P1=diag(1,0)` and `P2=I`, ordinary
projected inverse corrections are

\[
 c_1^{\rm naive}=1,
 \qquad
 c_2^{\rm naive}=f^T(I-T)^{-1}f=\frac25.
\tag{25}
\]

They decrease. In contrast, `H=5I` and variational trial spaces `V1=e1`,
`V2=I` give

\[
 c_1^{\rm var}=\frac15,
 \qquad
 c_2^{\rm var}=\frac25.
\tag{26}
\]

The first optimized response is `v=(1/5,0)^T`; its residual from (19) is
`r=(0,1)^T`, and

\[
 c_2^{\rm var}-c_1^{\rm var}
 =r^TH^{-1}r=\frac15.
\tag{27}
\]

The wrong sign in (19) produces `(8/5,1)^T`, which is not orthogonal to `e1`.
With low term `D_P=-1/2`, the one-mode naive calculation falsely reports
`+1/2`, while the exact lower value is `-1/10`.

## 7. B247 sampled candidate

A disposable binary64 scout used the sealed B245 cutoff `(Ny,Nz)=(129,224)`
and `beta=10^-8`. Starting from the B245 primal/dual response columns, adding
the normalized source, and then adding 16 eight-column transport powers changed
the minimum eigenvalue of the sampled `L_V` from

\[
 -9.88049221\times10^{-9}
 \quad\hbox{to}\quad
 -3.58672274\times10^{-9}.
\]

The second negative eigenvalue crossed positive during that ladder. Five
subsequent residual-directed one-column enrichments gave

\[
\begin{array}{c|c}
\text{trial columns}&\lambda_{\min}(L_V)\\ \hline
152&-3.58672274\times10^{-9}\\
153&-2.74763272\times10^{-9}\\
154&-1.94023735\times10^{-9}\\
155&-1.14505948\times10^{-9}\\
156&-4.56190991\times10^{-10}\\
157&+1.39342520\times10^{-10}
\end{array}
\tag{28}
\]

The run took 291.13 seconds wall time, 1,857.72 user CPU seconds, 41.58 system
CPU seconds, and 56,037,468 KiB peak RSS, with zero process swap.

These are unsealed nondirected local-reconnaissance values. The 56 GB trial
basis was not persisted, so the artifact records the observed ladder but does
not provide an independent numerical replay. The scout also restricts output
back to its sampled mode set between the two transports in (19), so it does not
include the exact exterior-reentry contribution in (23). Binary64 normal
equations are ill-conditioned at the `beta^2=10^-16` floor. Equation (28) is a
candidate discovery, not a positivity proof.

## 8. Directed promotion gate

A current-profile certificate must freeze a finite trial map `V` and prove,
with outward-directed arithmetic,

1. all entries of `V*V` and `V*f`;
2. all entries of `(TV)*(TV)`, including retained action and analytic exterior
   tails;
3. a strict positive lower bound for `M_V` or every Schur complement used to
   remove dependent columns;
4. a strict positive LDL or Cholesky certificate for the complete eight-by-eight
   lower matrix `L_V`.

The profile tail burden is columnwise. Unlike B246's explicit residual-product
route, B247 does not require a full high-to-high bound on `E_N T Pi_N`. This is
the practical gain: the intended profile's analytic coefficient decay can be
applied directly to finitely many frozen columns.

Even a successful directed B247 certificate would prove only invertibility of
the current B233 adjoint linearization. It would not by itself prove external
source compatibility, construct a nonlinear stationary root, control a
Navier--Stokes trajectory, prove global regularity, or solve the Clay problem.
