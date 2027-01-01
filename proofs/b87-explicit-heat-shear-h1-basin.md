# B87: an explicit heat-shear H1 continuation basin

## Scope and frozen sources

This packet proves a conditional continuation theorem for smooth, mean-zero,
divergence-free Navier--Stokes solutions on the periodic cube
`T^3=(R/2pi Z)^3`, with viscosity one.  It first records the theorem for an
arbitrary horizontal heat shear and then gives a completely rational sufficient
gate around one explicit four-mode shear.  All norms below are the usual
unnormalized norms on `T^3`; the normalization does not affect the Poincare
constant used below.

The two source files used by the exact replay are frozen as follows:

```text
proofs/super-osgood-blowup-concentration.md
  sha256 d7f98d8433a4113697d306f896ff5a7ea31ff982cd5cfd7a159237be6dcd48df

tests/test_b56_attenuated_two_scale_launch.py
  sha256 18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
```

The first source freezes the periodic-cube cubic enstrophy coefficient

```text
gamma=27/(8pi^4).
```

The second source reconstructs the two positive slow Fourier coefficients
`uhat(0,0,1)=(1,0,0)` and `uhat(0,0,2)=(2/9,0,0)`, together with their equal
negative-frequency conjugates.  Thus their real heat evolution is

```text
S(t,z)=2e^(-t)cos(z)e_1+(4/9)e^(-4t)cos(2z)e_1.             (1)
```

No numerical solver output is an input to this theorem.

## General recentered horizontal heat shear

Let `delta` be a time at which the original solution is smooth.  Define the
horizontal Fourier projection

```text
M_xy f(z)=(1/(2pi)^2) integral_[0,2pi]^2 f(x,y,z) dx dy.
```

For a mean-zero divergence-free field, `h=M_xy u(delta)` is a mean-zero
horizontal shear: incompressibility makes its third component constant in `z`,
and the zero spatial mean makes that constant zero.  Reset time at `delta` and
write

```text
h=M_xy u(delta),
S_h(tau)=exp(tau partial_zz)h,
w(tau)=u(delta+tau)-S_h(tau),
w(0)=(I-M_xy)u(delta).                                      (2)
```

More generally, the calculation below holds for any smooth mean-zero
horizontal shear `h(z)=(h_1(z),h_2(z),0)`, whether or not it is chosen by this
projection.  The field `S_h` is an exact global Navier--Stokes solution: its
advection vanishes because it has no vertical component and depends only on
`z`, while its pressure can be constant.

Put

```text
X(tau)=||grad w(tau)||_2^2,
D(tau)=||Delta w(tau)||_2^2,
a_h(tau)=||partial_z S_h||_infinity+(1/2)||partial_zz S_h||_infinity.  (3)
```

Pair the perturbation equation with `-Delta w`.  Periodicity, horizontal
independence of `S_h`, and one integration by parts in `z` give

```text
|<S_h dot grad w,-Delta w>|
  = |integral (partial_z S_h dot grad_h w) dot partial_z w|
  <= (1/2)||partial_z S_h||_infinity X.                      (4)
```

For the stretching term, integration by parts gives one first-derivative term
and one second-derivative term:

```text
|<w_3 partial_z S_h,-Delta w>|
  <= (1/2)||partial_z S_h||_infinity X
     +(1/2)||partial_zz S_h||_infinity X.                    (5)
```

The last step uses Cauchy--Schwarz, `2ab<=a^2+b^2`, and the unit Poincare
inequality for the mean-zero component `w_3`.  Equations (4)--(5) have total
coefficient `a_h` from (3).  No assumption that `M_xy w(tau)=0` is made for
positive time: future Reynolds-stress mean drift remains inside w.

Let `T(w)` denote the cubic enstrophy production, with the convention

```text
(1/2)X'+D=T(w) + the two shear cross terms.                  (6)
```

The source inequality applied at the initial instant to the arbitrary smooth
field `w` evolved with any artificial viscosity `theta>0` is the pointwise
algebraic inequality

```text
T(w)-theta D <= gamma theta^(-3)(X/2)^3.                    (7)
```

This use does not change the physical viscosity in (6); it only splits a
chosen fraction of `D` in the estimate.  Combining (3)--(7) yields

```text
X'+2(1-theta)D
  <= 2a_h X+[gamma/(4theta^3)]X^3.                          (8)
```

Freeze

```text
theta=2/5,
C=gamma/(4theta^3),
C=3375/(256pi^4).                                           (9)
```

Since `w` has zero spatial mean, `D>=X`.  Therefore

```text
X'<=b_h(tau)X+C X^3,
b_h(tau)=2a_h(tau)-6/5.                                    (10)
```

Define

```text
B_h(tau)=integral_0^tau b_h(s) ds,
I_h=integral_0^infinity exp(2B_h(tau)) d tau.                (11)
```

For every fixed smooth mean-zero shear, heat decay makes `I_h` finite.  With
`Z=exp(-B_h)X`, (10) gives

```text
(Z^(-2))'>=-2C exp(2B_h).                                   (12)
```

Consequently the strict, computable recentered-shear gate

```text
||grad[(I-M_xy)u(delta)]||_2^4 < 1/(2 C I_h)                (13)
```

keeps `X` uniformly finite for all future time.  The standard periodic H1
continuation criterion then continues the solution globally.  Equality in
(13) is not included.

## Explicit four-mode specialization

Now take the fixed shear (1), let `w(t)=u(t)-S(t)`, and start the comparison at
any smooth time `delta>=0`.  Direct differentiation and the triangle inequality
give

```text
||S'(t)||_infinity <= 2e^(-t)+(8/9)e^(-4t),
||S''(t)||_infinity <= 2e^(-t)+(16/9)e^(-4t),
a(t)<=3e^(-t)+(16/9)e^(-4t).                               (14)
```

Thus (10), now in absolute time, has

```text
b(t)=6e^(-t)+(32/9)e^(-4t)-6/5.                            (15)
```

For `t>=delta`, put `B_delta(t)=integral_delta^t b(s)ds` and
`I_delta=integral_delta^infinity exp(2B_delta(t))dt`.  Exact integration and
`delta>=0` give

```text
B_delta(t)
 =6(e^(-delta)-e^(-t))
  +(8/9)(e^(-4delta)-e^(-4t))
  -(6/5)(t-delta)
 <=62/9-(6/5)(t-delta),                                    (16)

I_delta < (5/12)exp(124/9).                                (17)
```

The following is a rational witness for the exponential in (17).  The Taylor
series and a geometric majorant of its tail give

```text
e < 1957/720+1/4410=31967/11760<87/32.                     (18)
```

The exact positive integer

```text
2^45 32^31-87^31
 =273119254308123441789706196872736480618947312339482029129113
 >0                                                              (19)
```

proves `(87/32)^(31/45)<2`.  Since
`124/9=20(31/45)`, (18)--(19) prove

```text
exp(124/9)<2^20,
I_delta<(5/12)2^20.                                        (20)
```

Finally `pi>3` and (9) give the strict rational bounds

```text
C<3375/(256*3^4)=125/768,
2 C I_delta<2(125/768)(5/12)2^20,
2 C I_delta<1280000/9.                                     (21)
```

Therefore a sufficient explicit continuation condition at any smooth
`delta>=0` is

```text
||grad[u(delta)-S(delta)]||_2^4<9/1280000.                  (22)
```

Under (22), the comparison above gives a uniform H1 bound and hence global
continuation of that solution.

## Truth boundary

- no entry of the frozen two-scale datum into the H1 basin is proved;
- no arbitrary-data continuation or regularity theorem is proved;
- no threshold equality case is proved;
- no Clay Millennium problem solution is claimed.

In particular, (13) and (22) are conditional basin theorems.  This packet does
not supply a validated handoff norm for the frozen two-scale datum, and it does
not infer one from a numerical trajectory.

## Exact replay

From the repository root, run only the focused certificate:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q \
  tests/test_b87_explicit_heat_shear_h1_basin.py
```

The test reconstructs the exact slow modes from the frozen B56 launch,
recomputes every rational coefficient and witness, locks the source digests,
round-trips the strict frozen Pydantic v2 certificate, and rejects forged
source, shear, split, gate, and scope records.
