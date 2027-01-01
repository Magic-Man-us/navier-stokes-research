# B231 draft: the H3 channel turns the B230 obstruction into a regular local IVP

## Status and scope

**EXACT B223--B230 ANSATZ-SCOPED LOCAL ESCAPE.** B230 proves that the
prescribed `eta=5` source is not in the two-dimensional response span of
`(H4,H5)` constrained by the homogeneous `eta=3,6` flow. B231 identifies the
smallest extra streamwise channel that destroys that conclusion. Adding
`P=H3` restores a beta elliptic term in the `eta=3` equation and contributes
first-order nonlinear terms at `eta=5,6`. At every point where `beta!=0` and
`q!=0`, the enlarged three-equation subsystem is a regular five-dimensional
affine initial-value problem.

Thus B230 is a genuine no-go for its two-response system, but not an
obstruction after `H3` is admitted. The local IVP below does not solve the
newly generated shells, construct periodic coefficients, satisfy monodromy,
construct or isolate a stationary root, control a trajectory, prove
regularity, or solve a Clay problem.

## 1. The B230 differential annihilator

Retain B230's normalized notation and let `L0,L1,L2` be the covariant rows of
the two-dimensional flow. Put

\[
 T=\det\begin{pmatrix}
 L_{0,1}&L_{0,2}\\
 L_{1,1}&L_{1,2}
 \end{pmatrix}.
\tag{1}
\]

The row coefficients

\[
 a_0=\det\begin{pmatrix}L_{1,1}&L_{1,2}\\L_{2,1}&L_{2,2}\end{pmatrix},
 \qquad
 a_1=-\det\begin{pmatrix}L_{0,1}&L_{0,2}\\L_{2,1}&L_{2,2}\end{pmatrix},
 \qquad
 a_2=T
\tag{2}
\]

satisfy the exact vector identity

\[
 \boxed{a_0L_0+a_1L_1+a_2L_2=0.}
\tag{3}
\]

Consequently every scalar function in the two-response span obeys

\[
 a_0 f+a_1 f'+a_2 f''=0.
\tag{4}
\]

For B230's source `F`, the left side of (4) is exactly the augmented
determinant

\[
 \det\begin{pmatrix}
 L_{0,1}&L_{0,2}&F\\
 L_{1,1}&L_{1,2}&F'\\
 L_{2,1}&L_{2,2}&F''
 \end{pmatrix}.
\tag{5}

B230 certifies (5) away from zero at the two point-layer roots. This is the
precise differential-observability form of its obstruction.

## 2. Restore the streamwise eta-three coefficient

Return to the unnormalized B228 coefficients. Write

\[
 K=H_4,\qquad J=H_5,\qquad P=H_3,
\tag{6}
\]

and

\[
 D_m=-\partial_z^2+m^2-\lambda.
\tag{7}
\]

The convolution rule

\[
 \mathcal C_{p,r}=Q_pH_r'-\frac rpQ_p'H_r
\tag{8}
\]

adds the following three exact terms:

\[
 \beta D_3P\quad\hbox{at }\eta=3,
\tag{9}
\]

\[
 qP'-\frac32q'P\quad\hbox{at }\eta=5,
\tag{10}
\]

\[
 Q_3P'-Q_3'P\quad\hbox{at }\eta=6.
\tag{11}
\]

The enlarged subsystem is therefore

\[
 WK'+4W'K+qJ'+\frac52q'J+\beta D_3P=0,
\tag{12}
\]

\[
 WK'-4W'K-\frac{2h}{3}Q_3'
 +qP'-\frac32q'P+\beta D_5J=0,
\tag{13}
\]

\[
 qK'-2q'K+WJ'-5W'J+Q_3P'-Q_3'P=0.
\tag{14}
\]

No `H6` coefficient is needed for this local escape.

## 3. Exact local regularity at a B227 root

Let `z0` be either B227 simple zero of `W`. B227 also gives

\[
 q(z_0)\ne0.
\tag{15}
\]

Assume `beta!=0` and use the state

\[
 Z=(K,J,J',P,P').
\tag{16}
\]

At `W(z0)=0`, order equations (14), (13), and (12), and solve for the three
new derivatives `(K',J'',P'')`. Their coefficient matrix is triangular:

\[
 \begin{pmatrix}
 q&0&0\\
 0&-\beta&0\\
 0&0&-\beta
 \end{pmatrix}_{z=z_0}.
\tag{17}
\]

Its determinant is

\[
 \boxed{q(z_0)\beta^2\ne0.}
\tag{18}
\]

Continuity keeps this matrix invertible on a neighborhood of `z0`.
Equations (12)--(14), together with the identities `(J)'=J'` and `(P)'=P'`,
therefore have the standard affine first-order form

\[
 Z'=\mathcal M(z)Z+b(z).
\tag{19}
\]

For every initial trace `Z(z0)`, smooth coefficients give a unique smooth
local solution. In particular, the B230 second-order scalar annihilator is
not a compatibility condition for the enlarged five-dimensional state.

## 4. Exact boundary

The result proves a local solution only for equations (12)--(14). The new
`H3` channel also opens additional harmonics, including the `Q1/H3`
interaction at `eta=4`, and reality completion opens `eta=0,1,2` channels.
Those equations may impose new compatibility conditions. The local solve
also contains `beta^(-1)` coefficients, so no uniform `X`-budget bound as
`beta->0` follows. Global periodicity, all-zero matching, and the rest of the
stationary system are not addressed.

The next useful gate is therefore not a higher derivative of B230's
two-response determinant. It is either a dual identity for the full finite
shell system, or a shell-flux identity whose boundary term vanishes for an
infinite `H^(s+2)` tail.
