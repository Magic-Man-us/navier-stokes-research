# Euclidean extremizer attainment and qualitative profile rigidity

## Scope

This note proves that the sharp Euclidean stretching quotient introduced in
[euclidean-profile-threshold-reduction.md](euclidean-profile-threshold-reduction.md) is attained.
It also proves compactness of normalized maximizing sequences in vorticity `H1`, modulo
translations, and derives the optimizer's Euler--Lagrange equation. Before normalization this is
compactness modulo amplitude, translation, and critical scaling.

The compactness topology is the natural homogeneous velocity topology, not the full inhomogeneous
velocity `H2` norm. The optimizer itself is shown separately to belong to inhomogeneous `H2`.
Nothing here classifies the optimizer set, proves a quantitative Hessian gap, controls a
Navier--Stokes trajectory, or proves regularity or blowup. It does not solve the Clay Millennium
problem.

## Vorticity formulation and extension of the sharp constant

Let

```text
X_sigma={Omega in H1(R3;R3): div Omega=0},
B=curl(-Delta)^(-1),       W=B Omega.                         (1)
```

Then `curl W=Omega` and `W` belongs to the homogeneous solenoidal space
`dot H1 intersect dot H2`. Define

```text
e(Omega)=(1/2)||Omega||_2^2,
D(Omega)=||grad Omega||_2^2,
S(Omega)=integral_R3 Omega_i Omega_j partial_j W_i.           (2)
```

The last integral is well defined. Indeed, `Omega in H1` implies `Omega in L3`, while
`grad B` is a degree-zero Calderon--Zygmund multiplier and is bounded on `L3`. More generally, put

```text
T(a,b,c)=integral_R3 a_i b_j partial_j(Bc)_i.
```

Then

```text
|T(a,b,c)| <= C_3 ||a||_3 ||b||_3 ||c||_3.                  (3)
```

The constant from the earlier proof is

```text
C_R3=sup |S(Omega)|^4/[e(Omega)^3 D(Omega)^3],               (4)
```

initially taken over nonzero compactly supported smooth solenoidal velocities. It has the same
value when the supremum is taken over nonzero `Omega in X_sigma`.

To prove the extension, truncate `Omega_hat` smoothly away from both zero and infinity, impose
Hermitian symmetry, and apply the Fourier Leray projector. The resulting `Omega_n` converge to
`Omega` in `H1`; their velocities `B Omega_n` are real solenoidal Schwartz fields in
inhomogeneous `H2`. The compact vector-potential cutoff construction in
[euclidean-bounded-defect-leray-localization.md](euclidean-bounded-defect-leray-localization.md)
then approximates each velocity by compactly supported smooth solenoidal fields in `H2`.
Equation (3) passes `S` under strong vorticity `H1` convergence. This proves both directions of
the extension without assuming low-frequency velocity control for the original `Omega`.

## The imported profile theorem

The one external input is Okumura's inhomogeneous Sobolev profile decomposition, pinned at
[the primary-source index](../sources/README.md). Theorem 3.8 in source lines
1945--2025 gives, for a bounded `H1(R3)` sequence, translation-separated profiles, weak recovery
of each profile, quadratic norm control, and a double-limit remainder that vanishes in `Lq` for
every `2<q<6`. Source lines 2026--2032 record the exact Hilbert norm decomposition for `p=2`.

We use its finite-dimensional product extension on `H1(R3;R3)` with `q=3`. This follows by the
same Hilbert-space theorem with simultaneous translations; equivalently, apply the component
theorem successively, take diagonal subsequences, and merge translation sequences a bounded
distance apart. Weak limits of translated divergence-free fields are divergence free. For the
resulting profiles `Omega^(j)`, shifts `y_n^(j)`, and remainders `r_n^J`,

```text
Omega_n=sum_(j=1)^J Omega^(j)(.-y_n^(j))+r_n^J,
|y_n^(j)-y_n^(k)| -> infinity       for j!=k,                 (5)

sum_j ||Omega^(j)||_2^2 <= limsup_n ||Omega_n||_2^2,
sum_j ||grad Omega^(j)||_2^2 <= limsup_n ||grad Omega_n||_2^2,

lim_(J->infinity) limsup_(n->infinity) ||r_n^J||_3=0.        (6)
```

The two separate quadratic inequalities in (6) follow directly by expanding the two Hilbert
pairings in (5): separated translates are asymptotically orthogonal, and each residual is weakly
orthogonal to every extracted profile in both `L2` and the gradient pairing.

## The attainment theorem

### Theorem 1

There is a nonzero `Omega_* in X_sigma` such that

```text
|S(Omega_*)|^4=C_R3 e(Omega_*)^3D(Omega_*)^3.                (7)
```

Every maximizing sequence, after amplitude normalization, critical dilation, translation, and
subsequence extraction, converges strongly in vorticity `H1` to an optimizer.

### Proof

For `lambda>0`, critical dilation of vorticity is

```text
Omega_lambda(x)=lambda^(3/2)Omega(lambda x).                 (8)
```

It preserves `||Omega||_2`, multiplies `||grad Omega||_2` by `lambda`, and multiplies `S` by
`lambda^(3/2)`. Amplitude multiplication by `alpha` multiplies the two norms by `|alpha|` and
`S` by `alpha^3`. The quotient (4) is invariant under both operations. We may therefore orient
the sign and normalize a maximizing sequence so that

```text
||Omega_n||_2^2=1,       ||grad Omega_n||_2^2=1,
S(Omega_n)->s_*=C_R3^(1/4)2^(-3/4)>0.                       (9)
```

Apply (5)--(6). Translation commutes with `B`. If two fixed profiles have separating centers,
every mixed trilinear term tends to zero: approximate each of the three `L3` factors, including
`grad B Omega`, by compactly supported functions and use disjointness and (3). Every term
containing the final remainder is small by (3), its `L3` vanishing, and the uniform `H1` bound.
First let `n->infinity` at fixed `J`, then `J->infinity`. This gives

```text
S(Omega_n)=sum_j S(Omega^(j))+o(1)                           (10)
```

in the double-limit sense. Vanishing of every profile would instead make the right side zero,
contradicting `s_*>0`.

Put

```text
e_j=(1/2)||Omega^(j)||_2^2,       D_j=||grad Omega^(j)||_2^2.
```

The extension of (4), (6), Cauchy--Schwarz, and strict convexity give the exact chain

```text
s_*
 <= sum_j |S(Omega^(j))|
 <= C_R3^(1/4) sum_j e_j^(3/4)D_j^(3/4)
 <= C_R3^(1/4)(sum_j e_j^(3/2))^(1/2)(sum_j D_j^(3/2))^(1/2)
 <= C_R3^(1/4)(sum_j e_j)^(3/4)(sum_j D_j)^(3/4)
 <= C_R3^(1/4)2^(-3/4)=s_*.                                 (11)
```

Every nonzero `H1(R3)` profile has both `e_j>0` and `D_j>0`; an `L2` field with zero gradient is
zero. If two profiles were nonzero, at least one of the strict-convexity inequalities in (11)
would be strict. Since the endpoints agree, there is exactly one nonzero profile. Equality also
forces it to consume both norms:

```text
||Omega_*||_2^2=||grad Omega_*||_2^2=1.                     (12)
```

The exact Hilbert norm decomposition then makes the residual converge to zero in `H1`. After the
one profile's translation,

```text
Omega_n(.+y_n) -> Omega_*       strongly in H1(R3).          (13)
```

Equations (9)--(13) prove attainment and normalized maximizing-sequence compactness. Undoing the
two normalizations proves the symmetry-quotiented statement. `square`

### Corollary 2: qualitative deficit rigidity

Let `M` be the set of normalized optimizers satisfying (12), including all translations, and set

```text
delta(Omega)=s_*-S(Omega).
```

Then there is a non-explicit monotone modulus `rho(delta)->0` such that every normalized
positive-orientation shape obeys

```text
dist_H1(Omega,M) <= rho(delta(Omega)).                       (14)
```

Otherwise a sequence with deficit tending to zero and distance bounded below would be a
maximizing sequence. Theorem 1 would translate a subsequence to strong `H1` convergence to an
element of `M`, a contradiction. This is qualitative compactness, not a quadratic stability
estimate.

## Exact Euler--Lagrange equation and low-frequency gain

For `Omega in X_sigma`, set `W=B Omega` and define in distributions

```text
F(Omega)
 = (Omega dot grad)W+(grad W)^T Omega
   -B[(Omega dot grad)Omega].                                (15)
```

Direct differentiation, integration by parts using `div Omega=0`, and self-adjointness of `B`
give, for every smooth solenoidal variation `Xi`,

```text
DS(Omega)[Xi]=integral_R3 Xi dot F(Omega).                   (16)
```

On the open set `eD>0`, the positive-orientation quotient

```text
J(Omega)=S(Omega)/[e(Omega)^(3/4)D(Omega)^(3/4)]             (17)
```

is continuously differentiable by (3). The positive optimizer is an unconstrained global maximum
of `J` in `X_sigma`, so `DJ(Omega)=0` in every `H1` solenoidal direction. Direct differentiation
gives, without differentiating the dilation group or presupposing additional regularity,

```text
DS(Omega)[Xi]
 = [3S/(4e)] integral Omega dot Xi
   +[3S/(2D)] integral grad Omega:grad Xi,                   (18)

P F(Omega)=[3S/(4e)]Omega-[3S/(2D)]Delta Omega.             (19)
```

At the normalization (12), `e=1/2`, `D=1`, and `S=s_*`, so

```text
P F(Omega_*)=(3s_*/2)(1-Delta)Omega_*.                       (20)
```

This equation also repairs the velocity's unresolved zero frequency. The first two products in
(15) are `L1`. The last term is `B div(Omega tensor Omega)`, a bounded degree-zero Fourier
multiplier applied to an `L1` tensor. Thus `F_hat` is bounded near `xi=0`. Since `s_*>0`, (20)
gives

```text
Omega_*hat(xi)=[2/(3s_*)](1+|xi|^2)^(-1)P(xi)F_hat(xi),      (21)
```

which is bounded near zero. In three dimensions,

```text
integral_(|xi|<1) |Omega_*hat(xi)|^2/|xi|^2 dxi < infinity. (22)
```

The high-frequency part follows already from `Omega_* in H1`. Hence `B Omega_* in L2`; together
with its first two derivatives, this proves that the extremizing velocity belongs to
inhomogeneous `H2(R3)`.

## Why the compactness topology cannot be strengthened

Let `U` be a nonzero compactly supported smooth solenoidal velocity and set

```text
U_R(x)=R^(-3/2)U(x/R).                                      (23)
```

Then

```text
||U_R||_2=||U||_2,
||curl U_R||_2=R^(-1)||curl U||_2,
||grad curl U_R||_2=R^(-2)||grad curl U||_2.                 (24)
```

For an extremizing velocity `W_*`, the sequence `W_*+U_R` converges to `W_*` in the homogeneous
velocity topology and its quotient tends to `C_R3`, but its diffuse perturbation retains fixed
`L2` velocity norm. Thus maximizing-sequence compactness is false if stated in the full
inhomogeneous velocity `H2` norm. This does not contradict the separate conclusion that the
optimizer selected by Theorem 1 belongs to `H2`.

## Remaining rigidity problem

Theorem 1 supplies existence and a qualitative deficit modulus. It does not identify the
optimizer orbit or prove that the only Hessian kernel directions come from amplitude,
translations, critical scaling, and simultaneous spatial/vector rotations. The next sharp target
is a Bianchi--Egnell-type estimate on a modulation slice,

```text
delta(Omega) >= c dist_H1(Omega,M)^2,                        (25)
```

together with transverse Hessian nondegeneracy. Even (25) would not supply the missing
trajectory-to-full-residual alignment or control the vanishing-saturation ultraviolet branch
identified in [super-osgood-blowup-concentration.md](super-osgood-blowup-concentration.md).
