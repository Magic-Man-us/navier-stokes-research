# Aggregate raw history has an additive finite-window observability bound

## Exact scope

The principal raw heat history is positive in every orthogonal frequency component. Combining a
finite set of components before estimating the scalar therefore removes interband cancellation
from the principal term. The nonlinear comparison can also be made with absolute field
remainders; it does not require division by the base high-block norm.

This note proves that finite direct-sum theorem with explicit constants and inverts the resulting
quadratic inequality. It also records the exact boundary of the construction. The windowed
aggregate scalar is a transported, base-horizontal, low-pass observation. It is not automatically
the physical total scalar `H_theta`. Controlling the high complement, the transport/projector
mismatch, and the physical scalar history remain separate obligations. The result proves no
continuation or regularity theorem and does not solve the Clay Millennium problem.

All field norms and inner products below are enstrophy norms.

## Finite direct-sum theorem

Let `J` be finite and let

```text
E_J=direct_sum_(j in J) E_j,          Lambda_J=direct_sum_(j in J) Lambda_j
```

be an orthogonal Hilbert direct sum. Assume each `Lambda_j` is nonnegative and self-adjoint and
that

```text
0<=Lambda_j<=K_*^2 I,                 K_*>0.                         (1)
```

Fix `c>0`, `kappa>0`, and the common parabolic window

```text
T=c/K_*^2.                                                        (2)
```

For a base field `g=(g_j)_(j in J)` put

```text
G=||g||_(E_J),                      a(s)=exp(-s Lambda_J)g.         (3)
```

Suppose the actual transported covector and base-horizontal material velocity have the additive
decompositions

```text
bar h(s)=a(s)+r(s),                  q(s)=kappa a(s)+z(s),           (4)
```

and the absolute remainder bounds

```text
||r||_(Linf E_J)+K_*||r||_(L2 E_J)<=R,
||z||_(Linf E_J)+K_*||z||_(L2 E_J)<=Z.                             (5)
```

No lower bound on `G`, and no relative estimate of `R/G` or `Z/G`, is assumed. Define the scalar
component records and their aggregate by

```text
m_j(s)=(bar h_j(s),q_j(s))_(E_j),
M_J(s)=sum_(j in J)m_j(s)=(bar h(s),q(s))_(E_J),
mathcal M_J=||M_J||_(L2(0,T)).                                    (6)
```

The ideal raw heat history is

```text
M_J^0(s)=kappa||a(s)||_(E_J)^2
        =kappa sum_(j in J)||exp(-s Lambda_j)g_j||_(E_j)^2.        (7)
```

Every summand in (7) is nonnegative. There are no cross terms in the orthogonal direct sum and no
intercomponent cancellation in the ideal scalar.

Set

```text
beta(c)=(1/2)sqrt(1-exp(-4c)).                                    (8)
```

The spectral upper edge in (1) gives

```text
M_J^0(s)>=kappa exp(-2K_*^2s)G^2.
```

Squaring and integrating on (2) yields the exact uniform lower bound

```text
||M_J^0||_L2^2
 >=kappa^2 G^4 integral_0^T exp(-4K_*^2s) ds
 =kappa^2 beta(c)^2 G^4/K_*^2,

||M_J^0||_L2>=kappa beta(c)G^2/K_*.                       (9)
```

The constant is sharp under only (1): equality holds when the spectral measure of `g` is
concentrated at `Lambda=K_*^2`.

## Absolute nonlinear error and the quadratic inverse

Expanding (4) without normalizing by `G` gives

```text
M_J-M_J^0=(a,z)_(E_J)+kappa(r,a)_(E_J)+(r,z)_(E_J).               (10)
```

The heat semigroup is contractive, so `||a||_Linf<=G`. Cauchy--Schwarz and (5) then give

```text
||M_J-M_J^0||_L2
 <=G||z||_L2+kappa G||r||_L2+||r||_Linf||z||_L2
 <=[(Z+kappa R)G+R Z]/K_*.                                      (11)
```

Write

```text
A=Z+kappa R,                         B=R Z.                       (12)
```

The reverse triangle inequality and (9)--(11) prove the additive observability estimate

```text
mathcal M_J>=[kappa beta(c)G^2-A G-B]/K_*.                        (13)
```

The right side may be negative for a weak base signal; (13) remains true and makes no artificial
relative-coercivity claim. Rearranging gives

```text
kappa beta(c)G^2-A G-[B+K_* mathcal M_J]<=0.
```

Since `kappa beta(c)>0` and `G>=0`, the admissible interval is bounded by the positive root:

```text
G
 <=[A+sqrt(A^2+4 kappa beta(c)(B+K_* mathcal M_J))]
    /[2 kappa beta(c)].                                           (14)
```

Thus an absolute remainder estimate and the aggregate record give a finite, explicit upper bound
on the direct-sum base size. There is no hidden smallness condition in (14).

If the two field remainders have one common scale,

```text
R=Z=epsilon,
```

then `A=(1+kappa)epsilon`, `B=epsilon^2`, and (14) becomes

```text
G
 <=[(1+kappa)epsilon
    +sqrt((1+kappa)^2 epsilon^2
          +4 kappa beta(c)(epsilon^2+K_* mathcal M_J))]
    /[2 kappa beta(c)].                                           (15)
```

At `epsilon=0`, this reduces to

```text
G<=sqrt(K_* mathcal M_J/[kappa beta(c)]).                          (16)
```

The constants do not depend on the number of summands because `R` and `Z` in (5) are direct-sum
field norms. Bounds supplied separately for each band must first be summed in those norms; a
cardinality factor cannot be discarded.

## Complete low-pass partition corollary

Let `{Delta_j:j in J}` be an orthogonal Fourier partition of every nonzero mode with
`|k|<=K_*`, not merely a selected annular essential window, and put

```text
P_*=sum_(j in J)Delta_j.
```

At a base time `theta_0`, let `Pi_s^S` be sphere parallel transport back to the base point and
keep `R_0=R_(v(theta_0))` fixed. For

```text
bar h_j(s)=Delta_j Pi_s^S h(theta_0+s),
q_j(s)=Delta_j R_0 Pi_s^S W(theta_0+s),                            (17)
```

orthogonality and completeness give

```text
M_J(s)
 =sum_(j in J)(bar h_j(s),q_j(s))_E
 =(P_*Pi_s^S h(theta_0+s),P_*R_0Pi_s^S W(theta_0+s))_E.            (18)
```

This is exactly the transported, base-horizontal low-pass scalar pairing. There is no unobserved
band inside the low window and no Fourier cross term to estimate. In the ideal heat part, all
summands in (7) are nonnegative, so there is no internal low/window cancellation. Formula (11)
controls the actual departure additively instead of imposing a relative hypothesis band by band.

The statement must not be relabeled as a bound for the physical total scalar. Write

```text
h_s=h(theta_0+s),                       W_s=W(theta_0+s),
H_theta(theta_0+s)=(h_s,W_s)_E.
```

With `P_>*=I-P_*`, define

```text
Tail_>(s)=(P_>*h_s,P_>*W_s)_E,

Xi_tr/pr(s)
 =(P_*h_s,P_*W_s)_E
  -(P_*Pi_s^S h_s,P_*R_0Pi_s^S W_s)_E.                            (19)
```

The orthogonal Fourier splitting gives the exact reduction

```text
H_theta(theta_0+s)=M_J(s)+Tail_>(s)+Xi_tr/pr(s).                   (20)
```

Thus a complete low-pass partition removes internal omissions; comparison with the physical
scalar leaves only the `|k|>K_*` tail and the transport/projector mismatch. But (20) is a
reduction, not closure. Uniform bounds on both terms in (19), and a useful bound on the physical
scalar history itself, are still independent requirements.

## Exact rational-circle obstruction to relative coercivity

The absence of a relative assumption in (5) is essential, not cosmetic. On the exact rational
circle set

```text
gamma(s)=((1-s^2)/(1+s^2), 2s/(1+s^2)),
||gamma(s)||^2=1.                                                   (21)
```

Let the second coordinate be the observed high component,

```text
x(s)=2s/(1+s^2).
```

For any heat rate `lambda>0`, it solves the forced linear equation

```text
x'(s)+lambda x(s)=f_lambda(s),

f_lambda(s)
 =2(1-s^2)/(1+s^2)^2+2 lambda s/(1+s^2).                           (22)
```

Exactly,

```text
x(0)=0,                    f_lambda(0)=2.
```

For the rational sample `s=1/2` and `lambda=3`,

```text
gamma(1/2)=(3/5,4/5),      x'(1/2)=24/25,
f_3(1/2)=84/25,            x(1/2)^2=16/25.                        (23)
```

Consequently, for every `T>0` and every finite `eta`,

```text
||x-exp(-lambda s)x(0)||_(Linf(0,T))>eta|x(0)|=0.                  (24)
```

The forcing creates a component linearly from a zero base component while the trajectory stays
on an exact unit circle. Two copies have a positive raw high pairing `x(s)^2`. This is the
smallest exact model of the source-to-zero-signal obstruction: additive control remains meaningful,
but relative coercivity against the base high norm is impossible.

The B23 Fourier certificate realizes the same mechanism in the normalized Navier--Stokes algebra.
For its first common-fiber field,

```text
P_>21 h(theta_0)=P_>21 W(theta_0)=0,
```

while the two exact material derivatives have 26 signed modes above shell `21` and

```text
(P_>21 h_theta,P_>21 W_theta)_E
 =1331487386163356112197071939840000
  /6478882259436382570707933
 >0.                                                               (25)
```

Smooth Taylor expansion therefore gives

```text
(P_>21 h(theta_0+s),P_>21 W(theta_0+s))_E
 =s^2(P_>21 h_theta,P_>21 W_theta)_E+O(s^3)>0                      (26)
```

for all sufficiently small positive `s`. The base high norm is exactly `G=0`. In (10), the
generated high scalar belongs to the additive remainder pairing `(r,z)`; (13) correctly supplies
no positive base-signal lower bound there. The B23 state rules out deriving a uniform relative
estimate from absolute smoothing alone. It does not obstruct the absolute theorem or the complete
low-pass reduction above.

## What remains open

To turn (14) into a trajectory theorem, one would still have to prove, uniformly at a dynamically
chosen `K_*`:

1. the additive decompositions (4)--(5) on the required common parabolic window;
2. bounds for both complement terms in (19);
3. a physical identity or inequality that makes the measured total `H_theta` history useful;
4. low-frequency quotient nondegeneracy and all continuation hypotheses.

The theorem removes the per-band source-to-signal denominator and ideal scalar cancellation. It
does not supply these remaining estimates.
