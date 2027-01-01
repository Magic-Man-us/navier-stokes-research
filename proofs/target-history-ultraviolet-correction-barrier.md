# Target-history observability needs independent ultraviolet and covector-jet control

## Exact scope

The corrected one-target history identity gives genuine finite-dimensional history coercivity, but
it does not by itself close an infinite-dimensional estimate. This note proves two independent
barriers. First, a rational finite-Fourier sequence has convergent enstrophy, stretching, and
palinstrophy data while retaining a nonzero high-frequency part of the endpoint residual. Second,
at each fixed Breakthrough-20 witness, shortening the observation interval does not make the
covector-jet correction small relative to the weakest direction of the two-jet history Gramian.

The positive conditional statement is correspondingly precise: a closure estimate follows if one
separately supplies finite-frame coercivity, cutoff-uniform tail compactness, and covector-jet
correction control. None of those three hypotheses is deduced here from the standard
Navier--Stokes budgets. The packet therefore does not prove regularity, continuation, or blowup,
and it does not solve the Clay Millennium problem.

All identities in the counterexample are coefficient-sum Parseval identities for finite Hermitian
Fourier fields. The asymptotic statements are consequences of displayed rational formulas, not a
floating-point limit.

## Conventions and the adverse base

Use `Lambda=-Delta` and the homogeneous coefficient norms

```text
(u,z)_E=sum_k |k|^2 Re(uhat(k) conjugate(zhat(k))),
||u||_(Hdot^r)^2=sum_k |k|^(2r)|uhat(k)|^2.
```

On the unit-enstrophy sphere put

```text
Q=(v,v)_E=1,
N(v)=P(v cross curl v),
S=(v,N(v))_E,
D=(v,Lambda v)_E,
s=grad_E S,
h=s/S-2 Lambda v/D-v.                                  (1)
```

Let `w_0` be the adverse four-representative rational field already sealed by the endpoint packet.
Its exact budgets are

```text
Q_0=1,                 S_0=1/216,                 D_0=19/18. (2)
```

Its signed support `K_0` has eight modes, all with coordinate size at most one.

## A unit-rational ultraviolet sequence

For an integer `N>=4`, set `k_N=(N,0,0)`, take the transverse unit polarization `e_2`, and define

```text
alpha_N=(2N^4-1)/(2N^4+1),
a_N=2N/(2N^4+1),
v_N=alpha_N w_0+a_N(e^(ik_N x)+e^(-ik_N x))e_2.          (3)
```

Every Fourier coefficient is rational and the field is real, mean zero, and divergence free. The
identity

```text
alpha_N^2+2N^2 a_N^2
 =((2N^4-1)^2+8N^4)/(2N^4+1)^2=1                       (4)
```

proves `Q(v_N)=1` exactly.

### Support separation and exact budgets

No signed sum of two modes in `K_0` equals `+/-k_N`. More strongly, no zero-sum cubic triad mixes
the high pair with `K_0`: one high mode cannot be cancelled by two base modes; two opposite high
modes would require a zero base mode; and two equal high modes cannot be cancelled by a base mode.
Consequently every stretching triad is a base triad. Orthogonality of distinct Fourier modes then
gives

```text
S_N=alpha_N^3/216,
D_N=alpha_N^2 19/18+2N^4 a_N^2.                         (5)
```

In particular `alpha_N ->1`, `S_N->S_0`, and `D_N->D_0`. The exact regression constructs all
signed modes rather than applying a Fourier cutoff. For the tested generic frequencies it obtains

```text
support(v_N)=10,       support(N(v_N))=36,
support(s(v_N))=36.                                           (6)
```

It also verifies directly that `s(v_N)` has zero coefficient at both `+k_N` and `-k_N`. This last
fact follows for every `N>=4` from the quadratic support of `s`: a coefficient at `k_N` would need
either two base modes summing to `k_N` or a zero mode paired with the high mode, and neither exists.

### Strong H2 convergence is insufficient

Because the base and high pair have disjoint support,

```text
||v_N-w_0||_(Hdot^2)^2
 =(1-alpha_N)^2 D_0+2N^4 a_N^2 ->0.                     (7)
```

Thus `v_N` converges strongly in H^2. At the next derivative,

```text
||P_{+/-k_N}v_N||_(Hdot^3)^2
 =2N^6 a_N^2=8N^8/(2N^4+1)^2 ->2,                      (8)
```

so the sequence is uniformly bounded in H^3 but not strongly compact there. For every
`sigma>0`, its high-pair `Hdot^(3+sigma)` energy is

```text
2N^(6+2sigma)a_N^2 ~ 2N^(2sigma),                       (9)
```

which diverges. This locates the missing compactness at precisely one derivative above the strong
topology in (7).

## The endpoint residual retains fixed ultraviolet energy

By the support calculation, (1) has the exact high coefficients

```text
hhat_N(+/-k_N)=-(1+2N^2/D_N)a_N e_2.                    (10)
```

Therefore the high-pair enstrophy is the rational number

```text
E_N^high
 =||P_{+/-k_N}h_N||_E^2
 =2N^2 a_N^2(1+2N^2/D_N)^2
 ->8/D_0^2=2592/361>0.                                  (11)
```

The cutoff may even be tied to the bounded invariant `D_N`. For every fixed `M`, eventually
`N>M sqrt(D_N)`, and hence

```text
||P_{|k|>M sqrt(D_N)}h_N||_E^2 >= E_N^high.             (12)
```

It follows that no tail modulus tending to zero with `M`, uniformly over a neighborhood controlled
only by `Q,S,D` and an H^3 bound, can hold for this residual. This is a state-space compactness
obstruction. It is not a claim that one fixed solution transfers energy along this sequence.

## The material covector jet loses two more powers

At threshold amplitude `y=0`, the actual normalized-shape velocity and the material covector jet
are

```text
V_N=3Z_N/2,
Z_N=N(v_N)/S_N-Lambda v_N/D_N,
A_N[V_N]=nabla_(V_N) h_N.                               (13)
```

Writing `S_tau=dS[V_N]` and `D_tau=2(V_N,Lambda v_N)_E`, direct differentiation of (1) gives the
complete sphere-tangent expression

```text
A_N[V_N]=P_(v_N){
 s'[V_N]/S_N-S_tau s/S_N^2
 -2 Lambda V_N/D_N+2D_tau Lambda v_N/D_N^2-V_N}.        (14)
```

No Hessian, normalization, or tangent-projection term has been discarded. The same support
separation gives

```text
Vhat_N(+/-k_N)=-(3/2)N^2a_N e_2/D_N,
Ahat_N[V_N](+/-k_N)=3N^4a_N e_2/D_N^2+O(N^2a_N).        (15)
```

Here the remainder is rigorous coefficientwise. To make the support argument exhaustive, split the
complete direction-dependent domain into four disjoint classes for large `N`:

```text
fixed:       bounded sums of K_0,
isolated:    {+k_N,-k_N},
one-high:    +/-k_N plus bounded sums of K_0,
twice-high:  +/-2k_N plus one mode of K_0.                (16)
```

There is no higher class: `s'[V_N]` is bilinear in `v_N,V_N`, the shape contains at most one high
mode, and `V_N` contains at most one high mode. On every class the coefficients in (14) are rational
functions of `N`. At the isolated pair, every term after the displayed viscous term in (15) is
`O(N^2a_N)`, which proves (15) by finite polynomial degree counting.

The exact regression independently reconstructs `s'[V_N]` on this whole domain, applies
`P_(v_N)`, and finds no coefficient outside it. At both `N=80` and `N=8192`, the stable signed
support ledger is

```text
class                       fixed  isolated  one-high  twice-high  outside
V_N                            26         2        12           0        0
A_N[V_N]                      80         2        64          12        0

support(V_N)=40,        support(A_N[V_N])=158.           (17)
```

The twelve nonzero twice-high sidebands of `A_N[V_N]` occur at

```text
+/-(2N-1,-1,0),  +/-(2N,-1,0),  +/-(2N,0,-1),
+/-(2N,0,1),     +/-(2N,1,0),   +/-(2N+1,1,0),          (18)
```

where `+/-` means that the Hermitian negative of each displayed positive-side mode is also present.
None belongs to `supp V_N`. The test checks this set exactly, not just its cardinality.

Squaring (15) in the enstrophy metric proves

```text
||P_{+/-k_N}A_N[V_N]||_E^2
 =18N^10a_N^2/D_N^4+o(N^4)
 ~18 N^4/D_0^4.                                         (19)
```

Thus the phrase `18 N^4/D_0^4` refers to the squared E norm. The norm itself is asymptotic to
`sqrt(18)N^2/D_0^2`.

The leading high-mode scalar product has one fewer square:

```text
(A_N[V_N],V_N)_E
 =-9N^8a_N^2/D_N^3+o(N^2),
(A_N[V_N],V_N)_E/N^2
 ->-9/D_0^3=-52488/6859.                                (20)
```

Every shared support class is now controlled. On the fixed class, both fields and the mode weights
stay bounded, so its pairing is `O(1)`. On the isolated class, the remainder after the leading term
has pairing `O(N^6a_N^2)=O(1)`. On a one-high sideband, `V_N=O(Na_N)` and
`A_N[V_N]=O(N^3a_N)`; after the `O(N^2)` enstrophy weight, each pairing is again
`O(N^6a_N^2)=O(1)`. Finally, the twelve twice-high coefficients of `A_N[V_N]` pair to zero exactly
because `V_N` vanishes on that entire class. There are finitely many modes in every class, so (20)
is a complete finite-support degree estimate. The test replays the full rational projector and
asserts the zero twice-high intersection rather than checking only the leading high pair.

## A fixed-witness short-time obstruction

The ultraviolet sequence is not needed for the second barrier. Fix either exact Breakthrough-20
state and its actual local threshold trajectory. After sphere transport to the base time and fixed
translation-horizontal projection, the one-target history vector has

```text
q(s)=V_1+sV_2+O(s^2)                                    (21)
```

in the enstrophy Hilbert space. Put

```text
b_perp=V_2-(V_2,V_1)_E V_1/||V_1||_E^2,
gamma=(A[V],V)_E.                                       (22)
```

For the Gramian `G_T=int_0^T q(s) tensor q(s) ds`, direct expansion in the orthogonal basis
`{V_1,b_perp}` gives

```text
lambda_min(G_T|span{V_1,V_2})
 =||b_perp||_E^2 T^3/12+O(T^4).                         (23)
```

The B24 correction is

```text
c(s)=(int_0^s Pi A[V](r)dr,r(s))_E
     =gamma s+O(s^2),
||c||_(L^2(0,T))^2=gamma^2T^3/3+O(T^4).                 (24)
```

Smoothness of each finite-Fourier initial datum supplies the Taylor remainders for its local smooth
Navier--Stokes solution. The exact adverse and opposite certificates are respectively

```text
gamma_-=-7613409690063/260642,
||b_perp,-||_E^2=92430154449103041/50027380,

gamma_+=-7758421962025/1054152,
||b_perp,+||_E^2
 =1094974497517399046413225/132645945769216.             (25)
```

Both Gram coefficients are positive and both correction slopes are nonzero. Combining (23)--(24)
therefore yields the exact nonzero limit

```text
||c||_(L^2(0,T))/sqrt(lambda_min(G_T|span{V_1,V_2}))
 ->2|gamma|/||b_perp||_E>0.                              (26)
```

Shrinking `T` alone cannot absorb the correction into the weakest direction of this two-frame
history estimate. This conclusion is only about the standard norm comparison; it does not exclude
a separate sign identity, cancellation, or structural estimate for the correction.

## Strongest true conditional closure statement

Let `X` be a finite-dimensional base-horizontal space, let

```text
G_X=int_0^T P_Xq(s) tensor P_Xq(s) ds,
mu=lambda_min(G_X)>0,
Q_perp=(int_0^T ||P_(X^perp)q(s)||_E^2 ds)^(1/2),
delta=dist_E(h_0,X).                                    (27)
```

For the exactly corrected history `m_tilde(s)=(h_0,q(s))_E`, write `h_0=x+r` with `x in X` and
`||r||_E=delta`. Coercivity on `X` and Cauchy--Schwarz give

```text
||h_0||_E
 <=mu^(-1/2)||m_tilde||_(L^2)
   +(1+Q_perp mu^(-1/2))delta.                           (28)
```

If only the raw target observation `m=H_tau` is used, then `m_tilde=m-c`, so the first norm on the
right is at most `||m||_(L^2)+||c||_(L^2)`. The Volterra operator has exact L2 norm `2T/pi`; hence

```text
||c||_(L^2)
 <=(2T/pi) sup_[0,T]||V||_E ||A[V]||_(L^2(0,T;E)).       (29)
```

For a low-frequency choice of `X`, the independent Sobolev tail estimate is

```text
||P_{|k|>K}h||_E<=K^(-sigma)||h||_(Hdot^(1+sigma)),
K=M sqrt(D).                                             (30)
```

Equations (28)--(30) are a valid conditional theorem. To make it cutoff uniform one must prove,
on the actual trajectory class, all three inputs: a lower bound for `mu`, a tail bound that makes
`delta` small, and a bound for the correction in (29) compatible with that lower bound. Equations
(11), (19), and (26) show why none follows merely from the present endpoint budgets or from taking
`T` small.

## Scaling and truth boundary

Under the critical dilation `U_n`, the E norm and `S` are invariant, `D` scales by `n^2`, and the
fields `h`, `V`, `A[V]`, and the transported history scale covariantly. A relative cutoff
`K=M sqrt(D)` therefore scales with the Fourier support. The obstruction above is not an artifact
of an absolute cutoff: (3) keeps `D_N` bounded while sending the isolated mode to infinity.

The exact packet establishes a lack of compactness for a family of admissible initial states and a
non-perturbative small-time ratio at two fixed local trajectories. It does not establish long-time
behavior of the ultraviolet sequence, a universal lower bound for any history Gramian, or the
failure of every possible nonlinear correction estimate. Those remain separate PDE questions.
