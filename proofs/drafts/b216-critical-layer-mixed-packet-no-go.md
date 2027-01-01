# B216 draft: critical-layer mixed-packet no-go

## Status and scope

**SCOPED ANSATZ NO-GO.**  This note rules out one proposed obstruction to a
quartic stationary-root estimate.  It treats smoothed, one-scale weak
Rayleigh packets in a single streamwise-nonzero horizontal block, the pure
off-null and tangent-null stress channels described below, direct sums over
distinct horizontal conjugate pairs, and the addition of the exact B208
kernel.  On that class, the
compensated stress is smaller than the square of the linearized residual by
the factor

\[
 \varepsilon^{2s-3}\longrightarrow0,
 \qquad s>\frac32.
\]

The note does **not** decompose an arbitrary field into packets of this form
and does not prove a global square estimate.  In particular, it does not
exclude a multiblock streamwise-zero Hamiltonian chain whose convolutions
return to the stress-carrying block.  It is not a quartic theorem and it is
not a stationary-root construction.

## 1. Setting and exact block identities

Put

\[
 f(z)=\cos z+\cos2z,
 \qquad
 v_0=f(z)e_1,
 \qquad
 A=DN(v_0),
\]

\[
 g_0=\frac32(\cos2z-\cos z)e_1.
\]

Fix `s>3/2` and use

\[
 X=H^{s+2}_{\sigma,0}(\mathbb T^3),
 \qquad
 Y=H^s_{\sigma,0}(\mathbb T^3).
\]

For one horizontal block `(xi,eta)` with `xi!=0`, set

\[
 \kappa=(\xi^2+\eta^2)^{1/2},
 \quad
 e_\parallel=\frac1\kappa(\xi,\eta,0),
 \quad
 e_\perp=\frac1\kappa(-\eta,\xi,0),
\]

and write a solenoidal coefficient as

\[
 u=\frac{i}{\kappa}w'e_\parallel+t e_\perp+w e_3.
 \tag{1}
\]

The two exact identities used below are

\[
 (Au)_\perp=-i\xi f t+\frac\eta\kappa f'w,
 \tag{2}
\]

and

\[
 (\operatorname{curl}Au)_\perp
 =\frac\xi\kappa R_\kappa w,
 \qquad
 R_\kappa w=f(w''-\kappa^2w)-f''w.
 \tag{3}
\]

For the real conjugate pair, the stress block is, up to one fixed positive
Parseval constant,

\[
 \mathcal Q_{\xi,\eta}(u)
 =-2c_T\int g_0'
 \left(
 \frac\xi{\kappa^2}J+\frac\eta\kappa Z
 \right)dz,
 \tag{4}
\]

where

\[
 J=\operatorname{Im}(w'\overline w),
 \qquad
 Z=\operatorname{Re}(w\overline t).
\]

The simple critical roots of `f` are `z=+-pi/3`.  At `z=pi/3`,

\[
 f'=-\frac{3\sqrt3}{2},
 \qquad
 f''=\frac32,
 \qquad
 g_0'=-\frac{3\sqrt3}{4}.
 \tag{5}
\]

At the double root `z=pi`, with `q=z-pi`,

\[
 f=-\frac32q^2+O(q^4),
 \qquad
 f'=-3q+O(q^3),
 \qquad
 g_0'=-\frac{15}{2}q+O(q^3).
 \tag{6}
\]

Thus, if `m` is the order of the zero of `f`, then `m=1` at a simple
root, `m=2` at the double root, and `g0'` vanishes to order `m-1`.

## 2. Transverse-null weak packet

The most favorable mixed packet first kills (2) exactly.  Take `xi=1`,
`eta!=0`, and hence `|eta|/kappa` uniformly separated from zero once
`|eta|>=1`.  Impose

\[
 w_0=i\frac{\kappa}{\eta}\frac f{f'}t_0.
 \tag{7}
\]

Then `(Au_0)_perp=0`.  The weakest local Rayleigh branches compatible with
(7) have the following forms, modulo nonzero real constants and smoother
terms:

\[
 \begin{array}{c|c|c}
 \text{root} & w_0 & t_0\\ \hline
 m=1 &
 i\left(1+\dfrac{f''(z_*)}{f'(z_*)}q\log|q|\right)
 & q^{-1}\\[2mm]
 m=2 & i q^{-1} & q^{-2}.
 \end{array}
 \tag{8}
\]

The factor `i` records the exact phase quadrature in (7).  It is
load-bearing: it makes both `J` and `Z` vanish on the unperturbed packet.

Smooth the singular transmission across `|q| less than or comparable to
epsilon`, with `0<epsilon<=epsilon0<1`, using one fixed rescaled bridge.
Continue the weak solution outside
that chart.  The scaling below grants the packet the favorable possibility
that this continuation creates no larger outer residual.  A fixed outer
cutoff can only add an extra residual and therefore cannot improve the
counterexample attempt.

Define

\[
 M=\max\{\kappa,\varepsilon^{-1}\}.
 \tag{9}
\]

At the inner edge, both rows of (8) have the same normalized amplitude
ledger:

\[
 |t_0|\asymp T,
 \qquad
 |w_0|\asymp\varepsilon T.
 \tag{10}
\]

The toroidal component dominates the `X` norm, so

\[
 \|u_0\|_X
 \asymp M^{s+2}T\varepsilon^{1/2}.
\]

The normalization `||u0||_X=1` therefore fixes

\[
 T=M^{-s-2}\varepsilon^{-1/2}.
 \tag{11}
\]

The nondegenerate rescaled bridge in (8) leaves a Rayleigh transmission
defect of physical amplitude `epsilon*T` on a set of width `epsilon`.
Using (3), and the equivalence between an `H^s` norm of a solenoidal
nonzero-horizontal block and the `H^(s-1)` norm of its curl, gives

\[
 \begin{aligned}
 D_0:=\|Au_0\|_Y
 &\asymp
 \frac1\kappa M^{s-1}
 (\varepsilon T)\varepsilon^{1/2}\\
 &=\boxed{\frac{\varepsilon}{\kappa M^3}}.
 \end{aligned}
 \tag{12}
\]

Consequently,

\[
 D_0\asymp
 \begin{cases}
 \varepsilon^4/\kappa,&\kappa\varepsilon\le1,\\
 \varepsilon/\kappa^4,&\kappa\varepsilon\ge1.
 \end{cases}
 \tag{13}
\]

Equation (12) is a scaling statement for the specified fixed-shape bridge,
not a closed-range theorem for every smoothing.  A global use of it would
require a transmission lemma showing that an arbitrary profile with the
same nonzero weak trace cannot beat this power.

## 3. Stress requires a phase-orthogonal defect

For `u0`, equation (7) and the constant phase of `w0` give

\[
 Z_0=0,
 \qquad
 J_0=0,
 \qquad
 \mathcal Q_{1,\eta}(u_0)=0.
 \tag{14}
\]

Add first a toroidal phase defect `t1` of `X` size `mu`, with physical
amplitude `mu*T`, chosen in phase with `w0`.  This is exactly the phase that
makes `Z` nonzero.  Choose a fixed asymmetric root-chart shape with nonzero
weighted stress moment; if that moment vanishes by parity, the packet is
strictly less dangerous than the upper bounds below.  Since `f` has order
`m`, its new transverse residual is

\[
 D_1\asymp
 \mu\varepsilon^m M^sT\varepsilon^{1/2}
 =\mu\varepsilon^m M^{-2}.
 \tag{15}
\]

Because `g0'` has order `m-1`, its cross stress with `w0` is

\[
 \begin{aligned}
 S&:=|\mathcal Q_{1,\eta}(u_0+u_1)|\\
 &\lesssim
 \mu(\varepsilon T)T
 \varepsilon^{m-1}\varepsilon\\
 &=\mu\varepsilon^mM^{-2s-4}.
 \end{aligned}
 \tag{16}
\]

Hence the stress-to-new-residual ratio is independent of the root order:

\[
 \boxed{S\lesssim M^{-2s-2}D_1.}
 \tag{17}
\]

The same quotient results from a poloidal phase defect.  Indeed, if its
vertical amplitude is `W1`, its transverse residual is of size

\[
 \varepsilon^{m-1}W_1M^s\varepsilon^{1/2},
\]

whereas its `Z` stress with `t0` is of size

\[
 T W_1\varepsilon^{m-1}\varepsilon.
\]

Their ratio is again `M^(-2s-2)` after (11).  The accompanying `J` cross
term has the same local product but carries the additional coefficient
`xi/kappa^2` from (4); it is no larger.  This is an individual-channel
statement.  The combined optimization below uses the pure toroidal off-null
representative from (15)--(17); it makes no assertion about an arbitrary
simultaneous superposition of off-null poloidal profiles.

### 3.1 Tangent-null Wronskian channel

A tangent perturbation to (7) has zero transverse residual and zero `Z`
stress, but it need not have zero phase-current stress.  Write

\[
 w_0=iW_0,
 \qquad
 t_0=CW_0,
 \qquad
 C=\frac{\eta}{\kappa\xi}\frac{f'}f,
 \tag{T1}
\]

with `W0` real.  A real tangent profile `V` is completed to the exact
transverse-null line by

\[
 w_T=V,
 \qquad
 t_T=-iCV.
 \tag{T2}
\]

Thus `(AuT)_perp=0`, and `Re(w*conjugate(t))=0` for the entire null-line
combination.  The phase current is instead the Wronskian

\[
 J(w_0+w_T)=W_0'V-V'W_0.
 \tag{T3}
\]

Take `V` to be one fixed real rescaled bridge of vertical amplitude `W1`,
supported where `epsilon/2<|q|<epsilon`.  This support condition makes (T2)
smooth across the root.  On the support,

\[
 |W_0|\lesssim\varepsilon T,
 \qquad
 |W_0'|\lesssim T,
 \qquad
 |V|\lesssim W_1,
 \qquad
 |V'|\lesssim\varepsilon^{-1}W_1,
\]

up to the harmless simple-root logarithm.  Consequently (T3) is at most
`T*W1`, and the `J` term in (4) has stress scale

\[
 S_T\lesssim
 \frac1{\kappa^2}T W_1\varepsilon^{m-1}\varepsilon
 =\frac1{\kappa^2}T W_1\varepsilon^m.
 \tag{T4}
\]

For this fixed nondegenerate bridge, rescaling `R_kappa V` gives physical
amplitude at least a constant times `epsilon^(m-2)*W1`.  More explicitly, put
`x=q/epsilon`, `lambda=kappa*epsilon`, and `V=W1*psi(x)`, where the fixed
nonzero smooth `psi` is supported in `1/2<|x|<1`.  Uniformly over all three
root charts and `0<epsilon<=epsilon0`, the leading rescaled
operators are

\[
 \mathcal L_{1,\lambda}\psi
 =a_1x(\psi''-\lambda^2\psi),
 \qquad
 \mathcal L_{2,\lambda}\psi
 =a_2\left[x^2(\psi''-\lambda^2\psi)-2\psi\right],
 \tag{T5a}
\]

where `a1,a2` are the nonzero leading root-chart coefficients.  There are
only three root charts, the bridge shape `psi` is fixed, and the normalized
Taylor remainders extend continuously to `epsilon=0`.  Thus the chart,
smoothing-shape, and `epsilon` data lie in a compact family.  On the fixed
annulus the displayed operators are regular second-order ODEs.  Neither can
annihilate a nonzero compactly supported `psi`.  Their norms depend
continuously on bounded `lambda` and grow like `lambda^2` as `lambda` tends
to infinity.  After reducing `epsilon0` to absorb the uniform Taylor
remainders, this gives one positive lower constant for every root chart,
`epsilon`, and `kappa` in the stated ansatz.  The curl identity (3) gives

\[
 D_T:=\|Au_T\|_Y
 \gtrsim
 \frac1\kappa M^{s-1}
 \varepsilon^{m-3/2}W_1.
 \tag{T5}
\]

Combining (11), (T4), and (T5) yields

\[
 \frac{S_T}{D_T}
 \lesssim
 \frac{\varepsilon}{\kappa M^{2s+1}}
 \le M^{-2s-2}.
 \tag{T6}
\]

The last inequality is exact in both regimes: if `M=epsilon^(-1)`, then
`epsilon*M/kappa=1/kappa<=1`; if `M=kappa`, then
`epsilon*M/kappa=epsilon<=1`.  Thus the tangent Wronskian channel is no more
dangerous than the transverse channel in (17).

For the pure toroidal off-null defect used in (15)--(17), `w1=0` and its
phase is imaginary.  Hence its cross stress with the real tangent profile is
also zero: there is no `J` contribution, and `Re(V*conjugate(t1))=0` in the
`Z` contribution.  The two linear stress channels may therefore be added.

The exact residual coordinates make the required orthogonality explicit.
The base and tangent packets both have zero transverse residual, while their
Rayleigh residuals are respectively imaginary and real.  The off-null
toroidal defect is detected by the transverse residual (2).  Hence, writing
`D1` for the off-null channel and `DT` for (T5), the block norm controls the
sum of these pressure-free residual coordinates:

\[
 \|A(u_0+u_1+u_T)\|_Y^2
 \ge c(D_0^2+D_1^2+D_T^2).
 \tag{18}
\]

## 4. Optimization and the trace-threshold exponent

Let

\[
 D=\|A(u_0+u_1+u_T)\|_Y.
\]

Put `Dstar=(D1^2+DT^2)^(1/2)`.  Equations (17) and (T6), together with
Cauchy--Schwarz over the two defect channels, give
`S less than or comparable to M^(-2s-2)*Dstar`.  If `Dstar` is smaller than
`D0`, this bound increases with `Dstar`; if it is larger, division by `D^2`
decreases.  The worst quotient therefore occurs at `Dstar` comparable to
`D0`.  Equations (12), (17), (T6), and (18) give

\[
 S\le C_sD_0M^{-2s-2}
 =C_s\frac{\varepsilon}{\kappa M^{2s+5}},
 \tag{19}
\]

and

\[
 \frac{S}{D^2}
 \le C_s\frac{M^{-2s-2}}{D_0}
 =C_s\frac{\kappa M^{1-2s}}{\varepsilon}.
 \tag{20}
\]

The two frequency regimes are explicit:

\[
 \begin{array}{c|c|c|c}
 &D_0&S_{\rm max}&S_{\rm max}/D_0^2\\ \hline
 \kappa\varepsilon\le1
 &\varepsilon^4/\kappa
 &\varepsilon^{2s+6}/\kappa
 &\kappa\varepsilon^{2s-2}\\[1mm]
 \kappa\varepsilon\ge1
 &\varepsilon/\kappa^4
 &\varepsilon\kappa^{-2s-6}
 &\kappa^{2-2s}/\varepsilon.
 \end{array}
 \tag{21}
\]

In the first row, `kappa<=epsilon^(-1)`; in the second,
`kappa>=epsilon^(-1)`.  Since `s>3/2`, both rows imply

\[
 \boxed{
 \frac{|\mathcal Q_{1,\eta}(u_0+u_1+u_T)|}
 {\|A(u_0+u_1+u_T)\|_Y^2}
 \le C_s\varepsilon^{2s-3}
 \longrightarrow0.
 }
 \tag{22}
\]

The power `2s-3` is positive exactly above the B213 trace threshold.  The
logarithm in the simple-root branch is lower order than every displayed
power and does not alter (21).

## 5. Direct sums and the exact kernel

For the B208 `Q_h` kernel,

\[
 h=H(y,z)e_1,
 \qquad
 Ah=0.
 \tag{23}
\]

Every such field has streamwise frequency `xi=0` and vertical component
`h3=0`.  If `u` has `xi!=0`, horizontal frequency selection in the explicit
polarization gives

\[
 \mathcal Q_2(h,u)=0.
 \tag{24}
\]

Thus adding an arbitrary exact-kernel component cannot amplify the stress
of the critical packets in Sections 2--4.

The real stress is a sum over conjugate horizontal pairs, while `A` is block
diagonal.  Let the packets occupy pairwise distinct horizontal conjugate
pairs `{+-(xi_j,eta_j)}`.  Horizontal frequency selection then makes every
cross polarization `Q2(ui,uj)` vanish, and Parseval makes their residuals
orthogonal.  Therefore

\[
 \sum_j|\mathcal Q_j|
 \le C_s\left(\sup_j\varepsilon_j^{2s-3}\right)
 \sum_j\|Au_j\|_Y^2.
 \tag{25}
\]

The same statement extends only to collections for which both cross stress
polarizations and residual inner products are separately verified to vanish.
It is not a claim for several arbitrary packets in the same horizontal
block.  This is the full extent of the summed-block conclusion.  It does not
control
stress created by a streamwise-zero kernel/poloidal pair, because both
members of that pair can occupy the same `xi=0` block.

## 6. Consequence for a normalized root ansatz

Let an exact root near `v0` be written

\[
 v=v_0+\tau(\alpha+\rho),
 \qquad
 \|\alpha\|_X+\|\rho\|_X\le C,
 \tag{26}
\]

where `alpha` is the horizontal-average part.  The normalized
nonhorizontal equation has the form

\[
 A\rho
 =\beta(L-\lambda(v))\rho
 -\tau B(\alpha,\rho)
 -\tau Q_hN(\rho).
 \tag{27}
\]

B214, using the B213 compensated-stress estimate, proves
`|beta|=O(tau^3)`.  The standard Sobolev products in `X` and `Y` therefore
give

\[
 \|A\rho\|_Y\le C_s\tau.
 \tag{28}
\]

The horizontal scalar equation is

\[
 \beta d(v)=\tau^2\mathcal Q(\rho),
 \qquad |d(v)|\ge\frac12
 \tag{29}
\]

after shrinking the neighborhood.  If the nonkernel part of `rho` is a
sum of the packets above over pairwise distinct horizontal conjugate pairs,
(22), (24), (25), and (28) give

\[
 \frac{|\beta|}{\tau^4}
 \le C_s\sup_j\varepsilon_j^{2s-3}.
 \tag{30}
\]

Thus a family of such packets whose critical widths tend to zero is
superquartic.  Even granting an exact nonlinear cancellation of their
remaining fundamental Rayleigh residual, they cannot saturate the B214
quartic gate.

## 7. Exact streamwise-zero identity

There is a separate exact identity for an `xi=0` kernel/poloidal mixture.
Let

\[
 S(y,z)=f(z)+\tau H(y,z),
 \qquad
 p=(0,p_2,p_3),
 \qquad
 \partial_yp_2+\partial_zp_3=0,
 \tag{31}
\]

and assume the `y` mean of `p3` is zero.  Define the moving-shear residual

\[
 E=p_2S_y+p_3S_z.
 \tag{32}
\]

Since the `y` average of `p3` is independent of `z`, the mean-zero
assumption makes it vanish identically.  Periodic integration by parts then
gives

\[
 \begin{aligned}
 \int g_0E
 &=\tau\int g_0(p_2H_y+p_3H_z)\\
 &=-\tau\int g_0'Hp_3.
 \end{aligned}
\]

Therefore

\[
 \boxed{
 \tau\int g_0'Hp_3=-\int g_0E.
 }
 \tag{33}
\]

In particular, every exact moving-streamwise-shear kernel `E=0` has zero
compensated cross stress, even if its level-set topology is complicated.
Any stress-bearing perturbation must leave a moving-shear residual.

For one real Fourier pair `+-eta`, the range source from a real horizontal
transverse shear is

\[
 B(\alpha,h)=-G\partial_yH\,e_1.
 \tag{34}
\]

It is in phase quadrature with `H`.  The correction obtained by dividing
(34) by `f'` therefore has zero cross stress.  A phase-aligned poloidal
component carries stress but leaves `-f'p3 e1` in the fundamental block.
The quadratic interaction of one real pair has only frequencies `0` and
`+-2eta`, so it cannot cancel that fundamental residual.

The local power ledger makes this failure quantitative.  Choose a fixed
smooth rescaled cutoff profile; the following are fixed-shape scaling
statements, not uniform estimates over all possible streamwise-zero
profiles.  At a simple zero of `f'` where `g0'` is nonzero, a fixed-`eta`,
`X`-size `mu` poloidal packet of width `epsilon` has

\[
 \|Ap\|_Y\asymp\mu\varepsilon^4,
 \qquad
 |\mathcal Q_2(h,p)|
 \asymp\mu\varepsilon^{s+7/2}
 \tag{35}
\]

when `h` is a smooth unit-size kernel field nonzero at the layer.  Balancing
the fundamental residual only with the beta term would require

\[
 \varepsilon^4
 \lesssim\tau^2\varepsilon^{s+7/2},
 \qquad\hbox{or}\qquad
 \tau^2\gtrsim\varepsilon^{1/2-s},
 \tag{36}
\]

which is impossible as `epsilon` tends to zero and `s>3/2`.

There is an earlier failure when the formal range source in (34) has a
nonzero trace at a zero of `f'`.  For a fixed-shape smoothing of the quotient
`G partial_y H/f'` on width `epsilon`, the `H^s` normalized transmission
error has size

\[
 \varepsilon^{1/2-s},
 \tag{37}
\]

which diverges.  This does not assert a uniform lower bound over arbitrary
smoothing families.  If the numerator is divisible by every simple root
instead, the exact range-compatible correction is smooth and its cross
stress is zero by periodic `y` integration.

## 8. What remains open

Equations (22) and (30) rule out the canonical simple- and double-layer
mixed packet as an obstruction to quartic control.  Equations (33)--(37)
also rule out the one-pair streamwise-zero variant.

They do not prove a global estimate of the form

\[
 |\mathcal Q(\rho)|\le C_s\|A\rho\|_Y^2.
\]

A multiblock `xi=0` configuration can use a convolution
`eta_1+eta_2=eta_3` to return a nonlinear source to a stress-carrying
fundamental block.  Such a construction must simultaneously solve:

1. the fundamental `e1` moving-shear transmission equation;
2. every generated zero and higher `y` harmonic;
3. the `yz` vorticity equation for the poloidal component;
4. the scalar horizontal equation with a nonzero mean stress.

No calculation above proves that this chain is impossible, and no such
chain is constructed here.  This multiblock Hamiltonian problem is the
remaining falsifiable gate.

## Truth boundary

- The result is a critical-layer ansatz no-go with explicit Sobolev powers.
- It is not a theorem about every element of `Q_hX`.
- It does not prove a quartic stationary-root estimate.
- It does not construct or exclude all nonzero-beta stationary roots.
- It does not control a Navier--Stokes trajectory or prove regularity.
- It makes no Clay or literature-novelty claim.
