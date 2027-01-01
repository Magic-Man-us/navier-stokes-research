# Oriented logarithmic variation and the three-jet heat-layer frontier

## Exact scope

This packet changes the temporal question left by B34. A pointwise bound on
`|partial_theta log J_q|` is stronger than necessary because it charges harmless decay and growth
equally. The reverse-Holder estimate P1 only needs to prevent the value at the center from having
risen too far above its recent past. The exact scalar lemma below therefore uses the **positive
Jordan variation** of `log J_q` on the backward half-window.

The second result returns to B34's actual smooth Navier--Stokes initial data. Exact Fourier Taylor
recursion proves that the first three resolution-normalized jets of `log J_3` agree with one
parabolic heat-layer profile. This is stronger evidence than the single B34 derivative, but it is
still finite-jet information. It does not prove uniform convergence to the proposed profile on an
interval, the variation bound required by the scalar lemma, P1, a weak chain rule, continuation,
global regularity, or the Clay Millennium problem.

## A one-sided variation theorem implying P1

Let `J in AC([theta-h,theta+h])` take values in `(0,infinity)` and put

```text
V_+(theta,h)
 :=integral_(theta-h)^theta ((log J)_s)_+ ds.               (1)
```

For every `r in [theta-h,theta]`, absolute continuity gives

```text
log J(theta)-log J(r)
 =integral_r^theta (log J)_s ds
 <=V_+(theta,h).                                           (2)
```

Exponentiating, squaring, and integrating (2) over the backward half-window proves

```text
boxed:
J(theta)^2
 <=exp(2V_+(theta,h)) h^(-1)
   integral_(theta-h)^theta J(r)^2 dr.                     (3)
```

Consequently, if `h=c_0q^(-2)` and

```text
V_+(theta,c_0q^(-2))<=V_0,                                (4)
```

then the centered P1 estimate follows immediately:

```text
J(theta)^2
 <=[exp(2V_0)/c_0] q^2
   integral_(theta-c_0q^(-2))^(theta+c_0q^(-2)) J(r)^2 dr. (5)
```

On the B30 eligible region where `sigma>0` and `Gamma_q>0`, one has `J_q=Gamma_qQ>0`, so (1) is
well-defined. More generally the same argument applies to `|J_q|` on any nonvanishing sign
component. Zeros and switches between chart components require a separate trace or restart
statement.

This criterion is strictly more tolerant than pointwise temporal Bernstein. Arbitrarily large
negative values of `(log J)_theta` contribute nothing to the backward positive variation. Large
positive rates are also allowed if their integrated logarithmic gain stays bounded. The time
problem for this sufficient route is therefore residence time or one-sided BV, not two-sided
derivative size.

There is an equivalent forward statement. Controlling

```text
V_-(theta,h)
 :=integral_theta^(theta+h) ((log J)_s)_- ds                (6)
```

controls the value at `theta` by the future half-window. This orientation does charge an initial
rapid decay, but only through its total logarithmic drop rather than its instantaneous rate.

## Why signed variation and record times are insufficient

A net endpoint change cannot replace (1). Fix `A_m=2^m` and set

```text
q_m=A_m^2,       h_m=A_m^(-4),
w_m=A_m^(-8),    epsilon_m=A_m^(-4).                      (7)
```

On `[-h_m,h_m]`, let `psi_m` be the triangular absolutely continuous bump supported on
`[-w_m,w_m]`, with value one at zero, and define

```text
J_m=epsilon_m+(A_m-epsilon_m)psi_m.                       (8)
```

Both endpoints equal `epsilon_m`, so the net logarithmic change is exactly zero. Direct
integration gives

```text
integral J_m^2
 =2(h_m-w_m)epsilon_m^2
  +(2w_m/3)(A_m^2+A_mepsilon_m+epsilon_m^2).              (9)
```

Hence

```text
q_m^2 integral J_m^2=O(A_m^(-2)),
J_m(0)^2=A_m^2.                                           (10)
```

The centered reverse-Holder ratio diverges even though the signed endpoint change vanishes. The
positive and negative logarithmic variations are both `log(A_m/epsilon_m)=5log A_m`; cancellation
between them destroys the information P1 needs. Smoothing the two corners of `psi_m` on smaller
subintervals preserves (10), so the example is not a corner artifact. It is a scalar example, not
a Navier--Stokes trajectory or cascade.

A backward record high has the same defect: it constrains past values from above, not from below,
and permits a rise in a terminal layer much shorter than `q^(-2)`. A backward record minimum does
give (5) with constant `1/c_0`, but dangerous positive-stretching epochs are not known to occur at
such minima.

## Exact Taylor recursion for the B34 family

Use the physical dimensionless field `x=u/nu` and the viscous time `theta`, so

```text
x_theta=N(x)-Lambda x,       N(x)=B(x,x),
B(a,b)=P_Leray(a cross curl b).                           (11)
```

Let `x(theta)=sum_(m>=0)x_m theta^m`. Exact differentiation of (11) gives the coefficient
recursion

```text
x_(m+1)
 ={sum_(i+j=m)B(x_i,x_j)-Lambda x_m}/(m+1).              (12)
```

All coefficients of B34's rational initial field remain Gaussian-rational Fourier fields. For
the first five coefficients, literal convolution gives support sizes

```text
|supp x_0|,...,|supp x_4|=10,38,130,358,812,              (13)
```

independent of `n>=9`. The smaller admissible indices have a few accidental support collisions but
obey the same recursion and asymptotic formulas. This finite support is why the three-jet
calculation is an exact oracle
rather than a floating simulation.

Define the physical scalars

```text
X=||Lambda^(1/2)x||_2^2,        P=||Lambda x||_2^2,
T=(Lambda x,N(x))_2,
E_3=(1/2)||P_3x||_2^2,          F_3=(P_3x,P_3N(x))_2,
delta_3=2E_3/X-F_3/T.                                    (14)
```

The B33 physical identity reduces the positive centered signal, up to a constant independent of
`theta`, to

```text
log J_3
 =log T+(1/4)log P-(5/4)log X+log delta_3.                (15)
```

Taylor convolution of (12) computes every coefficient in (14). For any positive scalar series
`A=sum A_m theta^m`, the coefficients `r_m` of `A'/A` obey

```text
r_m={(m+1)A_(m+1)-sum_(i=1)^m A_i r_(m-i)}/A_0,
(log A)^(m+1)(0)=m! r_m.                                 (16)
```

Applying (16) to the four terms of (15), with the exact B34 factors

```text
a_n=(n^2-1)/(n^2+1),             b_n=2/(n^2+1),           (17)
```

gives the following leading ledger for `k=1,2,3`:

```text
P_n(0)=1324+O(n^(-2)),
P_n^(k)(0)=672(-2)^k n^(2k)+O(n^(2k-2)),

(log X_n)^(k)(0)=O(n^(2k-2)),
(log T_n)^(k)(0)=O(n^(2k-2)),
(log delta_(3,n))^(k)(0)=O(n^(2k-2)).                    (18)
```

Here `1324=4*331`. The leading line comes only from the original isolated pair: its coefficient is
`b_n`, its raw palinstrophy is `168n^4b_n^2`, and each linear heat differentiation contributes
`-2n^2`. In the complete supports generated by (12), every term containing a nonlinear operation
loses at least one heat-order factor. Hermitian pairing of the `+n` and `-n` supports cancels the
remaining odd power, so the scalar remainder loses at least `n^2`. The high contribution to `X`
starts two powers lower, and support separation forces every high contribution to `T,E_3,F_3` to
contain either a sideband or a nonlinear return. Exact collection of those finitely many terms
gives the second group of bounds in (18). The regression records the raw palinstrophy ledger and
all three lower-order logarithmic groups separately; it does not infer the limits merely from
three decreasing numerical errors.

Substitution into the exact logarithmic recurrence (16) proves

```text
n^(-2) (log J_3)_theta(0)       ->-84/331,
n^(-4) (log J_3)_(theta theta)(0)->27384/109561,
n^(-6) (log J_3)_(theta theta theta)(0)
                                  ->273840/36264691.       (19)
```

The signs use the forward-`theta` convention in (11). The first line reproduces B34 independently;
the next two lines are new exact constraints on any proposed short-time profile.

## The candidate heat layer and its truth boundary

Put `s=n^2theta`. At the level selected by the three exact jets, the high coefficient solves

```text
h_s=-h,             h(0)=2,                               (20)
```

while the low base is frozen. Its limiting raw palinstrophy is

```text
P_infinity(s)=4(163+168exp(-2s)).                         (21)
```

All other logarithms in (15) are lower order at each fixed derivative order represented in (18).
The resulting candidate logarithmic layer is

```text
L(s)=(1/4)log[(163+168exp(-2s))/331].                     (22)
```

Direct differentiation of (22) at zero gives exactly the three numbers in (19). It also predicts

```text
L(infinity)-L(0)=(1/4)log(163/331),
exp(L(s))>= (163/331)^(1/4).                              (23)
```

Thus the candidate converts the order-`n^2` negative initial rate into an order-one drop across an
order-`n^(-2)` layer, with a nonzero limiting background. If the actual trajectories converged to
(22) strongly enough on fixed `s` intervals and then stayed uniformly comparable to the B13 base,
the B34 family would support rather than refute P1.

At the launch time this comparison uses the forward negative-variation form (6), because a full
backward window is unavailable. An interior theorem would instead use (1), while a restarted weak
construction would need an explicit trace convention.

That interval statement is **not proved by finite jets**. A proof still needs:

1. a rescaled Duhamel bootstrap controlling the primary high pair, its near-high sidebands, and
   nonlinear returns uniformly for fixed `s` intervals;
2. uniform persistence of `T>0` and `delta_3>0`, so every logarithm in (15) remains valid;
3. a uniform remainder estimate strong enough to control logarithmic derivative in `L^1_s` (an
   `H^1_s` estimate would suffice), together with the denominator floors needed to pass from field
   convergence to Jordan variation;
4. a two-regime bridge from the fast layer to the fixed `q=3` P1 window: a common strong lifespan
   and uniform bound through `c_0/9`, fixed-`s` Duhamel control up to a large `S`, matching at
   `S/n^2`, and uniform stability/comparability to the B13 base with positive `T,delta_3` floors
   through the remaining interval. Only then does a fixed-window lower bound for the actual `J_3`
   mass follow.

These are exactly the obligations that distinguish a heat-layer candidate from an integrated
temporal theorem. The earlier B25 principal heat absorption result and its nonlinear annular
extension show the same structural boundary: heat correlation is favorable, while nonlinear
promotion needs relative source-to-signal coherence. They cannot be applied directly here because
their uniform `H^(3+sigma)` hypothesis fails for the B34 wave, whose norm at that order grows like
`n^(1+sigma)`. B35 instead needs the support-separated modewise bootstrap above. Neither finite
Taylor jets nor additive smoothing supplies the relative lower envelope.

## The remaining Navier--Stokes obstruction

No standard energy monotonicity controls (1). For any finite Fourier field `w` with nonzero
cutoff flux `Phi_q(w)`, the finite-cutoff energy at initial data `cw` satisfies

```text
(E_q(cw))_t=c^3Phi_q(w)-nu c^2L_q(w).                    (24)
```

Because `N(-w)=N(w)`, replacing `w` by `-w` reverses `Phi_q` and leaves `L_q` unchanged. At large
`c`, actual smooth initial data therefore realize both signs of the finite-shell energy derivative.
The total kinetic energy is monotone but is too coarse to control `log J_q`, which also contains
stretching and the centered kinetic gap.

A sharp sufficient next theorem would be a cutoff-uniform bound on the backward positive Jordan
variation of `log J_q` over eligible parabolic windows, or an equivalent residence-time estimate
stable under the needed limiting process. Such a theorem would imply P1 by (5), but it is not
necessary for arbitrary scalar signals already satisfying P1. It is not a consequence of B34,
the global energy inequality, finite-shell energy, or the three-jet heat signature, and it is not
asserted here.
