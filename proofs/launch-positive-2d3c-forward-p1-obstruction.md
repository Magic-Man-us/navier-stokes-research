# A launch-positive 2D3C family obstructs forward endpoint P1

## Exact scope

This packet constructs actual smooth Navier--Stokes trajectories whose launch state has positive
stretching and positive fixed-cutoff kinetic gap, whose entire common forward window satisfies
P2, but whose division-free forward-P1 ratio diverges. It therefore rules out a universal
one-sided launch or starting-epoch extension of P1 based only on launch eligibility and
full-window P2.

It does **not** refute B30's literal P1 statement. B30 uses a symmetric window centered at an
interior time and explicitly leaves endpoint and bank-switch windows to a separate one-sided or
restart lemma. Nor does this packet prove that stretching and the gap remain positive throughout
the full forward window. The family approaches the boundary of the positive chart, so it does not
challenge a theorem restricted by a uniform positive stretching-efficiency floor. No centered
P1 counterexample, blowup, continuation theorem, global-regularity theorem, or solution of the
Clay Millennium problem is claimed.

Work at unit viscosity with

```text
u_theta=N(u)-Lambda u,             N(u)=P_Leray(u cross curl u).       (1)
```

For a fixed sharp cutoff use

```text
X=||Lambda^(1/2)u||_2^2,           P=||Lambda u||_2^2,
T=(Lambda u,N(u))_2,               D=P/X,
E_q=(1/2)||P_qu||_2^2,             F_q=(P_qu,P_qN(u))_2,
delta_q=2E_q/X-F_q/T,              B_q=2TE_q/X-F_q,
J_q=P^(1/4)X^(-5/4)B_q.                                      (2)
```

At `T!=0`, `B_q=T delta_q`. B33's exact physical identity gives

```text
X R_q=B_q,                 D^(1/4)R_q=J_q,                  (3)
```

so the division-free physical signal is exactly the B30 signal on the positive launch chart. It
remains defined later without dividing by `T`.

## Exact launch family

For `n>=5`, put

```text
p=(0,1,0),       k=(n,n,0),       ell=(-n,1-n,0),
lambda_n=|ell|^2=2n^2-2n+1.                                (4)
```

Define the positive Fourier coefficients

```text
hat u_n(p)=(1,0,0),
hat u_n(k)=n^(-3)(-n,n,n),
hat u_n(ell)=i n^(-3)(n-1,-n,-n),                           (5)
```

and impose Hermitian symmetry. Every coefficient is transverse. The field is independent of the
third spatial coordinate, all its `x` frequencies lie in `n Z`, and it is genuinely 2D3C because
the vertical component is nonzero.

Let `u_0` be the shear supported at `+-p`. Exact orthogonality gives

```text
||u_n-u_0||_2^2
 =(12n^2-4n+2)/n^6<12/n^4,

||u_n-u_0||_(Hdot^1)^2
 =(24n^4-20n^3+18n^2-8n+2)/n^6<24/n^2.                    (6)
```

Thus `u_n->u_0` strongly in inhomogeneous `H^1`. Direct rational convolution gives

```text
X_n=2+12/n^2+2lambda_n/n^4+2lambda_n^2/n^6,
P_n=26+2lambda_n^2/n^4+2lambda_n^3/n^6.                   (7)
```

In particular

```text
2<X_n<3,                   26<P_n<50,                   D_n<25. (8)
```

Fix an integer cutoff `q>=1`, and then take `n>q`. The cutoff contains `p` and excludes the high
pairs. The complete nonlinear convolution yields

```text
E_q=1,
T_n=2(2n-1)/n^3>0,
F_(q,n)=2(2n-1)/n^5=T_n/n^2,
delta_(q,n)=2/X_n-1/n^2>47/75.                             (9)
```

Therefore `B_(q,n)=T_n delta_(q,n)>n^(-2)` and the launch lies in the strict positive chart. From
(2), (8), and (9),

```text
boxed:
J_(q,n)(0)^4>26/(243n^8),
J_(q,n)(0)^2>sqrt(26/243)n^(-4)>5/(27n^4).                 (10)
```

At `n=5`, an absolute regression fixes every factor and power:

```text
X=44162/15625,                P=628142/15625,
delta_q=368544/552025,        B_q=6633792/69003125,

J_q(0)^4
 =23759389272205021847055860367360000
  /1247867976408627875684848257060425517121.               (11)
```

## Invariant high-frequency decay for the actual solutions

The initial `H^2` norms are uniformly bounded by (6)--(8). Standard local theory gives a common
interval `[0,H]` and bound `M`. Independence of the third coordinate and the `x`-frequency
sublattice `n Z` are invariant under the heat operator, convolution, and Leray projection.

Let `Pi_0` be `x` averaging and split the actual solution as

```text
u_n=L_n+h_n,             L_n=Pi_0u_n=(U_n(y,theta),0,W_n(y,theta)). (12)
```

Incompressibility forces the middle component of `L_n` to vanish, and `N(L_n,L_n)=0`. Put
`G_n=||h_n||_2^2`. Projecting (1) onto nonzero `x` frequencies and pairing with `h_n` gives the
exact identity

```text
(1/2)G_n'+||grad h_n||_2^2
 =-integral (h_n)_i(h_n)_j partial_j(L_n)_i.                (13)
```

The common `H^2` bound and the one-dimensional embedding for `L_n` give
`||grad L_n||_infinity<=K_M`. Every nonzero `x` frequency has magnitude at least `n`, so

```text
||grad h_n||_2^2>=n^2G_n.                                  (14)
```

For `n^2>=2K_M`, equations (13)--(14) imply

```text
boxed:
G_n(theta)<=G_n(0)exp(-n^2theta)
 <12n^(-4)exp(-n^2theta).                                  (15)
```

This is an actual nonlinear trajectory estimate, not an ideal heat profile.

## Decay of stretching, flux, and the division-free signal

Write a 2D3C field as `u=(v_1,v_2,w)(x,y)`. Horizontal vorticity has the two-dimensional
enstrophy cancellation, while the vertical component is passively advected. Consequently the
complete stretching scalar is

```text
T(u)=-integral partial_iw partial_iv_j partial_jw.           (16)
```

The pure-`L_n` term in (16) vanishes. Any term with exactly one `h_n` factor has nonzero `x`
frequency and integrates to zero. The two-high terms obey

```text
|T_2|<=C||grad L_n||_infinity||h_n||_(H^1)^2
     <=C_M||h_n||_2||h_n||_(H^2),                           (17)
```

where the last line is interpolation. For the three-high term, the two-dimensional Sobolev and
interpolation estimates give

```text
|T_3|<=C||grad h_n||_3^3
     <=C||h_n||_(H^(4/3))^3
     <=C||h_n||_2||h_n||_(H^2)^2.                           (18)
```

Equations (15), (17), and (18) therefore yield

```text
|T_n(theta)|<=C_Mn^(-2)exp(-n^2theta/2).                   (19)
```

Because `n>q`, one has `P_qh_n=0` for all time. Low--low shear interactions vanish and low--high
interactions retain nonzero `x` frequency. The fixed-cutoff flux is only a high--high return:

```text
F_(q,n)
 =integral (h_n)_i(h_n)_j partial_j(P_qL_n)_i,

|F_(q,n)(theta)|<=C_(q,M)G_n(theta)
 <=C_(q,M)n^(-4)exp(-n^2theta).                             (20)
```

After shortening `H` once, uniform `H^1` stability near `u_0` gives `X>=1`; local theory gives
`P<=M^2`, and fixed-rank Bernstein bounds `E_q`. The division-free expression (2) and
(19)--(20) imply

```text
|J_(q,n)(theta)|
 <=C_(q,M)n^(-2)exp(-n^2theta/2).                           (21)
```

For every fixed `c_0>0` with `c_0q^(-2)<=H`,

```text
boxed:
integral_0^(c_0q^(-2))J_(q,n)(theta)^2dtheta
 <=C_(q,M)n^(-6).                                          (22)
```

Combining (10) and (22) gives

```text
boxed:
J_(q,n)(0)^2
 /[q^2 integral_0^(c_0q^(-2))J_(q,n)(theta)^2dtheta]
 >=c_(q,M)n^2 ->infinity.                                  (23)
```

## Full-window P2 and the quantifier order

The common `H^2` bound and `X>=1` give `D<=D_*:=M^2` on `[0,H]`. Given fixed `eta>=1` and window
constant `c_0>0`, choose one integer

```text
q>=max{1,eta sqrt(D_*),sqrt(c_0/H)}.                        (24)
```

Then take `n>q`, increasing `n` further to meet `n^2>=2K_M`. This single fixed cutoff satisfies

```text
D_n(theta)<=(q/eta)^2,
0<=theta<=c_0q^(-2),                                       (P2)
```

for the entire forward window. For any proposed universal forward-P1 constant `C`, equation (23)
fails once `n` is large enough. Thus launch positivity plus full-window P2 cannot imply a uniform
one-sided endpoint estimate for the division-free signal.

## Truth boundary

- The launch identities, signs, and signal lower bound are exact rational Fourier statements.
  Equations (12)--(22) concern the actual nonlinear solutions.
- The estimate is one-sided from the initial endpoint. Translating the launch decay to a positive
  interior center supplies a large backward history rather than a centered spike. B30's centered
  P1 remains open.
- `T_n(0)>0` and `delta_(q,n)(0)>0` are proved, but the absolute decay argument does not preserve
  either sign through the entire fixed window. A one-sided theorem with full-window positive-chart
  hypotheses is not refuted.
- The scale-invariant efficiency `sigma=T/(XP)^(3/4)` tends to zero at launch. The example does
  not challenge B29's conditional amplitude theorem with a uniform `sigma_0>0` and the resulting
  uniform gap floor.
- The result closes one natural restart/epoch-start repair of B30, not the centered persistence
  problem, parabolic Morrey control, weak compactness, terminal continuation, global regularity,
  or the Clay problem.
