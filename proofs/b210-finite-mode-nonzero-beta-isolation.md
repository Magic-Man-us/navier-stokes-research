# B210: fixed-finite-mode nonzero-beta isolation and frequency escape

## Result

On the standard cubic `2pi`-periodic torus let

$$
L=-\Delta,
\qquad
N(v)=P(v\times\operatorname{curl}v),
\qquad
\lambda(v)=\frac{(v,Lv)}{(v,v)},
$$

and

$$
F(v,\beta)=N(v)-\beta(L-\lambda(v))v. \tag{1}
$$

All fields below are real, mean zero, and divergence free. Put

$$
v_0=(\cos z+\cos 2z)e_1.
$$

Fix `s>3/2` and

$$
X=H^{s+2}_{\sigma,0}(\mathbb T^3).
$$

Let `K` be any fixed finite Hermitian subset of
`Z^3 without {0}` containing `supp(v0)`. There exists a number
`delta(s,K)>0` such that

$$
\begin{gathered}
\operatorname{supp}v\subset K,\qquad (v,v)>0,\qquad F(v,\beta)=0,\\
\|v-v_0\|_X+|\beta|<\delta(s,K)
\end{gathered}
\quad\Longrightarrow\quad
\boxed{\beta=0}. \tag{2}
$$

Consequently, if finite-support roots `(v_n,beta_n)` obey

$$
(v_n,\beta_n)\longrightarrow(v_0,0)\quad\hbox{in }X\times\mathbb R,
\qquad \beta_n\ne0,
$$

then their maximal active Stokes shell escapes:

$$
\mu_{\max}(v_n)
=\max\{|k|^2:\widehat v_n(k)\ne0\}
\longrightarrow\infty. \tag{3}
$$

The radius in (2) may depend on `s` and `K`. Equation (3) says only that
some active frequency escapes; it gives no lower bound on the Fourier mass
at that frequency.

## 1. The full finite-mode equation

Write `v_k` for the raw Fourier coefficients of a field supported in `K`.
The physical Parseval factor is common to the following two quadratic
moments, so it cancels from their quotient. Set

$$
H=\sum_{k\in K}|v_k|^2,
\qquad
D=\sum_{k\in K}|k|^2|v_k|^2,
\qquad
\lambda=\frac DH. \tag{4}
$$

Let

$$
J=K\cup(K+K),
\qquad
K+K=\{p+q:p,q\in K\}. \tag{5}
$$

The convolution defining `N(v)` is supported in `K+K`. Clearing the
denominator `H` in (1) gives the finite system

$$
H N_k-\beta(H|k|^2-D)v_k=0,
\qquad k\in K, \tag{6}
$$

and

$$
H N_k=0,
\qquad k\in(K+K)\setminus K,\quad k\ne0. \tag{7}
$$

Outputs in (7) are essential: omitting them would replace the full equation
by a Galerkin projection.

There is no missing equation at zero. The vector identity

$$
v\times\operatorname{curl}v
=\nabla\frac{|v|^2}{2}-(v\cdot\nabla)v
$$

and incompressibility give

$$
\widehat N(0)
=-\frac1{|\mathbb T^3|}\int_{\mathbb T^3}(v\cdot\nabla)v
=-\frac1{|\mathbb T^3|}\int_{\mathbb T^3}\operatorname{div}(v\otimes v)=0. \tag{8}
$$

For `k` outside `J=K union (K+K)`, both `N_k` and `v_k` vanish. Hence, when `H>0`,
(6)--(8) are equivalent to the full, untruncated equation `F(v,beta)=0`.

For the exact base support

$$
K_0=\{(0,0,-2),(0,0,-1),(0,0,1),(0,0,2)\},
$$

one has

$$
J_0=\{(0,0,j):-4\le j\le4\}. \tag{9}
$$

Thus `|K0|=4`, `|J0|=9`, the absent nonzero outputs are the four modes
with third coordinate `-4,-3,3,4`, and zero has exactly four ordered
decompositions `p+q=0` inside $K_0\times K_0$.

## 2. Real polynomial coordinates

Choose one representative `k` from every Hermitian pair `{k,-k}`. Use the
real and imaginary parts of the three components of `v_k` as coordinates,
then set

$$
v_{-k}=\overline{v_k}. \tag{10}
$$

The two equations

$$
\operatorname{Re}(k\cdot v_k)=0,
\qquad
\operatorname{Im}(k\cdot v_k)=0 \tag{11}
$$

are real linear polynomial equations. For nonzero integer `k`,

$$
P_k=I-\frac{k\otimes k}{|k|^2} \tag{12}
$$

has rational coefficients. Multiplying an output equation by `|k|^2`
clears its only Leray denominator.

The degree ledger is exact:

- the divergence equations have degree one;
- `H`, `D`, and every `N_k` have velocity degree two;
- `H N_k` has degree four;
- `beta (H|k|^2-D)v_k` has total degree four.

Thus (6), (7), and (11), after splitting real and imaginary parts, define a
real algebraic variety in finitely many real coordinates, including `beta`.
Translation by `(v0,0)` preserves polynomiality.

For `K0`, the two positive representatives give 12 real velocity
coordinates and 13 coordinates after adjoining `beta`. There are four real
divergence equations and 24 real component equations from the four
nonzero Hermitian output pairs in `J0`, for 28 equations in this deliberately
redundant real system.

## 3. Curve selection closes fixed `K`

Assume (2) is false for a fixed pair `(s,K)`. Then there are roots

$$
(v_n,\beta_n)\longrightarrow(v_0,0),
\qquad H(v_n)>0,
\qquad \beta_n\ne0. \tag{13}
$$

At least one sign occurs infinitely often. Pass to a subsequence and choose
`epsilon_sign` in `{+1,-1}` so that

$$
\epsilon_{\rm sign}\beta_n>0. \tag{14}
$$

In coordinates centered at `(v0,0)`, let `V` be the real algebraic variety
from Section 2 and let

$$
U=\{(w,\beta):H(v_0+w)>0,
\ \epsilon_{\rm sign}\beta>0\}. \tag{15}
$$

This is an open set defined by two strict polynomial inequalities, and (13)
puts the origin in the closure of `U intersect V`.

Milnor's real curve-selection lemma applies exactly in this form: if `V` is
real algebraic, `U` is defined by finitely many strict polynomial
inequalities, and the origin lies in the closure of `U intersect V`, then
there is a real-analytic curve

$$
p:[0,\varepsilon)\longrightarrow\mathbb R^m,
\qquad p(0)=0,
\qquad p(t)\in U\cap V\quad(t>0). \tag{16}
$$

The cited source is John Milnor, *Singular Points of Complex
Hypersurfaces*, Section 3, Lemma 3.1,
[DOI 10.1515/9781400881819-004](https://doi.org/10.1515/9781400881819-004).

Reconstruct `(v(t),beta(t))` from (16). Its coordinate power series extends
to a two-sided interval around zero. Every defining polynomial evaluated on
that extension is real analytic and vanishes for `t>0`; the real-analytic
identity theorem therefore extends every equality across zero. By
continuity, `H(v(t))>0` on a smaller two-sided interval.

Because only finitely many Fourier coordinates are present, coordinatewise
real analyticity is Banach-norm real analyticity in `X`. We have therefore
constructed a two-sided Banach-analytic branch through `(v0,0)` satisfying
the full equation (1). The sealed B209 theorem forces

$$
\beta(t)\equiv0 \tag{17}
$$

near zero. This contradicts
`epsilon_sign beta(t)>0` for positive `t`. The contradiction proves (2).

## 4. Frequency escape

Suppose (3) fails. Because every `mu_max(v_n)` is a nonnegative integer,
there are an integer `M` and an infinite subsequence with

$$
\mu_{\max}(v_n)\le M. \tag{18}
$$

Enlarge `M` if needed so that the finite Hermitian lattice ball

$$
K_M=\{k\in\mathbb Z^3\setminus\{0\}:|k|^2\le M\} \tag{19}
$$

contains `supp(v0)`. Every field in the subsequence is supported in this one
fixed `K_M`. Its convergence to `(v0,0)` eventually puts it inside the
fixed-`K_M` neighborhood (2), which forces `beta_n=0`. This contradicts the
hypothesis `beta_n!=0` and proves (3).

## 5. Dependency and truth boundary

The load-bearing analytic-branch input is the sealed B209 packet at commit
`0df178a`, tag `breakthrough-209-analytic-shear-branch-rigidity`, verdict
`EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY`. B210 verifies every B209
artifact byte and invokes its canonical verifier before building.

This packet proves a `K`-dependent local exclusion of nonzero `beta` and the
qualitative frequency-escape corollary only. It does not prove a radius
uniform in `K`, a lower bound on escaping Fourier mass, exclusion of an
infinite-support or smooth flat branch, a trajectory/history statement,
continuation, global regularity, the Clay problem, or literature novelty.
