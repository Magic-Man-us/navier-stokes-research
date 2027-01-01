# B195: periodic centered-transfer no-go on the B182 Gaussian family

## Result

Let $L=-\Delta$ on the physical torus

$$
\mathbb T^3=(\mathbb R/(2\pi\mathbb Z))^3,
$$

with the unnormalized physical integral pairing.  Put

$$
A=-(0,x^3z^2,x^3y^3z^2)e^{-|x|^2},\qquad W=\nabla\times A,
$$

and, for every real $\Lambda\ge 10^7$,

$$
A_\Lambda(x)=\Lambda^{-1/2}\sum_{m\in\mathbb Z^3}
A(\Lambda(x-x_0+2\pi m)),\qquad V_\Lambda=\nabla\times A_\Lambda.
$$

For a smooth divergence-free state define

$$
\begin{aligned}
E&=\tfrac12\langle u,Lu\rangle,&D&=\langle Lu,Lu\rangle,\\
Q_3&=\langle Lu,L^2u\rangle,&N&=P(u\times\operatorname{curl}u),\\
S&=\langle Lu,N\rangle,&T&=\langle L^2u,N\rangle,
\end{aligned}
$$

and

$$
x=\frac D{2E},\quad \beta=\frac{Q_3}{D},\quad
\mathcal V=\beta-x,\quad
\mathcal C=\frac{2T}{D}-\frac SE,\quad
R_{\rm flux}=\frac{\mathcal C}{\mathcal V}.
$$

For every viscosity $\nu>0$, set

$$
c_\theta=\frac{4\nu D(V_\Lambda)}{3S(V_\Lambda)},\qquad
u_{\Lambda,\nu}=c_\theta V_\Lambda.
$$

Then $S(V_\Lambda)>0$, $\mathcal V(V_\Lambda)>0$, and

$$
\frac{R_{\rm flux}(u_{\Lambda,\nu})}{\nu}
>
\frac{25871698395126722996}{1631989514019511665}
>15>2. \tag{1}
$$

Consequently, for every fixed finite $C_1\ge0$ and $0<\varepsilon<2$, the
pointwise inequality

$$
\mathcal C\le(2-\varepsilon)\nu\mathcal V+C_1E/\nu \tag{2}
$$

fails on every sufficiently concentrated member of this periodic family.

This is a static family theorem.  It does not put these states on a
Navier--Stokes trajectory and does not refute a trajectory-only or time-integrated
estimate.

## 1. Exact Euclidean polynomial data

Every differentiated field is a polynomial times $e^{-|x|^2}$.  Direct exact
polynomial arithmetic gives the following coefficient $\ell^1$ norms and total
degrees:

| field | coefficient $\ell^1$ | degree |
|---|---:|---:|
| $W$ | 19 | 9 |
| $\omega=\operatorname{curl}W$ | 146 | 10 |
| $LW$ | 1046 | 11 |
| $\operatorname{curl}LW$ | 8444 | 12 |
| $\nabla LW$ | 13412 | 12 |
| $L^2W$ | 61468 | 13 |
| $W\times\omega$ | 1660 | 19 |

The moment identity

$$
\frac{\int_{\mathbb R}t^{2n}e^{-at^2}\,dt}{\sqrt{\pi/a}}
=\frac{(2n-1)!!}{(2a)^n}
$$

then yields, with $A_2=(\pi/2)^{3/2}$ and
$A_3=(\pi/3)^{3/2}$,

$$
\begin{aligned}
E_0&=\frac{87129}{65536}A_2,&
D_0&=\frac{1316919}{32768}A_2,\\
Q_{3,0}&=\frac{24430743}{32768}A_2,&
S_0&=\frac{185}{7776}A_3,\\
T_0&=\frac{238}{243}A_3.&
\end{aligned} \tag{3}
$$

Two identities independently check the new moments:

$$
Q_{3,0}=\langle LW,L^2W\rangle=\|\operatorname{curl}LW\|_2^2,
$$

and, because $L^2W$ is divergence-free,

$$
T_0=\langle L^2W,P(W\times\omega)\rangle
=\langle L^2W,W\times\omega\rangle.
$$

The sign convention is load-bearing: $N=P(u\times\omega)$.  Replacing it by
$P((u\cdot\nabla)u)$ without its minus sign reverses $S,T$, and
$\mathcal C$.

## 2. Quadratic $Q_3$ image tail

Unfold the physical torus integral and fix one image index.  For
$h=n-m$, the normalized $Q_3$ sum is

$$
\sum_{h\in\mathbb Z^3}
\int_{\mathbb R^3}\operatorname{curl}LW(y)\cdot
\operatorname{curl}LW(y+2\pi\Lambda h)\,dy. \tag{4}
$$

The $h=0$ term is $Q_{3,0}$.  On the shell
$j=\lVert h\rVert_\infty\ge1$, $\pi>3$ gives the Gaussian penalty
$e^{-18\Lambda^2j^2}$, a polynomial shift bounded by $12\Lambda j$, and
at most $26j^2$ lattice points.

For even $n$, define

$$
M(n,a)=2^{n-1}\left(2^{n-1}
\left(1+3^n\frac{(n-1)!!}{(2a)^{n/2}}\right)+1\right).
$$

Using $e^{-X}\le40!/X^{40}$ and
$\sum_{j\ge1}j^{-p}\le p/(p-1)$, the relative tail is bounded by

$$
\epsilon_Q(\Lambda)=
\frac{26\,8444^2M(24,2)(12\Lambda)^{24}40!}
{(18\Lambda^2)^{40}(24430743/32768)}\frac{54}{53}. \tag{5}
$$

It decays as $\Lambda^{-56}$, and exact rational arithmetic gives

$$
\epsilon_Q(10^7)<10^{-100}.
$$

## 3. Full three-image $T$ tail

The cubic term cannot be bounded by periodizing the already-collapsed
$W\times\omega$.  Expand all three image sums.  Fix the $L^2W$ image and
write $p=n-m$, $q=\ell-m$.  The exact unfolding is

$$
\sum_{(p,q)\in\mathbb Z^3\times\mathbb Z^3}
\int_{\mathbb R^3}L^2W(y)\cdot
\bigl(W(y+2\pi\Lambda p)\times
\omega(y+2\pi\Lambda q)\bigr)\,dy. \tag{6}
$$

For $j=\max(\lVert p\rVert_\infty,\lVert q\rVert_\infty)$, centering at
the average of the three packet centers gives

$$
|y|^2+|y+a|^2+|y+b|^2
=3|z|^2+\frac{|a|^2+|b|^2+|a-b|^2}{3}.
$$

Thus the nonzero shell has penalty $e^{-12\Lambda^2j^2}$, polynomial
shift $24\Lambda j$, and at most $729j^6$ index pairs.  The coefficient
contraction is at most $61468\cdot19\cdot146$; summing all products already
dominates the Levi-Civita contraction, so no extra factor six is needed.
Consequently

$$
\epsilon_T(\Lambda)=
\frac{729(61468)(19)(146)M(32,3)(24\Lambda)^{32}40!}
{(12\Lambda^2)^{40}(238/243)}\frac{42}{41}. \tag{7}
$$

It decays as $\Lambda^{-48}$, and

$$
\epsilon_T(10^7)<10^{-100}.
$$

The B182 quadratic and cubic arguments, replayed with their conservative
majorants, give the same $10^{-100}$ bound for $E,D,S$.  Therefore, for
every $\Lambda\ge10^7$, all five scaled moments $E,D,S,Q_3,T$ lie strictly
between $99/100$ and $101/100$ of the corresponding Euclidean main term.
Their scaling powers are

$$
E:\Lambda^0,\quad D:\Lambda^2,\quad S:\Lambda^{3/2},
\quad Q_3:\Lambda^4,\quad T:\Lambda^{7/2}. \tag{8}
$$

## 4. Sign-preserving centered interval

Write the rational coefficients in (3) as $e,d,q,s,t$, and let
$l=99/100$, $h=101/100$.  Define

$$
\begin{aligned}
A_-&=2(le)(lt)-(hd)(hs)
=\frac{1339474512883}{849346560000}>0,\\
B_-&=2(le)(lq)-(hd)^2
=\frac{1585659760766343}{5368709120000}>0,\\
B_+&=2(he)(hq)-(ld)^2
=\frac{2358240132647943}{5368709120000}>0.
\end{aligned} \tag{9}
$$

For the periodic moments put

$$
\mathcal A=2ET-DS,\qquad \mathcal B=2EQ_3-D^2.
$$

The common enclosure and (9) give

$$
\mathcal A\ge\Lambda^{7/2}A_2A_3A_->0,
\qquad
0<\Lambda^4A_2^2B_-\le\mathcal B
\le\Lambda^4A_2^2B_+.
$$

Hence $S>0$ and

$$
\mathcal V=\frac{\mathcal B}{2ED}>0.
$$

Quadratic moments scale as $c^2$, while $S,T$ scale as $c^3$.  At
$c=c_\theta$, direct cancellation gives

$$
\frac{R_{\rm flux}}{\nu}
=\frac{8D\mathcal A}{3S\mathcal B}.
$$

Using $D\ge ld$, $S\le hs$, $\mathcal A\ge A_-$, and
$\mathcal B\le B_+$, after removing the common powers and factors,

$$
\frac{R_{\rm flux}}{\nu}
>\frac{8(ld)A_-}{3(hs)B_+}
=\frac{25871698395126722996}{1631989514019511665}.
$$

The exact differences from 15 and 2 are positive:

$$
\frac{1391855684834048021}{1631989514019511665}>0,
\qquad
\frac{22607719367087699666}{1631989514019511665}>0.
$$

This proves (1), with its explicit general-viscosity normalization.

## 5. Pointwise lower-order absorption cannot repair the coefficient

At the ray state $u_{\Lambda,\nu}$,

$$
\frac{E_*}{\nu^2\mathcal V_*}
=\frac{32E^2D^3}{9S^2\mathcal B}.
$$

The common enclosure, $\mathcal B\ge\Lambda^4A_2^2B_-$, and
$A_2^3/A_3^2=(27/8)A_2$ imply

$$
\frac{E_*}{\nu^2\mathcal V_*}
<\frac{12(he)^2(hd)^3}{(ls)^2B_-}\frac{A_2}{\Lambda}.
$$

Since $\pi<4$ and $2\sqrt2<3$, $A_2<3$.  Therefore

$$
\frac{E_*}{\nu^2\mathcal V_*}<\frac{\overline K}{\Lambda},
$$

where

$$
\overline K=
\frac{132842502105168758926714694229259295103051}
{5013905760267986229298273976320000}.
$$

If (2) held, division by $\nu\mathcal V_*>0$ would give

$$
\frac{R_{\rm flux}}{\nu}
\le2-\varepsilon+C_1\frac{E_*}{\nu^2\mathcal V_*}
<2-\varepsilon+\frac{C_1\overline K}{\Lambda}.
$$

For fixed finite $C_1\ge0$ and $0<\varepsilon<2$, choose

$$
\Lambda>\max\left\{10^7,
\frac{C_1\overline K}{R_--2+\varepsilon}\right\},
\quad
R_-=\frac{25871698395126722996}{1631989514019511665}.
$$

The last upper bound is then strictly below $R_-$, contradicting (1).

## Truth boundary

The theorem certifies a smooth periodic static family, its $Q_3,T$ image
tails, the normalized centered-flux lower bound, and the failure of (2) for
fixed parameters.  It does not show that any member lies on a forward NSE
trajectory with prescribed initial data.  It does not refute a signed
time-integrated estimate, prove or disprove first contact, prove continuation,
prove blowup, or solve the Clay problem.
