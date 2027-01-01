# B87 Duhamel normalization and lattice audit

## Status and truth boundary

This is an independent pre-implementation audit of a proposed two-stage route for the fixed
B56--B80 datum:

1. validate the exact solution from the B80 endpoint to a later physical time by an
   infinite-dimensional a posteriori Duhamel argument; and
2. at that later time, prove entry into either the strict classical small-data region or an
   explicit global perturbation basin around the decaying heat shear.

The route is mathematically viable, but neither stage is presently certified. B80 alone is not a
small-data certificate. This audit proves no Duhamel enclosure, terminal smallness, global result
for the datum, arbitrary-data regularity, blowup exclusion, or Clay Millennium result.

The main implementation hazard found here is a normalization mismatch: B57/B80 use
coefficient-sum, per-volume Parseval, whereas the published small-data formula uses
volume-integrated energy and enstrophy. This is a **rejected implementation hazard** for the
Phase-0 `K`, `E`, and `chi` values: the endpoint and both attempted integrators explicitly multiply
both quadratic sums by `V=(2*pi)^3` before forming `chi`. It does not certify unrelated Phase-0
normalization fields.

## Inspected bytes

The repository HEAD inspected for this audit was
`383e97af0a36842630c6ed821a23b6620e9f1fcf`.

| artifact | SHA-256 |
| --- | --- |
| [`proofs/b57-two-scale-p4-tail.md`](../proofs/b57-two-scale-p4-tail.md) | `e58b85c816e17f1c3d823558c1f73895fc6dcfe89614b5ab7e29efdc1daf96e6` |
| [`proofs/b57-two-scale-p4-diagnostics.json`](../proofs/b57-two-scale-p4-diagnostics.json) | `22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555` |
| [`tests/b57_two_scale_p4_generator.py`](../tests/b57_two_scale_p4_generator.py) | `edbfd33ccf3dfa48ae5c52c65aabac87886058c19617fe6017e53bdd00a4a2a7` |
| [`tests/test_b57_two_scale_p4_recurrence.py`](../tests/test_b57_two_scale_p4_recurrence.py) | `12c8c537f670ac822b21f136b277dd440743ab352b8b9ccee716d1436030ace1` |
| [`proofs/b80-symmetric-mode-weighted-window.md`](../proofs/b80-symmetric-mode-weighted-window.md) | `20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835` |
| [`tests/test_b80_symmetric_mode_weighted_window.py`](../tests/test_b80_symmetric_mode_weighted_window.py) | `c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22` |
| [`proofs/super-osgood-blowup-concentration.md`](../proofs/super-osgood-blowup-concentration.md) | `d7f98d8433a4113697d306f896ff5a7ea31ff982cd5cfd7a159237be6dcd48df` |
| [`proofs/b55-periodic-dilation-recurrence-obstruction.md`](../proofs/b55-periodic-dilation-recurrence-obstruction.md) | `f495e4f0a7d8a80a082795b94a061aa284899d00f4b9fbe2172ea271afc18728` |
| [`proofs/b75-local-tube-window.md`](../proofs/b75-local-tube-window.md) | `8b486b7055c72a066a5d8529bf9c68219e7806bc77e39b53736359ce72b194de` |
| [`tests/test_b56_attenuated_two_scale_launch.py`](../tests/test_b56_attenuated_two_scale_launch.py) | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| [`tests/test_balanced_multiseed_second_jet_obstruction.py`](../tests/test_balanced_multiseed_second_jet_obstruction.py) | `da88dd6141299b94606a6ba77fdf4868b2b2ad46a5e58114b77022a2bbf5cc5d` |
| local Ayala--Protas TeX source | `55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7` |

The independent scratch report and exact structural screen were:

```text
/tmp/b87_duhamel_small_data_audit.md
SHA-256 8f48c8da2f84e00d2ba1c41808240d14a235c030d72961b43c9e785c8642c17d

/tmp/b87_lattice_shear_screen.py
SHA-256 b9aefe7ffaa59a2b604e89da640df82dfe80a44482f3c1b7a76a1134bdb8b558
```

The screen ran in 3.08 seconds wall time, used 103,404 KiB maximum RSS, and reported zero swaps.

## B80 normalized-to-physical endpoint

B57 fixes `L_c=4394` and writes

```text
U(t)=L_c v(s),             s=L_c^2 t.
```

B80 ends at

```text
s_* = 12877599369500853/10^21.
```

Therefore the exact physical endpoint and state conversion are

```text
t_* = s_*/4394^2
    = 990584566884681/1485172000000000000000000000
    = 6.66983061143545...e-13,

U(t_*)=4394 v(s_*).
```

The B80 terminal adapted radius is

```text
R_* = 864686140958824632119701765648919
      /1250000000000000000000000000000000000000
    = 6.917489127670598...e-7.
```

It bounds the normalized error in the B75 norm

```text
Y=||(I+Lambda/L_c^2)e||_2,
```

not directly in physical `L2`. For the physical error
`E_U=U-4394v_4=4394e`, the exact multiplier bounds give

```text
||E_U||_2 <= L_c R_*
           =0.0030395447226984605...,

||curl E_U||_2
 <=L_c [sup_(lambda>=0) sqrt(lambda)/(1+lambda/L_c^2)]R_*
 =(L_c^2/2)R_*
 =6.677879755768517... .
```

The supremum `L_c/2` is exact. These are coefficient-sum norms.

## Energy and enstrophy conventions

The checked Ayala--Protas source uses volume integrals on `[0,1]^3`:

```text
K=(1/2) integral |u|^2,
E=(1/2) integral |curl u|^2,
K'=-2nu E.
```

These definitions and the energy equality occur at source lines 456--477. Its cubic estimate is

```text
E' <= [27/(8*pi^4*nu^3)] E^3
```

at source lines 491--499. Lines 496--504 explicitly say that simply integrating that ODE estimate
does not establish global regularity.

The B57 diagnostic generator instead constructs, in the repository's coefficient-sum convention,

```text
B-series E_q=(1/2)||P_qU||_2^2,       cutoff kinetic energy,
B-series X  =||curl U||_2^2,          twice enstrophy per volume,
B-series P  =||Delta U||_2^2,
B-series T  =<curl U,curl N(U)>,
B-series F_q=<P_qU,P_qN(U)>.
```

Consequently:

- no B80 cutoff `E_q` can replace total kinetic energy;
- source-paper enstrophy is `E_int=(V/2)X`, not `X`; and
- total kinetic energy is `K_int=V K_total`, where `K_total` must be enclosed separately.

At launch, direct exact reconstruction gives

```text
K_total,per-volume
 =483504292463788115998310744387119520236320065
  /1282667061888222790430743663641849
 =3.7695229481609845...e11,

X_per-volume
 =53266068880745966350723601293617198348030597755416226
  /1282667061888222790430743663641849
 =4.1527587683067675...e19.
```

The deliberately wrong per-volume substitution would give `chi~=1.356e29`; the correctly
volume-integrated launch diagnostic is `chi~=8.343e33`. These launch values are diagnostics only,
not an obstruction to a later validated basin entry.

## Correct strict small-data gates

For smooth periodic solutions with volume-integrated `K,E`, the cubic inequality and energy
equality imply

```text
(1/E)' >= -gamma nu^-3 E,

1/E(t) >= 1/E(0)-gamma[K(0)-K(t)]/(2nu^4)
         >=1/E(0)-gamma K(0)/(2nu^4).
```

Thus the strict condition

```text
chi=27E(0)K(0)/(16*pi^4*nu^4)<1
```

gives a uniform enstrophy bound and the standard periodic `H1` continuation criterion rules out a
finite maximal time. Equality is not covered. The repository proves this corollary at
[`proofs/super-osgood-blowup-concentration.md:385`](../proofs/super-osgood-blowup-concentration.md#corollary-2-strict-small-data-global-continuation).
The archived paper directly supports the cubic inequality and conventions, not a verbatim `EK`
corollary. Promotion should call this the repository's elementary corollary of the published
estimate unless the Lu--Doering primary paper is separately archived and line-checked.

For coefficient-sum norms on the side-`2*pi` cube, `V=(2*pi)^3`. A validated center `ubar` and
coefficient-norm errors `rho_0,rho_1` must pass

```text
K_int <=(V/2)(||ubar||_2+rho_0)^2,
E_int <=(V/2)(||curl ubar||_2+rho_1)^2,

chi_upper
 =[27V^2/(64*pi^4*nu^4)]
   (||ubar||_2+rho_0)^2 (||curl ubar||_2+rho_1)^2
 =[27*pi^2/nu^4]
   (||ubar||_2+rho_0)^2 (||curl ubar||_2+rho_1)^2
 <1.                                                     (1)
```

At unit viscosity, the center-only coefficient-space gate is therefore

```text
27*pi^2 ||u||_2^2 ||curl u||_2^2 < 1.                     (2)
```

Because `pi^2` is in the numerator, a fail-closed rational implementation needs a rigorous upper
bound for `pi`, or an outward interval for the complete prefactor.

### Current Phase-0 `K`, `E`, and `chi` code is normalized correctly

The convention mismatch above was caught before promotion. It is not a defect in the current
floating Phase-0 diagnostic:

- `/tmp/b87_phase0_endpoint.py`, SHA-256
  `96e0334bc8cfd23ec0adb5cf7bfccc8195f673bbe4b2494940f8085e22432374`, computes
  `kinetic=V*sum|u_k|^2/2` and `enstrophy=V*sum|k|^2|u_k|^2/2` before `chi`;
- `/tmp/b87_phase0_attempt1_integrator.py`, SHA-256
  `b102f1998111ecb4036f2451b5333795d24d8ea7e7d2758677cf4c0bf365f519`, does the same; and
- `/tmp/b87_phase0_attempt2_integrator.py`, SHA-256
  `9424708819c71d76d8aa7142cb77b8a9f5b16a4808fa535d25e82af974e04030`, does the same.

Those runs remain floating feasibility diagnostics. Restoring volume makes their displayed `chi`
conventionally correct; it does not validate pruning, roundoff, the infinite tail, or existence.

Separately, the hashed Phase-0 endpoint script and JSON transcribed the B80 radius denominator with
three zeros missing. They therefore logged a physical adapted radius and derived sensitivity
proxies that were `1000` times too large. The permanent Phase-0 report corrects the radius to
`0.0030395447226984605...`, preserves the erroneous scratch hashes, and marks every derived radius
proxy superseded. The center evolution and both `BudgetFailure` decisions were independent of that
unpropagated diagnostic field.

## Minimum sound Duhamel validation theorem

Let `A=-Delta`, use one fixed sign convention for the Leray nonlinearity `B`, and let `ubar` be a
finite Hermitian, divergence-free, mean-zero time interpolant on a physical row
`I=[t_j,t_(j+1)]`. Define the full-space residual

```text
r=partial_t ubar+nu A ubar-B(ubar,ubar).
```

For `e=u-ubar`, the exact mild equation is

```text
e(t)=exp[-nu A(t-t_j)]e(t_j)
     -integral exp[-nu A(t-s)]r(s) ds
     +integral exp[-nu A(t-s)]
        {B(ubar,e)+B(e,ubar)+B(e,e)} ds.                   (3)
```

Choose and freeze a Banach norm `X` for which the derivative-losing nonlinearity and heat smoothing
actually satisfy

```text
||exp(-nu A tau)B(a,b)||_X <= C_B(tau)||a||_X||b||_X,
integral_0^h C_B(tau)dtau < infinity.                      (4)
```

An `H2` or adapted-`H2` implementation must include the explicit `H1 -> H2` heat kernel; it cannot
silently use an algebra estimate that loses one derivative. If `M(s)>=||ubar(s)||_X`, sufficient
row conditions are

```text
rho >= eps_j+R_retained+R_pruned+R_fourier_tail
             +R_time+R_round
       +sup_(t in I) integral_(t_j)^t C_B(t-s)
          [2M(s)rho+rho^2] ds,                             (5)

q:=sup_(t in I) integral_(t_j)^t C_B(t-s)
          [2M(s)+2rho] ds <1.                              (6)
```

Equation (5) is ball invariance and (6) is contraction. A first-exit/Galerkin compactness proof may
replace contraction, but it must provide the same uniform bound without assuming existence through
the interval it is meant to prove. Successful rows pass their outgoing ball to the next row with no
gaps. B80 supplies the first incoming ball only after the exact physical conversion above.

A fail-closed certificate must separately reconstruct:

1. retained sparse-mode coefficient and time-derivative intervals;
2. every omitted or pruned retained--retained output, including high--high to low interactions;
3. an infinite Fourier-tail theorem covering retained--tail and tail--tail terms;
4. the defect of one declared interpolant over every complete time row;
5. directed interval errors for exponentials, convolution, norms, projection, and roundoff;
6. zero mode, Hermitian reality, divergence freedom, Leray projection, and exact dealiasing; and
7. all source hashes, row endpoints, mode sets, pruning thresholds, norm constants, terminal total
   energies, arithmetic backend, and precision.

Pruning is residual, not evidence of smallness. A finite FFT is not an infinite-tail proof. If an
FFT is used, it must retain the repository's strict `abs(k_i)<N/3` dealiasing rule.

Only after all rows validate may (1) be applied at one exact physical time. This is validated local
continuation followed by a standard strict global basin, not a finite simulation of all future
time.

## Exact index-2197 lattice

The physical B56 launch contains 44 signed modes. Four are
`(0,0,+-1),(0,0,+-2)` with coefficients

```text
U_(0,0,+-1)=U_(0,0,-1)=(1,0,0),
U_(0,0,+-2)=U_(0,0,-2)=(2/9,0,0).
```

They generate the exact heat shear

```text
S(t,z)=[2exp(-t)cos(z)+(4/9)exp(-4t)cos(2z)]e_1.            (7)
```

Every other launch mode has `k_z=0`, and every horizontal projection belongs to

```text
Lambda=span_Z{(-46,9),(9,46)}.
```

The basis is orthogonal, each squared length is `2197`, and its determinant has absolute value
`2197`. The exact membership screen found no exception. Every nonzero `k_h in Lambda` therefore
satisfies `|k_h|^2>=2197`.

Heat is diagonal, Leray projection preserves the output mode, and the Fourier nonlinearity adds
modes. Hence `Lambda x Z` is a convolution-invariant support lattice. This is a useful anisotropic
horizontal spectral gap.

## Why the 2D3C-plus-heat decomposition fails

The invariant lattice does not split the solution into an autonomous `k_z=0` 2D3C solution and
the heat shear:

- `N(S)=0` and the isolated `k_z=0` subspace is a global 2D3C class;
- `B(S,V)+B(V,S)` is nonzero and has `k_h!=0,k_z!=0`; the launch cross term contains 160 signed
  modes with digest
  `7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2`; and
- after mixed modes appear, nonzero-horizontal interactions force `k_h=0` modes.

The exact screen used

```text
U_1=N(U_0)-Lambda U_0,
U_2=DN(U_0)[U_1]-Lambda U_1.
```

The first shear derivative equals `-Lambda S`, but

```text
support of P_(k_h=0)DN(U_0)[U_1] = 4,
digest = 212784424ba740601013aa0de6053fb8794d112eb3c7c66cabfa51492b5d2a22.
```

At mode `(0,0,-2)` its exact nonzero coefficient is

```text
(
  18869603504347110947776000/11959780962160211211,
   1131379868953644697088000/11959780962160211211,
  0
).
```

Therefore the actual second shear derivative is not `Lambda^2S`. This is an exact
horizontal-mean Reynolds-stress leakage witness. Neither the heat shear nor the `k_z=0` sector
remains autonomous after `t=0`.

## Audited global `H1` basin around the heat shear

There is a valid alternative terminal theorem around the exact shear (7). In this section all norms
are physical volume integrals. Put `u=S+w`,

```text
X=||grad w||_2^2,             D=||Delta w||_2^2.
```

Pairing the perturbation equation with `-Delta w` gives two linear shear terms. Integration by
parts yields

```text
|<S partial_1w,-Delta w>|
 =|<S'partial_1w,partial_3w>|
 <=(1/2)||S'||_infinity X,

|<w_3S'e_1,-Delta w>|
 <=(1/2)(||S'||_infinity+||S''||_infinity)X.
```

The second line uses `ab<=(a^2+b^2)/2` and the unit Poincare inequality on `w_3`. The sum is at most
`a(t)X`, where

```text
a(t)=||S'||_infinity+(1/2)||S''||_infinity
    <=3exp(-t)+(16/9)exp(-4t).                              (8)
```

For any rational `0<theta<1`, apply the published functional inequality to `w` with artificial
viscosity `theta`:

```text
T(w)-theta D <= gamma theta^-3(X/2)^3,
gamma=27/(8pi^4).
```

The perturbation identity then gives

```text
X'+2(1-theta)D
 <=2a(t)X+[gamma/(4theta^3)]X^3.                            (9)
```

The retained factor is exactly `2(1-theta)D`; no extra Young step consumes it. Since `D>=X`, set

```text
b_theta(t)=2a(t)-2(1-theta),
C_theta=gamma/(4theta^3).
```

For

```text
B_delta(t)=integral_delta^t b_theta(s)ds,
I_delta=integral_delta^infinity exp(2B_delta(t))dt,
```

the Riccati comparison supplies the strict positive basin

```text
X(delta)^-2 > 2C_theta I_delta.                             (10)
```

With `theta=2/5`,

```text
C_theta=3375/(256pi^4),
B_delta(t)=-(6/5)(t-delta)+6[e^-delta-e^-t]
             +(8/9)[e^(-4delta)-e^(-4t)].
```

The coarse exact bounds `I_delta<(5/12)2^20` and `pi>3` imply
`2C_theta I_delta<1280000/9`. Thus

```text
||grad[u(delta)-S(delta)]||_2^4 < 9/1280000                (11)
```

is a sufficient physical, volume-integrated terminal gate. Its threshold is rational, but checking
the physical norm from repository coefficient sums still requires an outward
`V=(2*pi)^3` factor.

The shear-production term is indefinite and `a(0)=43/9`, so monotone `H1` decay cannot be assumed.
This audit found no certified linear instability; it established only finite possible amplification
followed by viscous contraction inside the explicit basin.

The basin is not an immediate B80 shortcut. At launch the nonshear planar component alone has

```text
K_planar,per-volume
 =483504292462442107353119399483581085527560100
  /1282667061888222790430743663641849
 =3.76952294815049...e11,
```

with coefficient `L2` norm `868276.7932...`, versus shear norm `1.4487...`. A validated finite-time
march remains necessary.

### Stronger terminal target: recenter on the exact horizontal mean

At a validated terminal time `delta`, let

```text
h(z)=M_xy u(delta),
S_h(t)=exp[(t-delta)partial_z^2]h,              t>=delta.
```

Horizontal averaging of `div u=0` gives `partial_z h_3=0`; the zero spatial mean then gives
`h_3=0`. Thus `h=(h_1,h_2,0)` is a two-component horizontal shear. Its heat evolution is an exact
Navier--Stokes solution because it is independent of `x,y` and
`S_h dot grad S_h=0`.

Set `w=u-S_h`. The preceding `H1` calculation remains valid with

```text
a_h(t)=||partial_z S_h(t)||_infinity
       +(1/2)||partial_z^2 S_h(t)||_infinity.                (12)
```

Indeed,

```text
|<S_h dot grad_h w,-Delta w>|
 <=(1/2)||partial_z S_h||_infinity X,

|<w_3 partial_z S_h,-Delta w>|
 <=(1/2)(||partial_z S_h||_infinity
          +||partial_z^2 S_h||_infinity)X.
```

These estimates use the Euclidean norm of the two horizontal shear components and the Frobenius
norm of the corresponding horizontal derivatives of `w`. No single-component cancellation was
used. Equations (9)--(10) therefore hold with `a_h` in place of `a`.

This recentering correctly handles the leakage witness above. At `delta`, the perturbation has zero
horizontal average. At later times, Reynolds-stress forcing may regenerate horizontal-mean modes,
but those modes remain inside `w` and are covered by its full nonlinear term; the proof never
asserts that `M_xy w` stays zero. Global mean zero is preserved, so the Poincare step `D>=X` remains
available.

The permanent certificate must enclose the exact horizontal-mean Fourier coefficients and the
integral defining the analogue of `I_delta`. If the terminal theorem supplies only an `H2` bound,
`partial_z^2h` need not be pointwise bounded at `t=delta`; one must use the one-dimensional heat
smoothing bound, whose near-endpoint singularity is integrable, or certify stronger mean regularity.
No unbounded endpoint value may be silently substituted into (12).

Subject to that explicit heat-tail enclosure, centering on `S_h` is the stronger terminal target:
it absorbs every horizontal-mean correction accumulated before `delta`, while retaining all future
mean drift in the validated perturbation. It is still a sufficient basin for the one frozen datum,
not an invariant decomposition of the original evolution.

## Independent coefficient-space shear check

For the heat shear alone, in coefficient norms,

```text
s_0(t)^2=2e^(-2t)+(8/81)e^(-8t),
s_1(t)^2=2e^(-2t)+(32/81)e^(-8t),

chi_S(t)=27pi^2s_0(t)^2s_1(t)^2.
```

At `t=2`, direct recomputation gives

```text
chi_S(2)=0.3575759527787656...,
s_0(2)=0.1913930220568491...,
s_1(2)=0.1913931091649043....
```

If a validated error has coefficient `L2` and curl bounds `r_0,r_1`, the sound sufficient gate is

```text
27pi_upper^2(s_0+r_0)^2(s_1+r_1)^2<1.                     (13)
```

This coefficient-space gate is normalized correctly. It does not say that the actual datum reaches
the gate, and the interval-modified shear must be used if horizontal-mean leakage has altered the
four slow coefficients.

## Smallest falsifiable next step

Before any large march, validate one short physical row after `t_*`:

1. ingest the B80 center and adapted radius under exact source hashes;
2. use a sparse Hermitian interpolant and direct convolution;
3. serialize the six error channels in (5) separately;
4. prove (5)--(6), including the infinite tail, in one declared adapted `H2` norm; and
5. independently reconstruct outgoing total coefficient `L2` and curl bounds, then report both
   (1) and the prospective physical shear-basin quantity (11).

Failure of the heat-bilinear bound, tail closure, contraction, source locks, or outgoing-ball handoff
rejects that row. Passing one row validates only that row. It is not a continuation or global
theorem.
