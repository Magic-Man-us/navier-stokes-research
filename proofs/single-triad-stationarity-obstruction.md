# A single-triad obstruction to full saturation stationarity

## Scope

This note proves a finite-support no-go result at one exact boundary: a real
field supported on one noncollinear Fourier triad, with arbitrary mixed-helicity coefficients at
each mode, cannot be a full stationary point of the fixed-ray cubic-saturation functional when its
stretching is positive. A separate larger-support corollary remains pure-helical: it excludes an
active pure-helical triad when two absent outer differences have unique pair representations.

The proof uses the full first variation, including modes outside the initial
support. It does not prove the general finite-support no-go theorem: multiple
pair representations can cancel, and a maximal exposed face can be Beltrami.
It proves neither a continuation criterion nor global regularity, and it does
not solve the Clay Millennium problem. No novelty claim is made.

Work on the periodic cube of side length `2 pi` and volume `V=(2 pi)^3`. All
fields are real, smooth, mean-zero, and divergence-free. Write

```text
Lambda=-Delta,                 N(v)=P(v cross curl v),
(f,g)_E=<curl f,curl g>_L2,
e=(1/2)(v,v)_E,                S=(v,N(v))_E,
D=(v,Lambda v)_E.
```

For `S>0`, the amplitude-reduced cubic saturation is

```text
Theta(v)=27 S^4/(256 gamma e^3 D^3).                       (1)
```

The side-length factors for a general periodic cube change every curl
eigenvalue by the same positive factor and do not change any zero or
nonzero conclusion below.

## Full stationarity and absent modes

For every real admissible variation `h`, direct differentiation gives

```text
De[h]=(v,h)_E,
DS[h]=(h,N(v))_E+(v,N'_v[h])_E,
DD[h]=2(h,Lambda v)_E,

D log Theta(v)[h]
  =4 DS[h]/S - 3 De[h]/e - 3 DD[h]/D.                      (2)
```

Full stationarity means that (2) is zero for every smooth real
divergence-free `h`, not only for directions in the initial Fourier family.
Let `mathcal K=-mathcal K` be the signed Fourier support of `v`. If `h` is
supported at a mode pair `+-m` with `m` outside `mathcal K`, Fourier
orthogonality gives

```text
De[h]=DD[h]=0.
```

Consequently every absent-mode equation of a full stationary point is exactly

```text
DS(v)[h]=0.                                                 (3)
```

The gradient in (3) can occupy `mathcal K+mathcal K`; projecting it back to
`mathcal K` would discard precisely the equations used below.

## The exact helical triad factor

Let `p+q+r=0` be a noncollinear triad. Choose the unit normal

```text
n=(p cross q)/|p cross q|
```

and, for each of the three wavevectors, use the common planar helical gauge

```text
t_k=n cross (k/|k|),
h_k^sigma=(t_k+i sigma n)/sqrt(2),
lambda_k=sigma |k|.
```

Then `i k cross h_k^sigma=lambda_k h_k^sigma`. For one helical component write
`v_hat(k)=z_k h_k^sigma`; the negative coefficient is its complex conjugate and has the same curl
eigenvalue. Mixed coefficients are obtained by summing these components.

For an unordered pair, the repository's grouped contribution to the projected
convolution is

```text
N_hat(p+q)
 =P_(p+q)[(lambda_q-lambda_p) z_p z_q
           (h_p cross h_q)].                               (4)
```

In the enstrophy pairing, the projection in (4) can be dropped against the
third divergence-free helical vector. The three output modes `-r,-p,-q` and
their conjugates therefore give the complete contribution of this triad:

```text
S_(p,q,r)
 =2V Re[z_p z_q z_r G_(p,q,r)]
    [lambda_r^2(lambda_q-lambda_p)
     +lambda_p^2(lambda_r-lambda_q)
     +lambda_q^2(lambda_p-lambda_r)],                       (5)

G_(p,q,r)=h_p dot (h_q cross h_r).
```

The bracket in (5) is the exact Vandermonde identity

```text
(lambda_p-lambda_q)(lambda_q-lambda_r)(lambda_r-lambda_p).  (6)
```

The common gauge also gives, by a direct scalar-triple-product calculation,

```text
G_(p,q,r)
 =i |p cross q|(lambda_p+lambda_q+lambda_r)
    /(2 sqrt(2)|p||q||r|).                                 (7)
```

Noncollinearity makes the three lengths satisfy strict triangle inequalities.
No signed sum `+-|p|+-|q|+-|r|` can consequently vanish, so (7) is nonzero for
every helicity choice. Gauge changes can change its phase, but not this
nonvanishing conclusion.

If all three modal coefficients are nonzero and this triad contributes
nonzero stretching, (5)--(7) force its three curl eigenvalues to be pairwise
distinct. In particular, when this is the only supported triad, `S>0` forces

```text
lambda_p != lambda_q,   lambda_q != lambda_r,
lambda_r != lambda_p.                                       (8)
```

## The mixed-helicity unique-pair block

Let `p` and `q` be noncollinear supported modes and put

```text
P=|p|,       Q=|q|,       m=p-q,       d=|m|>0.
```

Assume that `m` is absent from `mathcal K` and that the only unordered pair of supported
wavevectors summing to `m` is `{p,-q}`. The Hermitian equation at `-m` is its conjugate. In the
common planar gauge define the positive-mode scalar amplitudes and their conjugates by

```text
v_hat(p)=a_+ h_p^+ + a_- h_p^-,
v_hat(q)=b_+ h_q^+ + b_- h_q^-,
gamma=conjugate(b_+), delta=conjugate(b_-).
```

Extend the common gauge to the negative wave by `t_(-q)=-t_q`. Its phase convention and the reality
condition are then

```text
h_(-q)^sigma=-conjugate(h_q^sigma),
v_hat(-q)=-gamma h_(-q)^+ - delta h_(-q)^-.
```

Apply (5)--(7) separately to every helical monomial in the closed triad `(p,-q,-m)`, equivalently
to the conjugate equation at `(-p,q,m)`. Absorb the common negative-mode phase into one common
nonzero geometry factor and define

```text
F(x,y,z)=(x+y+z)(x-y)(y-z)(z-x),
A=F(P,Q,d),       B=F(P,-Q,d),
C=F(-P,Q,d),      D=F(-P,-Q,d).                            (9)
```

The positive- and negative-helicity outer covectors are exactly

```text
Z_+=A a_+ gamma+B a_+ delta+C a_- gamma+D a_- delta,
Z_-=D a_+ gamma+C a_+ delta+B a_- gamma+A a_- delta.       (10)
```

Changing row orientation or helical phases multiplies rows and coordinates by nonzero factors;
the kernels and ranks below do not change. Vanishing on both real quadratures of each outer
helicity is equivalent to the two complex equations `Z_+=Z_-=0`.

For fixed `(a_+,a_-)`, the complex `2 by 2` determinant acting on `(gamma,delta)` is

```text
4 P^2 Q d (P^2-Q^2)(P^2-d^2)(a_+-a_-)^2.                 (11)
```

For fixed `(gamma,delta)`, the determinant acting on `(a_+,a_-)` is

```text
4 P Q^2 d (P^2-Q^2)(d^2-Q^2)(gamma-delta)^2.             (12)
```

These signs use the row convention in (10). A complex rank of zero, one, or two is respectively a
real rank of zero, two, or four. Direct substitution gives all five length branches for nonzero
supported coefficients:

```text
P,Q,d pairwise distinct: both coefficients planar.
Q=d!=P:                    p is planar and q is arbitrary.
P=d!=Q:                    q is planar and p is arbitrary.
P=Q!=d:                    a_+ delta=a_- gamma (matching helical ratios).
P=Q=d:                     the block is zero.
```

More precisely, in the first branch a fixed nonplanar input gives complex rank two and a fixed
nonzero planar input gives rank one. When `Q=d!=P`, the fixed-`p` rank is two off the planar line
and zero on it, while every fixed nonzero `q` has rank one; the `P=d!=Q` statement is symmetric.
When `P=Q!=d`, either fixed nonzero input has rank one. The equal-shell block has rank zero.

Here `a_+=a_-` is not merely a gauge-dependent coefficient coincidence. From the definition of the
helical basis,

```text
v_hat(p)=[(a_++a_-)t_p+i(a_+-a_-)n]/sqrt(2).
```

Thus it says exactly that `v_hat(p)` lies in the triad plane. Planarity is gauge invariant; equality
of the two displayed coordinates is its expression in the common planar gauge. Likewise,
`gamma=delta` is equivalent to `b_+=b_-`, so it says exactly that `v_hat(q)` is planar.

For a pure-helical input, (10) reduces to the earlier unique-pair alternatives. If its two curl
eigenvalues are `lambda_p` and `lambda_q`, the two outer equations give either
`lambda_p=lambda_q` or

```text
{lambda_p,lambda_q}={d,-d}.                                (13)
```

The Fraction sparse oracle does not consume (9) or (10) as input. It constructs four rational
noncollinear mode pairs representing the first four branches, forms `curl`, the complete projected
convolution `N`, and `N'_v`, and derives every one of the eight helical covector entries from both
real quadratures. Its columns are ordered by the positive-mode amplitudes
`(a_sigma,conjugate(b_tau))`, exactly the coordinates above. A Cartesian equal-shell instance
checks the zero block without introducing irrational helical coordinates. Exact matrix arithmetic
then reproduces (11), (12), every complex rank, and the doubled real ranks. The original `3-4-5`
regression still obtains `S=288/5` and independently reproduces `N'_v` and `DS` by central
polynomial differences.

## Single-triad theorem

**Theorem.** Let a nonzero real field have signed support exactly

```text
mathcal K=+-{p,q,r},       p+q+r=0,
```

where `p,q,r` are noncollinear. Each positive representative may have arbitrary mixed-helicity
coefficients, but exact support means that its total vector coefficient is nonzero. If `S(v)>0`,
then `v` is not a full stationary point of `Theta`.

**Proof.** In the basis `p,q`, the six supported wavevectors have coordinates

```text
+-(1,0),  +-(0,1),  +-(-1,-1).
```

Direct enumeration shows that each of

```text
p-q,       q-r,       r-p
```

is absent and has exactly one unordered supported representation:
`{p,-q}`, `{q,-r}`, and `{r,-p}`, respectively. If `P=Q=R`, every helical cubic monomial has three
eigenvalues drawn from `{P,-P}`. Two coincide, so its Vandermonde is zero and `S=0`. Positive
stretching excludes this equal-shell case.

When the three lengths are not all equal, at least one pair has a generic block. Indeed, suppose
first that `P` is the unique largest length. Since `r=-(p+q)`,

```text
d_pq^2=|p-q|^2=2(P^2+Q^2)-R^2.                            (14)
```

The equality `d_pq=P` would give `R^2=P^2+2Q^2`, and `d_pq=Q` would give
`R^2=2P^2+Q^2`. Both contradict maximality of `P`; hence the `p,q` block is generic. If instead two
largest lengths tie, relabel them `P=Q>R`. Then

```text
d_pr^2=2(P^2+R^2)-Q^2=P^2+2R^2.
```

It is neither `P^2` nor `R^2`, so the `p,r` block is generic. This covers every non-equal-shell
length pattern.

Relabel a generic pair as `p,q`. Its block makes both coefficients planar. Suppose the remaining
coefficient at `r` is nonplanar. Applied to the planar `q` and nonplanar `r`, the complete five-case
classification requires `d_qr=R`: the `Q=d!=P` branch in that pair's ordering leaves the second
coefficient arbitrary, and the all-equal zero block is included in the same equality. Every other
branch forces `r` planar. Applied in the ordering `r,p`, the same classification requires
`d_rp=R`. The two length identities are therefore

```text
P^2=2Q^2+R^2,       Q^2=R^2+2P^2,
```

which are impossible for positive lengths. Thus `r` is planar too. The field is a two-dimensional
in-plane velocity, whose vortex-stretching integral is exactly zero. This contradicts `S(v)>0` and
proves the theorem. `QED`

For the Navier--Stokes ray `u=c v`,

```text
E'(c v)=c^3 S(v)-nu c^2 D(v).
```

Hence positive instantaneous enstrophy production on any positive-amplitude
ray already requires `S(v)>0`; conversely, `S(v)>0` gives `E'(c v)>0` for
`c>nu D/S`. The theorem therefore applies directly to positive-production
single-triad shape searches.

## Bandwidth-one corner sparsity

Let `B_1={-1,0,1}^3 minus {0}`. Exact enumeration of its unordered pair sums gives 24 signed unique
outer modes of absolute type `(1,2,2)`. Each is the sum of one corner
`c=(epsilon_1,epsilon_2,epsilon_3)` and one adjacent face diagonal obtained by replacing one
coordinate of `c` by zero.

For such a pair, use `p=c` and let `q` be the negative face diagonal. Then

```text
P=sqrt(3),       Q=sqrt(2),       d=3,
```

so the pairwise-distinct branch applies. If both coefficients are nonzero and the outer equations
vanish, the corner coefficient must lie in the pair plane. Inside `c`-perpendicular, the three
possible corner polarization lines are spanned by

```text
(-2 epsilon_1,epsilon_2,epsilon_3),
(epsilon_1,-2 epsilon_2,epsilon_3),
(epsilon_1,epsilon_2,-2 epsilon_3).
```

They are pairwise distinct. A nonzero corner coefficient cannot lie on two of them. Therefore,
under the outer equations, a nonzero corner coefficient can coexist with at most one of its three
adjacent face-diagonal coefficients. This is only a local sparsity consequence; it does not exclude
mixed coefficients on multiply represented outer modes or classify all bandwidth-one solutions.

## Isolated-triad corollary

The larger-support statement here retains pure helicity. In a larger finite support,
call a pure-helical triad *active* when its individual contribution (5) is
nonzero. If an active triad has two uniquely represented absent outer
differences, (13) around two edges again forces equality of two of its curl eigenvalues,
contradicting its nonzero Vandermonde.

Therefore a necessary condition for a full stationary finite-support shape is:

```text
every active pure-helical triad has at most one of its three outer
differences uniquely represented and absent.                               (12)
```

Equivalently, at least two outer differences of every such active triad must
either already belong to the support or participate in additional pair sums.
This is only a necessary combinatorial condition, not a construction or a
classification.

## Why exposed-face induction stops

Two exact degeneracies prevent promotion of the theorem to arbitrary finite
support.

First, a self-pair cannot start an outermost-mode induction. If `k.a=0`, then

```text
a cross (k cross a)=k(a.a),
```

which is parallel to the output wavevector `2k` and is removed by its Leray
projection. Thus the nominal `2k` outer equation is always `0=0`.

Second, there is a counterexample to exposed-face induction in which all
maximal-layer equations vanish even though the complete field has positive
stretching. Take the exact positive-stretching datum `v_0` from
[exact-rank-three-instantaneous.md](exact-rank-three-instantaneous.md). Its
support has first coordinate at most one in absolute value. For any integer
`M>=3`, set

```text
p_M=(M,1,0),       q_M=(M,-1,0),
```

and let `w` be any nonzero real field supported on
`+-{p_M,q_M}` with the same helicity at both positive representatives. The two
modes have the same length, so the whole Hermitian field satisfies

```text
curl w=lambda w,       N(w)=0.
```

The energy cancellation `<u,N(u)>_L2=0`, differentiated at `w`, gives
`<w,N'_w[h]>_L2=0` because `N(w)=0`. Since `Lambda w=lambda^2 w`, it follows
for every admissible `h` that

```text
DS(w)[h]
 =<Lambda h,N(w)>_L2+<Lambda w,N'_w[h]>_L2=0.              (13)
```

Now put `v_epsilon=v_0+epsilon w`. Polynomial continuity and `S(v_0)>0`
give `S(v_epsilon)>0` for all sufficiently small nonzero `epsilon`. For the
exposing functional `ell(k)=k_1`, the only pairs reaching `ell=2M` are

```text
p_M+p_M,       p_M+q_M,       q_M+q_M,
```

and their conjugates on the opposite face. Cross terms involving `v_0` reach
at most `M+1<2M`. Thus the first variation on the entire maximal generated
layer is exactly the corresponding `epsilon^2 DS(w)` contribution and
vanishes by (13). The `e` and `D` terms also vanish there because the layer is
outside the initial support.

This family is not asserted to be stationary: lower cross-face equations can
and generally do fail. It rigorously shows only that convex-hull extremality
cannot force a nonzero first outer equation.

The exact exposed-face regression uses the Pythagorean instance
`p=(3,4,0)`, `q=(3,-4,0)`, whose common curl eigenvalue is `5`. Fraction-only
sparse convolution verifies `curl w=5w`, `N(w)=0`, and `DS(w)=0` on every
generated Fourier direction and both real quadratures. Adding a rational
positive-stretching low triad leaves `S=2`; the oracle then checks directly
that every maximal-layer first variation contains only face--face terms and
still vanishes.

## Open boundary

At an outer mode with several pair representations, the stationarity equation
is a complex, phase-sensitive sum of helical pair coefficients. Equal
eigenvalues can eliminate individual terms, and the remaining terms need not
have a common sign. The present argument supplies no coercive estimate that
prevents their cancellation.

Accordingly, this note does not prove the general finite-support no-go theorem
and does not exclude a full stationary finite Fourier polynomial. Resolving
that question requires either an exact classification of the multiply
represented outer system or a new sign/coercivity identity. Even such a
classification would be a variational result about `Theta`, not a proof of
global regularity or blowup for arbitrary three-dimensional data. In
particular, it does not solve the Clay Millennium problem.
