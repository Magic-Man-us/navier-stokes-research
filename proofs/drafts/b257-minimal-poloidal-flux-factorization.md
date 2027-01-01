# B257: a support-minimal poloidal factorization of the missing source

## 1. Setting

Use normalized Fourier coefficients on the `2pi`-periodic cube and retain the
B256 translated base

\[
 f(z)=-\cos z+\cos2z,
 \qquad
 D_0=-\Delta_{y,z}-\frac52,
 \qquad
 \beta=10^{-8}.
\]

B255 gives

\[
 \beta D_0f=\frac{3\beta}{2}(\cos z+\cos2z)e_1. \tag{1}
\]

At fixed `lambda=5/2`, B256 proves that a nonzero-`x` remainder can supply
(1) through its fully horizontal mean only if

\[
 -\partial_z\Pi_{x,y}(w_1w_3)
 =\frac{3\beta}{2}(\cos z+\cos2z). \tag{2}
\]

We construct such a field and enumerate its complete self-interaction. For
state-dependent `lambda(v)`, the complete B256 equation also contains
`-beta(lambda(v)-5/2)G`; that term is not constructed or cancelled here.

## 2. Wronskian reduction

For real periodic `a,b`, define

\[
 \psi=a(z)\cos x+b(z)\sin x,
 \qquad
 w=(\partial_z\psi,0,-\partial_x\psi). \tag{3}
\]

Then

\[
 w_1=a'\cos x+b'\sin x,
 \qquad
 w_3=a\sin x-b\cos x, \tag{4}
\]

so `div(w)=partial_x w_1+partial_z w_3=0`. Direct averaging yields

\[
 \Pi_x(w_1w_3)=\frac12(ab'-a'b). \tag{5}
\]

Thus (2) is a Wronskian-factorization problem. For example, a constant
nonzero `a` reduces it to one periodic antiderivative. The construction below
uses the same principle but removes four unnecessary signed modes.

## 3. Six-mode field

Put

\[
 A^2=\frac{27\beta}{16},
 \qquad
 A=\frac{3\sqrt3}{40000}>0, \tag{6}
\]

and

\[
 \psi=A\left[
 2\cos x-\frac13\cos(x+z)+\sin(x+z)
 +\frac29\sin(x+2z)
 \right]. \tag{7}
\]

Equivalently,

\[
 \psi=\sum_{m=0}^2\phi_m e^{i(x+mz)}
 +\sum_{m=0}^2\overline{\phi_m}e^{-i(x+mz)}, \tag{8}
\]

where

\[
 \phi_0=A,
 \qquad
 \phi_1=A\left(-\frac16-\frac i2\right),
 \qquad
 \phi_2=-\frac{iA}{9}. \tag{9}
\]

At `k_m=(1,0,m)`, (3) gives

\[
 \widehat w(k_m)=(im\phi_m,0,-i\phi_m), \tag{10}
\]

and the coefficient at `-k_m` is its complex conjugate. Hence `w` is real,
mean-zero, smooth, `y`-independent, and has `Pi_x w=0`. Moreover

\[
 k_m\mathbin\cdot\widehat w(k_m)
 =im\phi_m-im\phi_m=0, \tag{11}
\]

so it is divergence-free mode by mode.

## 4. Exact flux factorization

Let

\[
 F(z)=\Pi_{x,y}(w_1w_3). \tag{12}
\]

Only a positive horizontal mode and a negative horizontal mode can contribute.
At vertical frequency `d`, (10) gives

\[
 \widehat F(d)
 =-\sum_{m-n=d}(m+n)\phi_m\overline{\phi_n}. \tag{13}
\]

Substituting (9) and using (6),

\[
\begin{aligned}
 \widehat F(0)
 &=-2\left(|\phi_1|^2+2|\phi_2|^2\right)
   =-\frac{49\beta}{48},\\
 \widehat F(1)
 &=-\left(\phi_1\overline{\phi_0}
          +3\phi_2\overline{\phi_1}\right)
   =\frac{3i\beta}{4},\\
 \widehat F(2)
 &=-2\phi_2\overline{\phi_0}
   =\frac{3i\beta}{8}. \tag{14}
\end{aligned}
\]

Reality gives the conjugate negative coefficients, so

\[
 F(z)=-\frac{49\beta}{48}
 -\frac{3\beta}{2}\sin z
 -\frac{3\beta}{4}\sin2z. \tag{15}
\]

Differentiating proves

\[
 \boxed{
 -\partial_zF
 =\frac{3\beta}{2}(\cos z+\cos2z)
 =\beta D_0f.
 } \tag{16}
\]

The constant in (15) disappears in (16).

## 5. Complete quadratic convolution

For a Fourier mode `K`, compute

\[
 \widehat{N_{\rm raw}(w)}(K)
 =-i\sum_{p+q=K}
   (\widehat w(p)\mathbin\cdot q)\widehat w(q),
 \qquad
 \widehat N(K)=P_K\widehat{N_{\rm raw}}(K), \tag{17}
\]

where

\[
 P_Ka=a-\frac{K(K\mathbin\cdot a)}{|K|^2}. \tag{18}
\]

Exact rational convolution of the six modes gives the following complete
positive-representative table. Every entry is divided by `beta`; negative
representatives are the complex conjugates.

| `K` | `N_raw(K)/beta` | `N(K)/beta` |
|---|---|---|
| `(0,0,1)` | `(3/4,0,-13/8+3i/8)` | `(3/4,0,0)` |
| `(0,0,2)` | `(3/4,0,-3/4)` | `(3/4,0,0)` |
| `(2,0,1)` | `((-27+9i)/32,0,0)` | `((-27+9i)/160,0,(27-9i)/80)` |
| `(2,0,2)` | `(-3/4,0,0)` | `(-3/8,0,3/8)` |
| `(2,0,3)` | `((1+3i)/32,0,0)` | `((9+27i)/416,0,-(3+9i)/208)` |

At `(0,0,m)`, Leray removes the vertical component and preserves the first.
Consequently

\[
 \widehat N(0,0,\pm1)
 =\widehat N(0,0,\pm2)
 =\frac{3\beta}{4}e_1, \tag{19}
\]

which is exactly (1). The only collateral projected modes are

\[
 \{(2,0,1),(2,0,2),(2,0,3),
   (-2,0,-1),(-2,0,-2),(-2,0,-3)\}. \tag{20}
\]

The exact convolution also proves absence at `(0,0,0)`, `(2,0,0)`, and
`(2,0,4)`; no unlisted output survives.

## 6. Support minimality

Consider any finite real Fourier field with `Pi_x w=0`. Every supported mode
has `xi!=0`, so choose from each reality pair the unique representative with
`xi>0` and group those representatives by their horizontal wavevector. A
fully horizontal mean product pairs only a group with its conjugate reality
partner. Its vertical output frequencies therefore belong to within-group
differences of the represented vertical levels.

One positive representative has no nonzero within-group difference. With two
positive representatives, either they belong to different horizontal groups
and do not pair, or they belong to one group and yield at most one positive
difference magnitude. Producing both target magnitudes one and two therefore
requires at least three positive representatives. Reality requires their
three negative partners. Hence every finite real field producing both target
frequencies has at least six signed Fourier modes.

The field (7) has exactly those six modes, so the bound is attained. This is a
support-cardinality result only; it does not minimize a norm, energy,
collateral coefficient, or closure cost.

## 7. Exact bare-candidate obstruction

B208 proves that the smooth kernel of `DN(f e1)` contains no nonzero
streamwise Fourier block. For (7), this failure has a one-mode exact witness.
If `f_r` denotes the base coefficient at vertical frequency `r`, direct
linearization gives

\[
 \widehat{DN(f e_1)w}(1,0,m+r)
 =P_{(1,0,m+r)}
 \left[f_r\phi_m(m-r,0,-1)\right]. \tag{21}
\]

Choose `m=r=2`. Since `f_2=1/2`, this is the unique contribution at
`K=(1,0,4)`. Before Leray the coefficient of
`-(f e1.grad(w)+w.grad(f e1))` is `(0,0,iA/18)`. Therefore

\[
\begin{aligned}
 \widehat{DN(f e_1)w}(1,0,4)
 &=\frac{iA}{306}(-4,0,1)\\
 &=\frac{i\sqrt3}{4080000}(-4,0,1)\ne0. \tag{22}
\end{aligned}
\]

The self-interaction support (19)--(20) has no `xi=1` mode, and the bare field
`f e1+w` has no `(1,0,4)` coefficient. Hence
`beta(L-lambda)(f e1+w)` also vanishes there for every scalar `lambda`.
Equation (22) proves that the bare field `f e1+w` is not a stationary root.
It does not exclude cancellation by additional fields.

## 8. Boundary

The exact mean-source match (16) is therefore not a stationary-state
construction. The six collateral modes (20), the remaining `xi=+-1`
linearized equations, the planar equations, viscosity, and the
state-dependent spectral value all remain to be closed.

B257 proves the fixed-`lambda=5/2` source factorization and its support
minimum. It does not prove that a compensating field exists, solve the
state-dependent stationary system, construct a root, control a trajectory,
prove Navier--Stokes regularity, solve the Clay problem, or assert literature
novelty.
