# B234 draft: an explicit periodic heat layer and its adjoint boundary

## Status and scope

**EXACT ANALYTIC PROFILE IDENTITIES PLUS BINARY64 ADJOINT
RECONNAISSANCE.** B234 replaces the unspecified finite-width bump at the B233
gate by one explicit periodic heat-kernel smoothing. The heat profile is real,
odd, periodic, and entire. Its winding sign at the rational heat time
`t=1/100` follows from an elementary strict inequality, and its Fourier tails
admit explicit Gaussian and analytic-strip majorants.

The computed Feshbach matrices are stable under doubling the vertical sample
grid but do not converge monotonically under the tested rectangular cutoff
enlargement. The co-varied rectangles show an alternating near-null pattern.
The three odd cutoffs from `(5,32)` onward have decreasing smallest singular
values, which is a kernel hint, not a kernel theorem.

The heat layer is not the compactly supported B218 layer. The phase-root and
`r4` values below are binary64 observations, not directed enclosures. B234
does not decide the full adjoint kernel, pair a kernel with the external
source, close the planar equations, construct a stationary root, control a
trajectory, prove Navier--Stokes regularity, or solve the Clay problem.

## 1. Explicit periodic heat profile

Use B225's centered coordinate and put

\[
 f'(x)=\sin x-2\sin2x,
 \qquad
 a_n=\frac{2n}{(n^2+4)(2n^2+3)}.
\tag{1}
\]

For `t>0`, define

\[
 q_t(x)=\sum_{n\ge1}a_ne^{-tn^2}\sin(nx).
\tag{2}
\]

The Gaussian factor makes (2) entire and permits termwise differentiation of
every order. It is real and odd on the real axis. Fourier orthogonality gives

\[
 \langle f'q_t\rangle
 =\frac{e^{-t}}{25}-\frac{e^{-4t}}{22}=-M_t,
 \qquad
 M_t=\frac{e^{-4t}}{22}-\frac{e^{-t}}{25}.
\tag{3}
\]

Thus `M_t>0` exactly when

\[
 e^{3t}<\frac{25}{22}.
\tag{4}
\]

At `t=1/100`, the elementary inequality `e^x<1/(1-x)` for `0<x<1`
gives

\[
 e^{3/100}<\frac{100}{97}<\frac{25}{22}.
\tag{5}
\]

Consequently the phase

\[
 \phi_t(0)=0,
 \qquad
 \phi_t'=\frac{f'q_t}{M_t}
\tag{6}
\]

has exact mean winding `-1`. For

\[
 I_k(x)=
 \begin{cases}
 x,&k=0,\\
 \sin(kx)/k,&k\ne0,
 \end{cases}
\tag{7}
\]

termwise integration of the sine products yields the exact primitive

\[
 \phi_t(x)=\frac1{M_t}\sum_{n\ge1}a_ne^{-tn^2}
 \left[
 \frac12\bigl(I_{n-1}-I_{n+1}\bigr)
 -\bigl(I_{n-2}-I_{n+2}\bigr)
 \right](x).
\tag{8}
\]

The oddness of `q_t` and `f'` makes `phi_t` odd up to its winding, and retains
the two exact stress phases `theta0=+pi/4` and `theta0=-pi/4` under the same
reflection used in B233.

## 2. Analytic tail majorants

Since `0<a_n<=n^-3`, for every strip width `rho>0` define the finite number

\[
 Q_\rho=\sum_{n\ge1}a_ne^{-tn^2+n\rho},
 \qquad
 F_\rho=\cosh\rho+2\cosh(2\rho),
 \qquad
 C_\rho=\frac{\rho F_\rho Q_\rho}{M_t}.
\tag{9}
\]

On `|Im z|<=rho`, `|q_t(z)|<=Q_rho`. Moving vertically from the real
axis in (6) gives

\[
 |\operatorname{Im}\phi_t(z)|\le C_\rho.
\tag{10}
\]

At the canonical scaling

\[
 \delta=\frac1{100},\quad \beta=\delta^4,
\tag{11}
\]

set

\[
 Q_1=\delta^2\sin(\pi/4+\phi_t),\qquad
 Q_2=\delta^3q_t,\qquad
 Q_3=-\delta^2\sin(\pi/4+\phi_t)
             (1-2\delta^2q_t^2).
\tag{12}
\]

Contour shifting therefore gives, for every integer `j`,

\[
 |\widehat Q_1(j)|
 \le \delta^2\cosh(C_\rho)e^{-\rho|j|},
\tag{13}
\]

\[
 |\widehat Q_2(j)|
 \le \delta^3Q_\rho e^{-\rho|j|},
\tag{14}
\]

and

\[
 |\widehat Q_3(j)|
 \le \delta^2\cosh(C_\rho)
       (1+2\delta^2Q_\rho^2)e^{-\rho|j|}.
\tag{15}
\]

For any fixed Sobolev weight, (13)--(15) reduce the omitted coefficient tail
to the explicit convergent scalar series

\[
 2C^2\sum_{j>J}(1+j^2)^s e^{-2\rho j}.
\tag{16}
\]

This is the raw material for a directed residual proof. B234 does not yet
evaluate (16) with outward arithmetic or combine it with the B233 Feshbach
defect inequality.

## 3. Why this is not the B218 compact layer

For a B218 layer supported in `|u|<1` at width `epsilon=1/10`, its first
multiplier obeys

\[
 m_\varepsilon(1)
 =\int\rho(u)\cos(\varepsilon u)\,du
 \ge1-\frac{\varepsilon^2}{2}=\frac{199}{200}.
\tag{17}
\]

The heat multiplier instead satisfies

\[
 e^{-1/100}<\frac{100}{101}<\frac{199}{200}.
\tag{18}
\]

Hence the explicit heat layer cannot be an exact member of the compact B218
class at that width. B227's compact-layer persistence theorem cannot be
silently applied. The heat construction is a widened analytic profile family;
returning to B218 would require a separate approximation-and-persistence
argument for the full adjoint certificate.

## 4. Binary64 phase observations

Using 96 terms in (2) at `t=1/100` gives

```text
M_t                         0.0040702538842297825
plus phase root             0.2176118123635467
minus phase root            0.3253816275790896
plus r4 at B=1              0.0016346355606895234
minus r4 at B=1             0.00019714623598335
```

Both displayed `r4` values are positive in binary64. Unlike B227's point-layer
numbers, they are not rational interval enclosures and carry no proof status.

## 5. Signed Feshbach reconnaissance

The scout assembles B233's exact signed matrix formula on full complex
mean-zero rectangles, extracts the same eight low modes, and computes

\[
 F_N=L_{PP}-L_{PQ}L_{QQ}^{-1}L_{QP}.
\tag{19}
\]

Doubling the vertical sampling grid from 2048 to 4096 changes the three
initial Feshbach matrices by at most `1.20e-13` relatively. Reality,
reflection, and transport skew-adjoint defects are at binary64 roundoff. The
cutoff ladder at vertical grid 4096 is:

| `(Ny,Nz)` | dimension | `sigma_min(F_N)` | aggregate boundary | near-null boundary |
|---:|---:|---:|---:|---:|
| `(3,16)` | 230 | `3.885206742e-10` | `0.329056` | `0.485791` |
| `(4,24)` | 440 | `6.189583189e-8` | `0.237196` | `0.101369` |
| `(5,32)` | 714 | `4.993887366e-9` | `0.0298139` | `0.105917` |
| `(6,40)` | 1052 | `8.985714081e-8` | `0.117953` | `0.0413906` |
| `(7,48)` | 1454 | `2.697385284e-9` | `0.0267555` | `0.0270417` |
| `(8,56)` | 1920 | `5.283679369e-8` | `0.0439962` | `0.00258319` |
| `(9,64)` | 2450 | `1.226220935e-9` | `0.00882878` | `0.00926405` |

The interior high-block solve residual remains below `1e-12`, but that does
not control the exterior equation. Consecutive Feshbach changes remain of
order one or larger, reaching about `67.3`, `37.9`, and `27.0` on three odd
entries. The direct nonzero-margin gate therefore fails.

The odd cutoffs from `(5,32)` onward decrease

\[
 4.99\mathbin\cdot10^{-9},\quad
 2.70\mathbin\cdot10^{-9},\quad
 1.23\mathbin\cdot10^{-9},
\tag{20}
\]

while the boundary energy of the corresponding near-null response falls from
`10.6%` to `2.70%` to `0.926%`. The aggregate eight-column response is reported
separately and is not used as a near-kernel statistic. The earlier odd cutoff
`(3,16)` has the still smaller singular value `3.89e-10`, so the complete odd
subsequence is not decreasing. The tested ladders also change `Ny` and `Nz`
together and therefore do not isolate horizontal parity. The late near-null
pattern is consistent with an approximate kernel, but it can also be a
rectangular-truncation artifact. Neither boundary fraction is the exterior
equation residual, and neither interpretation is proved by B234.

## 6. Next falsifiable gate

B235 must first run fixed-`Nz` and fixed-`Ny` sweeps, extract the
smallest-singular-vector response, split it by exact reflection symmetry, and
evaluate the full exterior residual rather than only the interior solve. The
B233 inequality then supplies the hard test:

\[
 \sigma_{\min}(F_N)
 >\frac{\|K\|\,\|K-BY_N\|}{\beta(3/2)}.
\tag{21}
\]

If the directed inequality closes, the full adjoint is invertible. If a
normalized sequence instead has a rigorously vanishing full residual, compact
resolvent may support a kernel proof after the needed compactness and domain
bounds are supplied. Until one of those mutually exclusive gates is closed,
the B234 pattern is reconnaissance only.
