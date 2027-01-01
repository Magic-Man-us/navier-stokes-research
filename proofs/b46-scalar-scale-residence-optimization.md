# Exact scalar-scale optimization of the B47 residence

## Result and boundary

B47 fixed the vertical scalar scale at `1/100` and certified a rational residence. The same
Wiener architecture can be optimized because the B46 trajectory is 2D3C and the passive-scalar
equation is exactly linear in the scalar amplitude.

Use the positive rational scale

```text
lambda_c=4215553/125000000000.                            (1)
```

For this fixed packet, every B47 sign and P2 conclusion holds on

```text
0<t<=tau_*,
S_*=L^2 tau_*=9*10^(-48),
q^2 tau_*=1.44*10^(-46)=16 S_*.                         (2)
```

This is exactly `90,000` times B47's promoted parabolic residence. The exact admissible gamma
window is larger, approximately `9.631009114675299*10^(-48)` in the `L^2t` clock.

The optimization changes only a nonzero scalar amplitude. It preserves the
fixed B46 support graph, the conic balance `Q=0`, cutoff cleanliness, the depth-three distance,
and the nonzero terminal third jet. It is no centered-P1 theorem, no continuation criterion,
no weak-solution theorem, and no parabolic Morrey theorem. It does not solve the Clay problem.

## Exact scale variable and P2 domain

Put

```text
y=lambda^2.                                               (3)
```

The scalar/base enstrophy ratio is

```text
z(lambda)=c_z y,

c_z=2201120019783493430492263817854531
    /43755909113197163310188838438387777777962.           (4)
```

For the two launch shells, `D/L^2=(10+65z)/(1+z)`. Strict `eta=1` P2 itself is exactly `z<6/49`
and permits `z=0`. Within the imposed `lambda>0` domain, it is equivalent to

```text
0<z<6/49.                                                 (5)
```

The regression's input model requires the canonical positive representative `lambda>0` and
rejects `z>=6/49`. If a signed scalar multiplier is considered outside that API, all physical
functionals below depend on `lambda^2`, while the Wiener estimate uses

```text
W_8(lambda b_0)=|lambda| W_8(b_0).                       (6)
```

Thus the negative representative gives the same certificate.

At (1),

```text
z=
39115855355897334193957096763314756963821760579
/683686079893705676721700600599809027780656250000000000000000000
<6/49.                                                    (7)
```

## Why balance, graph distance, and the terminal survive

Multiplying the scalar by nonzero `lambda` does not change its Fourier support. The complete
signed coupling graph and all determinant tests are consequently identical to B46. The balanced
form is quadratic in the scalar, so

```text
Q(lambda b_0)=lambda^2 Q(b_0)=0.                         (8)
```

The passive-scalar equation is linear. Hence every scalar trajectory jet, including the terminal
third jet, is multiplied by `lambda/(1/100)`. Since (1) is nonzero, the terminal remains nonzero
and still first appears at order three.

## Polynomial dependence of the B47 majorant

The base, its decay, and every operator constant `C_m` are independent of `lambda`. The common
scalar Wiener cap is linear in `|lambda|`; therefore every quadratic scalar bound is linear in
`y`. For each time derivative order `j<=3`, the exact majorants have the form

```text
E_j^*=e_(j,0)+e_(j,1)y,
X_j^*=x_(j,0)+x_(j,1)y,
P_j^*=p_(j,0)+p_(j,1)y,
T_j^*=t_(j,1)y,
F_j^*=f_(j,1)y.                                         (9)
```

All displayed coefficients are positive except for the structural zero coefficients. The
regression reconstructs them from B47's exact `W_8` jet recurrence rather than fitting floating
samples. Binomial convolution in time and ordinary polynomial convolution in `y` then give

```text
G_3^*(y)=y(g_1+g_2y),
H_3^*(y)=y(C+D y+E y^2),        C,D,E>0.                 (10)
```

Here `G=2TE_q-F_qX` and `H=P G-X^2T`; the majorants use plus signs after absolute values.

## The gamma window is exactly unimodal

At launch, `T_ss=t y` and `G_ss=2E_q t y`. For the pure horizontal one-shell base,

```text
2E_q P_v-X_v^2=0.                                       (11)
```

Writing `X=X_v+x_sy` and `P=P_v+p_sy` therefore cancels the order-`y` term in `H_ss` and yields

```text
H_2(y)=A y^2-B y^3,                    A,B>0.             (12)
```

Combining (10) and (12), the admissible gamma residence is

```text
W_gamma(y)=(3/2)y(A-B y)/(C+D y+E y^2).                 (13)
```

The factor `A-By` stays positive throughout P2; in shell-ratio variables it is proportional to
`9/2-z`, while P2 requires only `z<6/49`.

The positive factor `3/2` does not affect the optimizer. Direct differentiation reduces the sign
of `W_gamma'` to the quadratic

```text
AC-2BC y-(AE+BD)y^2.                                    (14)
```

Its constant coefficient is positive and both remaining coefficients are negative. It is
strictly decreasing for `y>0`, so it has exactly one positive root. Exact rational evaluation
brackets the corresponding positive scale by

```text
3372442388789/10^17
 < lambda_*
 <337244238879/10^16.                                   (15)
```

The expression in (14) is positive at the left endpoint squared and negative at the right
endpoint squared. Numerically only,

```text
lambda_*=0.0000337244238878922002015456999... .          (16)
```

Thus (13) increases before this point and decreases after it throughout the strict P2 domain.

## Why this also optimizes the full minimum certificate

Let the five B47 windows be indexed by `i`. Pointwise,

```text
min W_i(y)<=W_gamma(y).                                  (17)
```

It remains to show that another window does not cut below gamma at (15). The moment and stretching
windows are constant. The signal window has the form `constant/(g_1+g_2y)` and decreases, while
the P2 window is a positive affine numerator divided by a positive affine denominator and also
decreases.

Using the upper endpoint of (15), exact rational comparisons give

```text
W_gamma(lambda_*) <10^(-46),
W_moment          >10^(-18),
W_stretching      >10^(-31),
W_signal          >10^(-32),
W_P2              >10^(-6).                             (18)
```

Therefore gamma is the active window at the unique real maximizer. Equation (17) then proves that
this point globally maximizes the full minimum-certificate architecture, not merely the gamma
factor in isolation.

## Exact candidate ledger

At the rational candidate (1), exact arithmetic gives

```text
window                 value, approximately

moment                 3.054623348424e-18
stretching             6.277723000527e-31
signal                 5.879852195442e-32
gamma                  9.631009114675e-48
P2                     1.827130576603e-5.                (19)
```

Gamma is active, and the simple promoted value `S_*=9*10^(-48)` lies strictly below it. Taylor's
argument from B47 therefore proves `T>0`, `G>0`, `H>0`, `Gamma>1`, strict P2, and positive `B_q`
and `J_q` on the entire punctured interval in (2).

This is an optimization of one conservative proof architecture for one smooth 2D3C packet. It
does not establish a universal residence law or any Navier--Stokes regularity theorem.
