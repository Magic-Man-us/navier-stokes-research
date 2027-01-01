# The Euclidean stretching threshold and the ultraviolet reduction

## Scope

This note isolates the exact high-dissipation reduction left open by
[stretching-envelope-variational-dichotomy.md](stretching-envelope-variational-dichotomy.md).
It proves the Euclidean normalization, the concentrating-bubble lower bound, and two exact
functional equivalences. It also identifies a profile-decomposition statement which would close
the matching upper bound.

That profile statement is **not proved here**. The results below therefore do not decide whether
the periodic envelope has a finite maximizer, do not construct or exclude a full stationary
shape, do not control a Navier--Stokes trajectory, do not prove global regularity, and do not
solve the Clay Millennium problem.

Put unambiguously: this packet does not prove global regularity and does not solve the Clay
Millennium problem.

## The two variational problems

For a real compactly supported smooth divergence-free field `W` on `R3`, write

```text
omega = curl W,
e_R(W) = (1/2) integral_R3 |omega|^2 dx,
D_R(W) = integral_R3 |grad omega|^2 dx,
S_R(W) = integral_R3 omega_i omega_j partial_j W_i dx.       (1)
```

Define the Euclidean sharp quotient by

```text
C_R3 = sup {
    |S_R(W)|^4/[e_R(W)^3 D_R(W)^3] :
    0 != W in C_c^infinity(R3;R3), div W=0
}.                                                           (2)
```

On `T_L^3`, use the same functionals, denoted `e_T`, `D_T`, and `S_T`, and the
normalization from the preceding envelope theorem:

```text
e_T(v)=1/2,
M_T(d) = max {S_T(v) : e_T(v)=1/2, D_T(v)<=d},
Phi_T(d) = M_T(d)^4/d^3,       d>=kappa_0^2.                  (3)
```

Theorem 1 of the preceding note gives attainment, positivity, and saturation
`D_T(v)=d` for every cap `d>kappa_0^2`.

### Proposition 1: the Euclidean constant is nontrivial and finite

```text
0 < C_R3 < infinity.                                         (4)
```

Both amplitude scaling `W -> cW` and critical spatial scaling

```text
W_lambda(x)=lambda^(1/2) W(lambda x)                         (5)
```

leave (2) invariant. Indeed, amplitude scaling gives exponents `(2,2,3)` for
`(e_R,D_R,S_R)`, while (5) gives `(0,2,3/2)`.

For finiteness, the Calderon--Zygmund estimate for a divergence-free field and
the three-dimensional Gagliardo--Nirenberg inequality give

```text
|S_R(W)|
 <= ||grad W||_L3 ||omega||_L3^2
 <= C ||omega||_L3^3
 <= C ||omega||_L2^(3/2) ||grad omega||_L2^(3/2)
 = C 2^(3/4) e_R(W)^(3/4) D_R(W)^(3/4).                     (6)
```

Raising (6) to the fourth power bounds (2). Positivity follows from the
compactly supported positive-stretching field constructed in Lemma 2 of the
preceding note. Its dissipation is positive, since a compactly supported field
with zero gradient of its curl and finite enstrophy must vanish.

A compactly supported divergence-free field has zero mean without an extra
hypothesis:

```text
integral_R3 W_i dx = integral_R3 div(x_i W) dx = 0.           (7)
```

Consequently any sufficiently concentrated copy (5) embeds smoothly, without
a cutoff or a mean correction, into a flat torus chart.

## The exact factor of one eighth

### Proposition 2: concentrating bubbles give the sharp lower threshold

The normalization in (3) produces a factor which cannot be dropped:

```text
liminf_(d->infinity) Phi_T(d) >= C_R3/8.                     (8)
```

To prove this, fix a field in (2), reverse its sign if necessary, and use
amplitude invariance to arrange `e_R(W)=1/2` and `S_R(W)>0`. Place

```text
W_lambda(x)=lambda^(1/2)W(lambda(x-x_0))                     (9)
```

inside a torus chart and extend it by zero. For all sufficiently large
`lambda`, exact Euclidean change of variables gives

```text
e_T(W_lambda)=1/2,
D_T(W_lambda)=lambda^2 D_R(W),
S_T(W_lambda)=lambda^(3/2) S_R(W).                           (10)
```

Given a sufficiently large cap `d`, choose
`lambda=sqrt(d/D_R(W))`. The field in (10) is feasible at that cap, so

```text
Phi_T(d)
 >= S_T(W_lambda)^4/d^3
 = S_R(W)^4/D_R(W)^3
 = (1/8) |S_R(W)|^4/[e_R(W)^3 D_R(W)^3].                    (11)
```

Take the lower limit in `d` and then the supremum over `W` to obtain (8).
Thus the Euclidean number matching the normalized periodic envelope is
`C_R3/8`, not `C_R3`. Equivalently,

```text
C_hat_R3 := C_R3/8
 = sup {S_R(W)^4/D_R(W)^3 : e_R(W)=1/2, S_R(W)>0}.           (12)
```

## Exact bounded defect versus an exact lower-order inequality

Put

```text
A = C_R3^(1/4),       a = (C_R3/8)^(1/4) = A 2^(-3/4).       (13)
```

### Proposition 3: bounded-defect equivalence

The following statements are equivalent.

1. There is a finite `B_L>=0` such that every real mean-zero divergence-free
   `v in H2(T_L^3)` satisfies

   ```text
   |S_T(v)|
    <= A e_T(v)^(3/4) D_T(v)^(3/4) + B_L e_T(v)^(3/2).       (14)
   ```

2. The exact leading-order defect is bounded:

   ```text
   sup_(d>=kappa_0^2) [M_T(d)-a d^(3/4)] < infinity.         (15)
   ```

The constants translate exactly. Inequality (14) implies that the supremum in
(15) is at most `B_L 2^(-3/2)`. Conversely, if `K` is the positive part of the
supremum in (15), then (14) holds with

```text
B_L = 2^(3/2) K.                                             (16)
```

For the proof, first apply (14) to a cap maximizer. Its enstrophy is `1/2` and
its dissipation is `d`, which gives

```text
M_T(d) <= A 2^(-3/4)d^(3/4) + B_L 2^(-3/2).                 (17)
```

This is (15). In the other direction, let `v` be nonzero and normalize

```text
w = v/sqrt(2e_T(v)),       e_T(w)=1/2,
d = D_T(w) = D_T(v)/[2e_T(v)].                               (18)
```

Poincare gives `d>=kappa_0^2`. Both `w` and `-w` are feasible at cap `d`, and
`S_T(-w)=-S_T(w)`, hence

```text
|S_T(w)| <= M_T(d) <= a d^(3/4)+K.                           (19)
```

Multiplying by `(2e_T(v))^(3/2)` and using (13) produces (14) and (16).
If `e_T(v)=0`, mean zero and Poincare force `v=0`, so the inequality is
trivial.

This equivalence separates the real analytical burden from normalization:
(14) is not merely the claim that the leading asymptotic constant is sharp.
It is the stronger assertion that the residual after subtracting the exact
leading term stays uniformly bounded.

## The high-dissipation limit versus epsilon-sharp Aubin inequalities

### Proposition 4: epsilon-Aubin equivalence

The upper threshold

```text
limsup_(d->infinity) Phi_T(d) <= C_R3/8                      (20)
```

holds if and only if, for every epsilon>0, there is a finite
`B_(epsilon,L)>=0` such that every admissible periodic `v` satisfies

```text
|S_T(v)|
 <= [A+epsilon] e_T(v)^(3/4) D_T(v)^(3/4)
    + B_(epsilon,L) e_T(v)^(3/2).                            (21)
```

Suppose (20) holds. Taking fourth roots shows that, beyond an
epsilon-dependent cap,

```text
M_T(d)/d^(3/4) <= [A+epsilon]2^(-3/4).                       (22)
```

On the remaining compact interval of caps, continuity and finiteness of
`M_T` bound the defect by a constant. The normalization argument
(18)--(19) then proves (21).

Conversely, apply (21) to a cap maximizer, divide by `d^(3/4)`, and let
`d->infinity`. This gives

```text
limsup_(d->infinity) Phi_T(d) <= [A+epsilon]^4/8.             (23)
```

Letting `epsilon` decrease to zero proves (20). Together with (8), (20) would
therefore give the exact limit `Phi_T(d)->C_R3/8`.

Proposition 4 is weaker than Proposition 3 in a precise way. It allows an
`o(d^(3/4))` defect in `M_T(d)` after the exact leading term, whereas (15)
requires an `O(1)` defect. A qualitative profile decomposition can therefore
close (20) and all inequalities (21) without proving the exact bounded-defect
inequality (14).

## The normalized expanding-torus sequence

Let `d_n->infinity`, and for every `n` choose a positive cap maximizer `v_n`
on `T_L^3`. Thus

```text
e_T(v_n)=1/2,       D_T(v_n)=d_n,       S_T(v_n)=M_T(d_n).    (24)
```

Set `lambda_n=sqrt(d_n)` and define a field on the expanding torus by

```text
V_n(y)=lambda_n^(-1/2) v_n(y/lambda_n),
y in T_(lambda_n L)^3.                                      (25)
```

If `omega_n=curl v_n`, then

```text
Omega_n(y)=curl_y V_n(y)=lambda_n^(-3/2) omega_n(y/lambda_n). (26)
```

The domain volume contributes `lambda_n^3`. Consequently all exponents are
exact:

```text
e(V_n)=1/2,
D(V_n)=1,       lambda_n^(-2)d_n=1,
S(V_n)=d_n^(-3/4) S(v_n)=lambda_n^(-3/2)S(v_n),
Phi_T(d_n)=S(V_n)^4.                                         (27)
```

Equivalently,

```text
||Omega_n||_L2^2=1,       ||grad Omega_n||_L2^2=1.            (28)
```

Thus the upper bound (20) is exactly a concentration-compactness problem for
a bounded solenoidal `H1` vorticity sequence on tori whose sidelengths tend to
infinity. Equation (27) does not itself show spatial concentration or produce
a nonzero Euclidean profile.

## UNPROVED PROFILE-DECOMPOSITION BRIDGE

The following is the smallest profile statement used by the proposed upper-bound
argument. It is a conditional lemma, not a theorem of this packet.

### Conditional Lemma 5

For every expanding-torus sequence satisfying (25)--(28), after passing to a
subsequence there are Euclidean solenoidal vorticity profiles `Omega^(j)`, with
velocities

```text
W^(j) = curl(-Delta)^(-1) Omega^(j),                          (29)
```

and scale/translation parameters such that all of the following hold.

1. The parameters are asymptotically orthogonal, including profiles whose
   scales diverge from one another.
2. Both quadratic quantities decouple in the Pythagorean direction:

   ```text
   sum_j e_j <= 1/2,       sum_j D_j <= 1,
   e_j=(1/2)||Omega^(j)||_L2^2,
   D_j=||grad Omega^(j)||_L2^2.                              (30)
   ```

3. Periodic Biot--Savart/Riesz operators converge to their Euclidean
   counterparts on every extracted profile.
4. The nonlocal cubic functional decouples and the remainder has vanishing
   stretching:

   ```text
   S(V_n) = sum_j S_R(W^(j)) + o(1).                          (31)
   ```

5. Every profile lies in the closure, for both quadratic norms and the cubic
   functional, of compactly supported smooth divergence-free velocities to
   which (2) applies.

These requirements deliberately include more than a scalar Sobolev profile
decomposition. In particular, (31) cannot be replaced by weak convergence of
one profile.

### Conditional consequence and exact algebra

Assume Conditional Lemma 5. From (2) and (31),

```text
limsup_n |S(V_n)|
 <= A sum_j e_j^(3/4)D_j^(3/4).                              (32)
```

No single-profile compactness is needed. Cauchy--Schwarz and the elementary
inequality `sum x_j^(3/2) <= (sum x_j)^(3/2)` give

```text
sum_j e_j^(3/4)D_j^(3/4)
 <= (sum_j e_j^(3/2))^(1/2)(sum_j D_j^(3/2))^(1/2)
 <= (sum_j e_j)^(3/4)(sum_j D_j)^(3/4)
 <= 2^(-3/4).                                                (33)
```

Equations (27), (32), and (33) imply

```text
limsup_n Phi_T(d_n) <= A^4/8 = C_R3/8.                       (34)
```

Because the sequence of caps was arbitrary, the conditional lemma would prove
(20). Proposition 2 would then identify the limit, and Proposition 4 would
give every epsilon-sharp Aubin inequality (21). It would not, without a
quantitative remainder rate, prove the bounded defect (15).

### What the cited results supply, and what they do not

[Okumura, *Profile decomposition in Sobolev spaces and decomposition of integral
functionals II: homogeneous case*](https://arxiv.org/abs/2109.08177) supplies a
homogeneous Sobolev profile framework with dilations, translations, energy
decomposition, and critical-space remainder control. It is an ingredient, but
it is not stated for this simultaneous expanding-torus, solenoidal-vorticity,
periodic-to-Euclidean Biot--Savart problem and does not establish the bridge.

[Wang and Yang, *Decomposition of vector-valued divergence free Sobolev functions
and shape optimization for stationary Navier--Stokes equations*](https://arxiv.org/abs/math/0510669)
supplies divergence-free Sobolev partitions and the relevant compactly
supported solenoidal density result on domains. It is also an ingredient, not
a proof of the scale/translation profiles or the nonlocal cubic decoupling in
(31).

Adapting those ingredients requires a new argument for all five clauses of
Conditional Lemma 5. This packet does not claim that either cited paper already
contains that adaptation.

## Why the direct fixed-partition proof loses the sharp constant

A standard fixed partition of unity does not by itself prove either (14) or
(21). There are several separate obstructions.

First, multiplying a solenoidal velocity by a cutoff destroys divergence
freedom:

```text
div(chi W)=grad chi dot W.                                    (35)
```

Localizing vorticity has the same problem. A vector-potential localization or
a Bogovskii-type correction can restore the constraint, but its boundary and
derivative errors must be controlled simultaneously in enstrophy, dissipation,
and stretching.

Second, the leading terms have incompatible partition powers. Cubic
reconstruction asks for `sum_j chi_j^3=1`, while the two quadratic norms carry
`sum_j chi_j^2`. At a two-chart equal overlap, cubic normalization forces

```text
chi_1=chi_2=2^(-1/3),       chi_1^3+chi_2^3=1,
chi_1^2+chi_2^2=2^(1/3)>1.                                  (36)
```

Thus the naive localized estimate already inflates the quadratic bookkeeping
before correction errors are counted. If instead `sum_j chi_j=1` and one uses
linear vector-potential localization so that `sum_j W_j=W`, then
`S(sum_j W_j)` contains cross terms and is not `sum_j S(W_j)`.

Third, stretching is nonlocal when written in vorticity variables:

```text
grad W = Riesz[Omega].                                        (37)
```

Spatial separation alone must therefore be paired with operator convergence
and cross-interaction estimates. A local sharp inequality applied independently
on fixed charts does not supply those estimates.

These facts do not rule out a sequence-adapted mesoscopic localization. Such a
construction could plausibly tolerate an arbitrarily small leading loss and
prove (21). But a fixed positive loss cannot be absorbed into the lower-order
term at arbitrarily large `D`, and an epsilon-dependent argument supplies no
`O(1)` rate for (15). This is the exact distinction between the presently
accessible high-dissipation target and the stronger bounded-defect target.

## Established and open conclusions

The unconditional content of this note is:

1. the definition (2) has `0<C_R3<infinity`;
2. the normalized torus envelope satisfies the bubble lower bound (8);
3. the exact lower-order inequality (14) is equivalent to bounded defect (15);
4. the high-dissipation upper bound (20) is equivalent to the family of
   epsilon-sharp inequalities (21);
5. the expanding-torus reduction and the algebra after the conditional profile
   lemma are exact.

The upper bound (20), the exact limit, the bounded defect, and Conditional
Lemma 5 remain open in this packet. In particular, none of these reductions
proves finite attainment of the envelope, full stationarity, dynamics,
regularity, or blowup exclusion.
