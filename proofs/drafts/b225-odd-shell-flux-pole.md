# B225 draft: odd-shell flux and the first outward pole

## Status and scope

**EXACT POINT-LAYER NO-GO FOR THE MINIMAL SEQUENTIAL ODD PLANAR CHAIN.**
B224 shows that cancelling the unbalanced B223 `eta=1` equation transfers a
comparable real residual to `eta=3`.  B225 adds the smallest planar
`eta=3` coefficient, cancels that residual by the base shear, and follows
its first outward output.

The first `eta=3` compensator is smooth.  Its interaction with the constant
B218 `eta=2` streamwise kernel creates equal and opposite `eta=1` and
`eta=5` coefficients.  In the point-layer limit, the coefficient needed for
the next base inversion has a nonzero trace at a simple zero of `f'`.
Consequently the formal `eta=5` compensator has a pole.  The nonzero trace
persists for the original even narrow packets.

The theorem concerns the minimal sequential planar odd chain driven only by
the base shear and the fixed constant `eta=2` streamwise kernel.  An
independent `eta=5` streamwise kernel, simultaneous multichannel
cancellation, a different stress phase, additional horizontal blocks, and
larger or infinite systems are not classified.  Nothing below is a
stationary root, branch, quartic theorem, trajectory, regularity theorem, or
Clay claim.

## 1. Centered convention and point-layer response

Use the centered coordinate `x=z-pi`.  Then

\[
 f'(x)=\sin x-2\sin2x
 =\sin x(1-4\cos x).
\tag{1}
\]

Besides `x=0,pi`, its simple roots are

\[
 x=\mathord\pm\alpha,
 \qquad
 \alpha=\arccos(1/4).
\tag{2}
\]

Indeed,

\[
 (f')'(\mathord\pm\alpha)=4\sin^2\alpha=\frac{15}{4}.
\tag{3}
\]

Normalize the even B218 layer mass to one.  Its positive `eta=2` planar
vertical coefficient converges to the odd periodic point-layer response

\[
 q_0(x)=\sum_{n\ge1}a_n\sin(nx),
\tag{4}
\]

where

\[
 a_n=\frac{2n}{(n^2+4)(2n^2+3)}
 =\frac25\left(
 \frac{n}{n^2+3/2}-\frac{n}{n^2+4}
 \right).
\tag{5}
\]

Normalized Fourier orthogonality gives

\[
 \left\langle f'q_0\right\rangle
 =\frac12(a_1-2a_2)
 =\frac12\left(\frac2{25}-\frac1{11}\right)
 =-\frac3{550}.
\tag{6}
\]

Thus the B223 winding normalization is nonzero.

## 2. Closed form and signs at the simple roots

For `c>0` and `0<x<2pi`, the standard sine-series identity is

\[
 \sum_{n\ge1}\frac{n\sin(nx)}{n^2+c^2}
 =\frac\pi2\frac{\sinh(c(\pi-x))}{\sinh(c\pi)}.
\tag{7}
\]

Put `a=sqrt(3/2)`.  Equations (5)--(7) give

\[
 \boxed{
 q_0(x)=\frac\pi5\left[
 \frac{\sinh(a(\pi-x))}{\sinh(a\pi)}
 -\frac{\sinh(2(\pi-x))}{\sinh(2\pi)}
 \right].
 }
\tag{8}
\]

At `x=alpha`, put `y=pi-alpha`, so `0<y<pi`.  The function

\[
 c\longmapsto\frac{\sinh(cy)}{\sinh(c\pi)}
\tag{9}
\]

is strictly decreasing: its logarithmic derivative is
`y coth(cy)-pi coth(c pi)<0`, because `t coth(t)` is strictly increasing.
Since `a<2`, (8) implies

\[
 \boxed{q_0(\alpha)>0.}
\tag{10}
\]

Differentiating (8) gives

\[
 q_0'(\alpha)=\frac\pi5\left[
 -\frac{a\cosh(ay)}{\sinh(a\pi)}
 +\frac{2\cosh(2y)}{\sinh(2\pi)}
 \right].
\tag{11}
\]

The function

\[
 c\longmapsto\frac{c\cosh(cy)}{\sinh(c\pi)}
\tag{12}
\]

is strictly decreasing on `[a,2]`.  Its logarithmic derivative obeys

\[
 \frac1c+y\tanh(cy)-\pi\coth(c\pi)
 \le\frac1c+y-\pi
 =\frac1c-\alpha<0,
\tag{13}
\]

because `1/a<alpha`.  Hence

\[
 \boxed{q_0'(\alpha)<0.}
\tag{14}
\]

Oddness of `q_0` makes `q_0'` even, so

\[
 q_0(\mathord\pm\alpha)\ne0,
 \qquad
 q_0'(\mathord\pm\alpha)\ne0.
\tag{15}
\]

## 3. Exact stress phases

Let `F_B=-f'q_0` be the real `eta=2` coefficient repaired by B223 and put

\[
 AB=\left|\left\langle F_B\right\rangle\right|
 =\frac3{550}.
\tag{16}
\]

The Wronskian phase satisfies

\[
 \vartheta'=\frac{f'q_0}{AB}.
\tag{17}
\]

Both `f'` and `q_0` are odd, so after fixing the primitive at the center,

\[
 \vartheta(x)=\theta_0+\phi(x),
 \qquad
 \phi(-x)=-\phi(x).
\tag{18}
\]

The centered `g_0'` is odd.  Expanding the B223 stress condition shows that

\[
 \boxed{\theta_0=\mathord\pm\frac\pi4}
\tag{19}
\]

are exact stress-zero choices: the remaining integrand is odd.

Write

\[
 U=A\cos\vartheta,
 \qquad
 W=B\sin\vartheta.
\tag{20}
\]

At least one of `W(alpha)` and `W(-alpha)` is nonzero for either choice in
(19).  Otherwise

\[
 \theta_0+\phi(\alpha)\in\pi\mathbb Z,
 \qquad
 \theta_0-\phi(\alpha)\in\pi\mathbb Z,
\tag{21}
\]

which would imply `2 theta_0 in pi Z`, contradicting (19).

## 4. The smooth `eta=3` compensator

B224's exact identity says that after leading `eta=1` cancellation, the
remaining `eta=3` coefficient is

\[
 E_3=f'W+2q_0U'.
\tag{22}
\]

Equations (17) and (20) give

\[
 U'=-\frac{f'q_0W}{B^2}.
\tag{23}
\]

Therefore

\[
 E_3=f'W\left(1-2\frac{q_0^2}{B^2}\right).
\tag{24}
\]

Adding only a real planar `eta=3` vertical coefficient, the base shear
closes (24) with the smooth choice

\[
 \boxed{
 Q_3=-\frac{E_3}{f'}
 =-W\left(1-2\frac{q_0^2}{B^2}\right).
 }
\tag{25}
\]

No division singularity occurs at this first step because the factor `f'`
is explicit in (24).

## 5. Equal lower and upper flux

Let the constant B218 streamwise `eta=2` coefficient be `H_2=h`.  The
general B223 convolution formula gives the outputs of `Q_3` acting on
`H_2`:

\[
 \boxed{
 T_1=\frac{2h}{3}Q_3',
 \qquad
 T_5=-\frac{2h}{3}Q_3'.
 }
\tag{26}
\]

Thus the new correction reopens `eta=1` and creates `eta=5` with equal raw
magnitude and opposite sign.

More generally, for real odd planar coefficients `Q_m`, define

\[
 J_m=\frac{2h}{m}Q_m'.
\tag{27}
\]

Their interaction with `H_2` contributes at every positive odd shell

\[
 \boxed{T_n=J_{n+2}-J_{n-2},}
\tag{28}
\]

where reality gives `J_-1=-J_1`.  Hence, for odd `N`,

\[
 \boxed{
 \sum_{\substack{1\le n\le N\\n\ {\rm odd}}}T_n
 =J_N+J_{N+2}.
 }
\tag{29}
\]

This is an exact discrete shell-flux identity.  A decaying infinite odd
chain has zero total internal flux, but no coefficient contraction occurs
at the forcing level.

The same `Q_3` also acts on the `eta=1` kernel and produces

\[
 T_2=Q_3U'+\frac13Q_3'U,
 \qquad
 T_4=Q_3U'-\frac13Q_3'U.
\tag{30}
\]

These are additional `eta=2,4` equations.  Planar interactions involving
the new channel occupy the sum/difference shells `1,2,4,5,6`; they are not
needed for the pole below and remain unsolved.

## 6. The next outward inversion has a pole

Differentiating (25) gives

\[
 Q_3'
 =-W'\left(1-2\frac{q_0^2}{B^2}\right)
 +\frac{4Wq_0q_0'}{B^2}.
\tag{31}
\]

At either simple root `x=+-alpha`, equation (17) gives `vartheta'=0`, hence
`W'=0`.  By (15) and Section 3, at least one of those roots satisfies

\[
 \boxed{
 Q_3'(\mathord\pm\alpha)
 =\frac{4Wq_0q_0'}{B^2}\ne0.
 }
\tag{32}
\]

Cancelling the `eta=5` output in (26) only by a new planar `eta=5`
coefficient and the base shear would require

\[
 \boxed{
 Q_5=\frac{2h}{3f'}Q_3'
 }
\tag{33}
\]

up to the fixed common orientation sign.  Equations (3) and (32) show that
(33) has a simple pole at one or both of `+-alpha`.  It is not continuous,
let alone an `X` state.  Therefore the minimal sequential outward planar
odd chain stops at its second inversion.

Formally, if every quotient were smooth, the recurrence

\[
 Q_{m+2}=\frac{2h}{mf'}Q_m'
\tag{34}
\]

would gain the amplitude factor `h/m`.  The trace obstruction (32) occurs
before that formal contraction can be used.

## 7. Persistence for narrow even layers

For the finite-width B218 packet, write

\[
 q_\varepsilon(x)
 =\sum_{n\ge1}a_nm_\varepsilon(n)\sin(nx),
\tag{35}
\]

where evenness and mass normalization give

\[
 |m_\varepsilon(n)|\le1,
 \qquad
 m_\varepsilon(n)\longrightarrow1
\tag{36}
\]

for every fixed `n`.  Since

\[
 \sum_{n\ge1}a_n<\infty,
 \qquad
 \sum_{n\ge1}na_n<\infty,
\tag{37}
\]

dominated convergence in the Fourier series gives

\[
 q_\varepsilon\longrightarrow q_0
 \quad\text{in }C^1.
\tag{38}
\]

The nonzero mean (6), the normalized primitive (17), and the exact parity
phases (19) therefore converge as well.  At the root selected in (32),

\[
 W_\varepsilon q_\varepsilon q_\varepsilon'
 \longrightarrow Wq_0q_0'\ne0.
\tag{39}
\]

Thus `Q_(3,epsilon)'/f'` remains nondivisible at that same simple root for
all sufficiently small `epsilon`.  The pole obstruction is not an artifact
of replacing the narrow layer by a point source.

## 8. Result and next gate

The minimal sequential odd planar chain has the exact behavior:

1. a smooth `eta=3` planar coefficient cancels the B224 survivor;
2. its interaction with `H_2` reopens `eta=1` and exports the equal opposite
   forcing to `eta=5`;
3. the general odd interaction is the discrete flux (28)--(29);
4. the required `eta=5` base inverse has a pole at a simple critical root,
   both in the point-layer limit and for sufficiently narrow even packets.

The next falsifiable gate must bypass (33), for example by adding a
streamwise `eta=5` kernel and another planar channel simultaneously so that
the numerator vanishes at every zero of `f'`.  Such a multichannel
transmission problem is outside this packet.

## Truth boundary

- Equations (1)--(34) are exact for the point-layer response and displayed
  sequential ansatz.
- Equations (35)--(39) prove persistence for the normalized even B218 layer
  multipliers under the stated dominated-convergence properties.
- The no-go is only for base inversion of the first exported `eta=5`
  coefficient in the minimal sequential planar odd chain.
- Simultaneous compensators, additional streamwise kernels, horizontal
  blocks, and finite or infinite larger closures remain open.
- No stationary root, branch, local isolation, quartic theorem, trajectory,
  regularity, Clay, or novelty claim is made.
