# B92: decreasing-radius full-PDE first slab

## Theorem and scope

Let `U0` be the exact 44-mode B56 datum and let viscosity be one on

```text
T^3=(R/2pi Z)^3.
```

Put

```text
h=1/1024000000000,
alpha=100000000,
rho(t)=alpha(h-t),
H(t)=exp(t Delta)U0,
D1=mathcal B(H,H),
c=H+D1,
```

where `mathcal B` is the mild symmetric Navier--Stokes bilinear map defined
below. Then the full infinite-dimensional periodic Navier--Stokes mild equation
has a solution on `[0,h]` in the decreasing-radius Wiener space `X_h`. The
solution is the unique fixed point in the closed coefficient-Wiener ball

```text
||u-c||_X<=2000000.                                       (1)
```

The usual short-subinterval Volterra argument also gives uniqueness among all
`X_h` mild solutions with this initial datum. This is not a Galerkin theorem:
all Fourier modes of the error belong to the fixed-point space.

The result proves no second slab. The declared analytic radius is exhausted at
`t=h`; the packet cannot be copied or concatenated without another theorem. It
proves no B87 basin entry, no global continuation for this datum, no
arbitrary-data regularity, and no Clay Millennium problem solution.

## Frozen provenance

The executable locks these sources and reconstructs the canonical datum after
all imports:

```text
proofs/b56-attenuated-two-scale-launch.md
  6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
tests/test_b56_attenuated_two_scale_launch.py
  18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
tests/test_finite_support_clean_edge_obstruction.py
  a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346
proofs/b91-scalar-wiener-ladder-no-go.md
  087958dc0ce03cf58bc53a61615f6f3341f648c887adc795e373c295120e3710
tests/test_b91_scalar_wiener_ladder_no_go.py
  2edd6b537059f7310fc0f795bf3b700ac6048156fb2b40504701b17e79e40867
proofs/b80-symmetric-mode-weighted-window.md
  20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835
tests/test_b80_symmetric_mode_weighted_window.py
  c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22
```

The reconstructed field must have support 44 and canonical digest

```text
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4. (2)
```

Thus a transitive implementation change cannot silently alter the theorem's
datum while leaving only the importing B56 file unchanged.

## The complete variable-weight space

For a Fourier field `v`, define its transformed coefficient path

```text
W(v)(t)=(exp(rho(t)|k|) v_k(t))_(k in Z^3).
```

Let

```text
X_h={v: W(v) belongs to C([0,h],ell^1(Z^3;C^3))},
||v||_X=sup_(0<=t<=h) sum_k exp(rho(t)|k|)|v_k(t)|_2.       (3)
```

Work in the closed subspace whose coefficients are Hermitian, mean zero, and
transverse to `k`. The map `W` is an isometry to a closed subspace of
`C([0,h],ell^1)`, so this is a Banach space. Evaluation at `t=0` is continuous.

The norm in (3) is a coefficient norm. There is no torus-volume factor in the
convolution estimate. It is not the physical `H1` norm required by B87.

## Pair first and put the derivative on the output

Use the repository convention

```text
B(v,w)=P[v cross curl(w)].
```

For divergence-free inputs,

```text
grad(v dot w)
 =(v dot grad)w+(w dot grad)v+v cross curl(w)+w cross curl(v).
```

After Leray projection, define

```text
Q(v,w)=(B(v,w)+B(w,v))/2
      =-(1/2)P div(v tensor w+w tensor v).                 (4)
```

Then `Q(u,u)=B(u,u)` and, at output `k=p+q`,

```text
|Q(v,w)_k|
 <=|k| sum_(p+q=k)|v_p|_2|w_q|_2.                         (5)
```

There is no additional factor two in (5). The second tensor convolution is
the first after relabeling the ordered pair. At `k=0`, the output derivative
makes the coefficient exactly zero before any convention for `P_0`.

For `0<=s<=t<=h`, `tau=t-s`, the decreasing radius gives

```text
rho(t)|k|-rho(s)(|p|+|q|)
 <=-alpha tau |k|.                                        (6)
```

Therefore the mild bilinear map

```text
mathcal B(v,w)(t)
 =integral_0^t exp((t-s)Delta)Q(v,w)(s) ds
```

satisfies

```text
||mathcal B(v,w)||_X<=beta||v||_X||w||_X,                 (7)
beta=integral_0^h K_alpha(tau)d tau,
K_alpha(tau)=sup_(r>=0) r exp[-tau r^2-alpha tau r].
```

The integrable `tau^(-1/2)` bound and dominated convergence show that
`mathcal B` maps `X_h x X_h` continuously into `X_h` and preserves the closed
Hermitian, mean-zero, transverse subspace.

## Exact rational bilinear-gain witness

The scalar kernel obeys

```text
K_alpha(tau)<=(2e tau)^(-1/2),
K_alpha(tau)<=(e alpha tau)^(-1).                          (8)
```

Split at `tau_0=2/(e alpha^2)`. Since `tau_0<h`, integration gives

```text
beta<=[2+log(e alpha^2 h/2)]/(e alpha).                    (9)
```

Every transcendental comparison in (9) is replaced by these rational
witnesses:

```text
alpha^2 h=78125/8,
8/3<e<3,
e alpha^2 h/2<234375/16<(8/3)^10<e^10,
(8/3)^10-234375/16=3340259809/944784>0,
1/e<3/8.
```

Consequently

```text
beta<12*(3/8)/alpha=9/200000000.                          (10)
```

The executable reconstructs the positive logarithm-comparison margin and
every fraction in (10); `9/200000000` is not a hard-coded numerical oracle.

## Exact upward launch enclosure

Since `rho(0)=1/10240`, put

```text
A=sum_k exp(|k|/10240)|U0_k|_2.                            (11)
```

All 44 Euclidean mode radii and coefficient magnitudes are square-rooted
upward on denominator `10^12`. Each exponential is enclosed by its rational
Taylor polynomial through degree 60 plus the geometric positive tail

```text
term_61/(1-5/62).
```

Every upward exponential argument is below five. The resulting exact fraction
has digest

```text
0d3d84d679466e90c52da121210f18ceae60e1df4952fb2014a10ea7a27d528a
```

and proves

```text
A<5000000.                                                 (12)
```

The same exact reconstruction gives 630 nonzero forcing rate groups, 622
nonzero `D1` modes, 658 center modes, and 654 non-shear center modes with
nonzero horizontal wave number.  All 658 center modes are nonzero.  The
rate-group digest is

```text
fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed. (13)
```

These counts are structural checks. The fixed point itself retains the
infinite Fourier complement.

## First-Picard defect and strict contraction

Let `z=beta A`. Equations (10) and (12) give

```text
z<9/40.                                                     (14)
```

Heat and the decreasing weight give

```text
||H||_X<=A,
||D1||_X<=beta A^2<=A z,
||c||_X<=A(1+z).                                           (15)
```

The exact mild defect is

```text
delta=c-H-mathcal B(c,c)
     =-2mathcal B(H,D1)-mathcal B(D1,D1),
||delta||_X<=A z^2(2+z).                                  (16)
```

Write `u=c+e`. The error equation is

```text
e=-delta+2mathcal B(c,e)+mathcal B(e,e),
e(0)=0.                                                    (17)
```

On the closed ball `||e||_X<=A x`,

```text
||Phi(e)||_X/A
 <=z^2(2+z)+z[2(1+z)x+x^2],
Lip(Phi)<=2z(1+z+x).                                      (18)
```

Choose the upper witnesses `z=9/40` and `x=2/5`. Exact arithmetic gives

```text
defect ratio             7209/64000,
self-map upper               189/512,
self-map margin              79/2560,
contraction upper            117/160,
contraction margin            43/160.                     (19)
```

Since `189/512<2/5` and `117/160<1`, Banach's theorem gives the fixed point in
the radius-`A x<2000000` ball. Using the declared cap produces the weaker but
simple enclosure (1).

For completeness, uniqueness is not silently extrapolated from that ball. If
`u,v` are two `X_h` mild solutions with the same datum, their difference on a
subinterval has a Volterra factor

```text
beta_delta(||u||_X+||v||_X),
```

where `beta_delta` is (7) integrated only over a subinterval of length
`delta`. The integrable kernel makes `beta_delta->0` as `delta->0`. Choose one
uniformly short length making the factor below one, prove equality on the
first subinterval, and propagate it over a finite cover of `[0,h]`. Thus the
fixed point is the unique `X_h` mild solution. Standard heat smoothing makes
it the usual smooth solution at every positive time.

## Exact extension beyond B80

B80's audited physical endpoint is

```text
t_B80=990584566884681/1485172000000000000000000000.
```

The executable locks the B80 proof and test and reconstructs

```text
h-t_B80
 =459778714365319/1485172000000000000000000000
 >0,
h/t_B80
 =1450363281250000/990584566884681
 >1.                                                       (20)
```

Thus B92 independently extends the certified fixed-datum physical interval by
about `3.09579438856e-13`, a factor about `1.46415` over B80. It does not use
or concatenate B80's terminal ball.

## Replay

```bash
uv run pytest -q tests/test_b92_decreasing_radius_first_slab.py
uv run ruff check tests/test_b92_decreasing_radius_first_slab.py
uv run ruff format --check tests/test_b92_decreasing_radius_first_slab.py
```
