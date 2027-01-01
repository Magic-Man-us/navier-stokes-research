# B227 draft: exact point-layer resonance signs and narrow-layer persistence

## Status and scope

**RIGOROUS RATIONAL-INTERVAL CERTIFICATE FOR THE TWO B226 POINT-LAYER
RESONANCES, PLUS PROFILEWISE FINITE-WIDTH PERSISTENCE.**  B226 derived the
exact fourth-order local compatibility condition for the displayed `Q3/H4`
rescue equation but left the two point-layer values as floating
reconnaissance.  B227 encloses both relevant phase zeros by rational intervals
and proves that `r4>0` at each zero when `B=1`.  Since the general coefficient
is obtained by the positive factor `B^-6`, the nonzero sign is independent of
the positive amplitude normalization.

For every fixed B218 layer shape, the same signs persist at the continued
zeros for all sufficiently narrow positive widths.  The threshold is
existential and depends on the fixed layer profile; no uniform numerical
threshold over all admissible profiles is claimed.

Combined with B226, this excludes a local `X=H^(s+2)` solution of the one
displayed `Q3/H4` rescue equation only when `s>=5/2`.  It does not exclude the
logarithmic solution for `3/2<s<5/2`, close the other generated shells, exclude
larger simultaneous systems, construct or isolate a stationary root, prove
continuation, prove regularity, solve a Clay problem, or claim novelty.

## 1. Point-layer profiles and phase primitive

Work in B225's centered coordinate `x=z-pi`.  Put

\[
 f'(x)=\sin x-2\sin2x,
 \qquad M=\frac3{550},
\tag{1}
\]

and, for `0<x<2pi`,

\[
 q_0(x)=\frac\pi5\left[
 \frac{\sinh(a(\pi-x))}{\sinh(a\pi)}
 -\frac{\sinh(2(\pi-x))}{\sinh(2\pi)}
 \right],
 \qquad a=\sqrt{\frac32}.
\tag{2}
\]

B225 proves `mean(f' q0)=-M`.  Normalize the winding phase by

\[
 \phi(0)=0,
 \qquad \phi'(x)=\frac{f'(x)q_0(x)}M.
\tag{3}
\]

For `c>0` and `n=1,2`, direct differentiation gives

\[
 I_{c,n}(x)
 =\int_0^x\sin(nt)
 \frac{\sinh(c(\pi-t))}{\sinh(c\pi)}\,dt
\tag{4}
\]

\[
 =\frac{
 n-c\sin(nx)\frac{\cosh(c(\pi-x))}{\sinh(c\pi)}
 -n\cos(nx)\frac{\sinh(c(\pi-x))}{\sinh(c\pi)}
 }{c^2+n^2}.
\tag{5}
\]

Consequently the primitive used in the executable certificate is exactly

\[
 \boxed{
 \phi(x)=\frac{110\pi}{3}
 \left[I_{a,1}-I_{2,1}-2(I_{a,2}-I_{2,2})\right](x).
 }
\tag{6}
\]

Parity makes `theta0=+pi/4` and `theta0=-pi/4` exact stress-zero phases.  The
selected zeros solve, respectively,

\[
 \phi(x_+)=-\frac\pi4,
 \qquad
 \phi(x_-)=-\frac{3\pi}4.
\tag{7}
\]

## 2. Directed rational arithmetic

The B227 replay uses no binary floating-point input or operation.

1. Machin's identity
   `pi=16 atan(1/5)-4 atan(1/239)` is enclosed by consecutive alternating
   rational partial sums.  The result is coarsened outward to

   \[
   \frac{3141592653589793238462643383279}{10^{30}}
   <\pi<
   \frac{3141592653589793238462643383280}{10^{30}}.
   \tag{8}
   \]

2. The declared endpoints

   \[
   \frac{1224744871391589049098642037352}{10^{30}}
   <\sqrt{\frac32}<
   \frac{1224744871391589049098642037353}{10^{30}}
   \tag{9}
   \]

   are verified by exact squaring.

3. Sine and cosine use consecutive alternating Taylor sums on the certified
   monotone range `0<=2x<1`.

4. For the exponential, divide the nonnegative argument by `2^6`, take 24
   rational Taylor terms, and bound the omitted tail by

   \[
   \frac{t^{25}}{25!}
   \frac1{1-t/26},
   \qquad 0\le t<\frac18.
   \tag{10}
   \]

   Six directed interval squarings recover the original exponential.

5. After every arithmetic operation, endpoints are rounded outward to the
   exact rational grid `10^-45 Z`.  This is a loss of sharpness only: floor is
   used for every lower endpoint and ceiling for every upper endpoint.

Every remainder and rounding step therefore enlarges the true range.

## 3. Certified roots

The executable replay gives the following outward enclosures.  The residual
is the left side of (7), moved to zero.

| phase | rational root interval | residual at left | residual at right | `theta'` on interval |
|---|---:|---:|---:|---:|
| `theta0=+pi/4` | `[0.22810110266, 0.22810110267]` | `[2.0410918922345e-11, 2.0410918922346e-11]` | `[-7.1876452957854e-11, -7.1876452957853e-11]` | `[-9.228737189170, -9.228737186870]` |
| `theta0=-pi/4` | `[0.34872505512, 0.34872505513]` | `[6.3448057866426e-11, 6.3448057866428e-11]` | `[-1.039687799326e-10, -1.039687799325e-10]` | `[-16.74168378123, -16.74168377856]` |

The endpoint residuals have opposite strict signs, so continuity gives a zero
in each interval.  The strictly negative derivative enclosure makes each zero
unique in its displayed interval and simple.

## 4. Fourth-order coefficient

Let `g=q0^2`, `p=W'`, and use the B226 invariant formula

\[
 r_4=-\frac1{12}D_W^4g
\tag{11}
\]

at `B=1`.  At a phase zero, orientation normalization removes the sign of
`cos(theta)`.  With `k=theta'=f'q0/M`, the required `W` jets are

\[
 p=k,
 \quad p'=k',
 \quad p''=k''-k^3,
 \quad p'''=k'''-6k^2k'.
\tag{12}
\]

The replay substitutes these exact jets and the derivatives of (2) into

\[
\begin{aligned}
 D_W^4g={}&\frac{g^{(4)}}{p^4}
 -\frac{6g^{(3)}p'}{p^5}
 -\frac{4g''p''}{p^5}
 +\frac{15g''(p')^2}{p^6}\\
 &-\frac{g'p^{(3)}}{p^5}
 +\frac{10g'p'p''}{p^6}
 -\frac{15g'(p')^3}{p^7}.
\end{aligned}
\tag{13}
\]

The resulting directed enclosures are

\[
 \boxed{
 r_4(x_+,B=1)\in
 [0.002478604839379260,\ 0.002478604855009362]
 }
\tag{14}
\]

and

\[
 \boxed{
 r_4(x_-,B=1)\in
 [0.000245136166646167,\ 0.000245136167601065].
 }
\tag{15}
\]

Both lower endpoints are strictly positive rational numbers.  B226's scaling
`r4(B)=B^-6 r4(1)` preserves these signs for every `B>0`.

## 5. Persistence for fixed finite-width B218 layers

Let the fixed B218 profile be a nonzero real even
`phi in C_c^infinity((-1,1))` and define the even probability density

\[
 \rho(t)=\frac{\phi(t)^2}{\int\phi^2},
 \qquad
 m_\varepsilon(n)=\int\rho(t)\cos(n\varepsilon t)\,dt.
\tag{16}
\]

The normalized B218 vertical response is

\[
 q_\varepsilon(x)=\sum_{n\ge1}a_nm_\varepsilon(n)\sin(nx),
 \qquad
 a_n=\frac{2n}{(n^2+4)(2n^2+3)}.
\tag{17}
\]

Evenness of `rho` and the periodic Fourier series for `q0` give the exact
periodic-convolution identity

\[
 \boxed{
 q_\varepsilon(x)=\int\rho(t)q_0(x-\varepsilon t)\,dt.
 }
\tag{18}
\]

Take `K=[1/5,2/5]`, which contains both certified roots.  If
`0<epsilon<1/10`, then for `x in K` and `t in supp(rho)`,
`x-epsilon*t in [1/10,1/2]`.  Formula (2) is analytic on that larger compact
interval.  Differentiating (18) under the integral and applying the mean-value
theorem gives, for `0<=j<=4`,

\[
 \sup_K|q_\varepsilon^{(j)}-q_0^{(j)}|
 \le
 \varepsilon\left(\int|t|\rho(t)dt\right)
 \sup_{[1/10,1/2]}|q_0^{(j+1)}|.
\tag{19}
\]

Thus `q_epsilon -> q0` in `C4(K)`.  This is deliberately local: the compact
set `K` and its enlarged argument interval are separated from the layer center,
where the point-layer profile does not carry a global `C4` bound.  B225's
separate global `C1` convergence gives

\[
 M_\varepsilon=|\operatorname{mean}(f'q_\varepsilon)|\longrightarrow M>0.
\tag{20}
\]

The normalized primitives and their local derivatives therefore converge.
Parity retains the exact phases `theta0=+-pi/4`.  The strict endpoint signs
and nonzero derivatives in Section 3 persist, giving unique continued zeros
`x_(+,epsilon)` and `x_(-,epsilon)` with `x_(±,epsilon)->x_±`.

Finally, (12)--(13) express `r4` as a continuous rational function of
`M_epsilon`, the local `C4` jet of `q_epsilon`, the fixed shear jet, and the
nonzero denominator `theta_epsilon'`.  Hence

\[
 r_{4,\varepsilon}(x_{\pm,\varepsilon})
 \longrightarrow r_{4,0}(x_\pm)>0.
\tag{21}
\]

For each fixed admissible `rho`, there is therefore an
`epsilon0(rho)>0` such that both finite-width resonances are positive whenever
`0<epsilon<epsilon0(rho)`.

## Result and truth boundary

For B226's displayed local `Q3/H4` rescue equation:

1. both point-layer stress-zero phase roots are simple and rationally enclosed;
2. `r4` is rigorously positive at both roots for `B=1`, hence for every `B>0`;
3. for each fixed B218 layer profile, both signs persist for all sufficiently
   narrow positive widths;
4. no uniform numerical width threshold over the whole profile class is given;
5. by B226, the forced logarithm excludes `X` only for `s>=5/2`.

No conclusion is made about `3/2<s<5/2`, other generated shell equations,
simultaneous larger systems, stationary roots, continuation, global
regularity, a Clay problem, or literature novelty.
