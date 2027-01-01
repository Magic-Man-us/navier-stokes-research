# B123 primary-source applicability audit: near-2D theorems versus B56

Date: 2026-08-29

## Question and answer

Question: does a published near-two-dimensional/global-stability theorem, as
stated in its primary source, directly certify the frozen B56 datum

```text
U0=P0+S0
```

on the standard periodic three-torus, without a validated bridge computation?

Answer: **no theorem audited here supplies a complete direct certificate.**

The closest structural theorem is Iftimie 1999, Theorem 2.2.  It allows a
three-component 2D base and exactly the anisotropic split needed here, but its
constant `C(delta)` is not numerical, so the one remaining smallness inequality
is **UNDECIDABLE** from the paper.  Chemin--Gallagher 2006 is also structurally
matched, but its `C0` and the required interaction norm are not certified.

Gallagher 1997, Theorem 2.3 is stronger in one useful sense: for this datum its
published scalar gate is **provably impossible for every value of its displayed
positive constant**.  Ponce--Racke--Sideris--Titi 1994 and
Zadrzynska--Zajaczkowski 2014 have domain or two-component-base hypotheses that
exclude the natural `P0+S0` split.

| Primary theorem | Direct-certificate verdict | Exact blocker |
| --- | --- | --- |
| Iftimie 1999, Theorem 2.2 | **UNDECIDABLE** | all structural hypotheses pass, but `C(delta)` is nonexplicit and the displayed inequality cannot be decided |
| Gallagher 1997, Theorem 2.1 | **APPLIES** only as a weak-solution stability estimate | it assumes a finite-energy 3D solution and does not prove strong global well-posedness of the perturbed datum |
| Gallagher 1997, Theorem 2.3 | **DOES NOT APPLY** | its exact `H^(1/2)` gate fails for every `C>0` |
| Ponce--Racke--Sideris--Titi 1994, Theorem 4 | **DOES NOT APPLY** | theorem is on `R2/R3`, and its base is `(v1,v2,0)`, not periodic 2D3C `P0` |
| Zadrzynska--Zajaczkowski 2014, Theorem 1.3 | **DOES NOT APPLY** to `P0+S0` | its reference motion has zero third component; the alternative two-component split has an unverified `gamma` gate |
| Chemin--Gallagher 2006, Theorems 1 and 4 | **UNDECIDABLE** | exact split is admissible, but `C0` is nonexplicit and the `H3` interaction norm has not been bounded in the theorem's Besov norm |

No `APPLIES` entry in the table is a global-regularity certificate for B56.

## Frozen evidence and normalization ledger

The repository inputs used here are read-only:

| artifact | SHA-256 |
| --- | --- |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `proofs/b122-2d3c-linearized-shear-recenter.md` | `37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82` |
| `tests/test_b122_2d3c_linearized_shear_recenter.py` | `ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55` |
| `research/b88a-dynamic-mean-gap-audit.md` | `1c8376a9b1d87905897fe755a074c451166cb4adfd1e0f497106a452680a2002` |

The exact launch has 44 modes.  Its vertical mean `P0` consists of 40
`k3=0` modes and is a genuine 2D3C field: its third component is nonzero.  The
four-mode horizontal-mean shear `S0` has positive representatives

```text
(S0)_(0,0,1)=(1,0,0),       (S0)_(0,0,2)=(2/9,0,0),
```

with their Hermitian partners.  Hence

```text
A(S0)=22/9,
D(S0)=26/9,
||S0||_(coefficient L2)^2=170/81.
```

The exact coefficient-space base energy is

```text
V0=||P0||_(coefficient L2)^2
  =967008584924884214706238798967162171055120200
   /1282667061888222790430743663641849
  =753904589630.0980760793454201632925...,

sqrt(V0)=868276.7932117603683520900958587981....
```

For the standard torus `[0,2 pi]^d`, unnormalized Lebesgue norms multiply a
coefficient-square sum by `(2 pi)^d`.  Thus

```text
||P0||_(unnormalized L2(T2))^2
  =(2 pi)^2 V0
  =2.9762960223258731...e13,

||P0||_(unnormalized L2(T3))^2
  =(2 pi)^3 V0
  =1.8700619437294972...e14,

||S0||_(unnormalized L2(T3))^2
  =(2 pi)^3(170/81)
  =520.5992133976266....
```

The applicability calculations below use each paper's own convention.  Where a
paper defines Sobolev norms by a Fourier coefficient sum, the locked coefficient
values above enter directly.  Where a paper defines the norm by a spatial
integral, the `(2 pi)^d` factor is retained.  A nonexplicit theorem constant may
absorb a convention change, but that does not turn it into a checkable constant.

## Primary-source locks

Only primary papers were used for theorem statements.

| source | primary URL | PDF SHA-256 |
| --- | --- | --- |
| D. Iftimie, *The 3D Navier--Stokes equations seen as a perturbation of the 2D Navier--Stokes equations*, BSMF 127 (1999), 473--517 | <https://www.numdam.org/item/10.24033/bsmf.2358.pdf> | `5588e62fc148a62dcbb5980a0d824c720c20aea56b1ed23718ccd130ad1211c6` |
| I. Gallagher, *The Tridimensional Navier--Stokes Equations with Almost Bidimensional Data: Stability, Uniqueness and Life Span*, IMRN 18 (1997), 919--935 | <https://webusers.imj-prg.fr/~isabelle.gallagher/NS3D2D.pdf> | `34caef26a37326926e63403b3693c080fa47155d78b54b644e3b710b2e11d67a` |
| G. Ponce, R. Racke, T. C. Sideris, E. S. Titi, *Global Stability of Large Solutions to the 3D Navier Stokes Equations*, CMP 159 (1994), 329--341 | <https://web.math.ucsb.edu/~sideris/pdffiles/CMP-1994.pdf> | `3dac0788b4295e671b527fafc40009fea5fd442c26bc9e93638ab5b01958ab45` |
| E. Zadrzynska, W. M. Zajaczkowski, *Stability of two-dimensional Navier--Stokes motions in the periodic case*, arXiv:1406.0693v1 | <https://arxiv.org/pdf/1406.0693> | `a3c90a260e30860a8f10cce94e5c871cf4332276fb8b0884384217bd5adeb8aa` |
| J.-Y. Chemin, I. Gallagher, *On the global wellposedness of the 3-D Navier--Stokes equations*, ASENS 39 (2006), 679--698 | <https://www.numdam.org/article/ASENS_2006_4_39_4_679_0.pdf> | `2a6d5b40821f5e0e818a3dee70dd34159d068a34112f18cd6188238a2dcb23b4` |

The deterministic `pdftotext -layout` extractions had SHA-256 values
`eab5a05d...`, `c92cb990...`, `670007c8...`, `41b14f83...`, and
`4e38cafc...`, respectively.  Equations whose minus signs were lost by the old
Gallagher PDF's font encoding were checked against the rendered page.

## Iftimie 1999: exact geometry, nonexplicit gate

### Theorem

Definition 1.2 (journal p. 481) defines

```text
|u|_(s,s')^2
 =sum_(n in Z3)(1+|n_h|^2)^s(1+n3^2)^s' |u_n|^2.
```

Theorem 2.2 (journal p. 497) states: for `0<delta<1`, there is a
positive `C=C(delta)` such that, if

```text
u0=v0+w0,
v0 in L2(T2),
w0 in H^(delta,1/2-delta),
div v0=div w0=0,
mean(v0)=mean(w0)=0,

|w0|_(delta,1/2-delta)
 exp(||v0||_L2^2/(C nu^2)) < C nu,
```

then the three-dimensional periodic equation has a unique global solution.
The theorem explicitly calls the reference evolution the two-dimensional
Navier--Stokes equation "with three components."  The paper is unforced in its
main statement.

### B56 comparison

Set `v0=P0`, `w0=S0`, and `nu=1`.  Smoothness, mean zero, divergence freedom,
the torus, and the 2D3C base all match.  The perturbation norm is exactly

```text
|S0|_(delta,1/2-delta)^2
 =2*2^(1/2-delta)+(8/81)*5^(1/2-delta).             (I)
```

It decreases with `delta`.  Even in the unattained limit `delta -> 1`,

```text
inf_(0<delta<1)|S0|^2
 =2/sqrt(2)+8/(81 sqrt(5))
 =1.4583828063730908...,

inf |S0|=1.2076352124599095....
```

At `delta=1/2`, the norm is the coefficient `L2` norm,
`sqrt(170/81)=1.4487116456...`.  Thus the grades `1,2` do not make the
anisotropic norm tiny.

The remaining gate is

```text
|S0| exp((2 pi)^2 V0/C(delta)) < C(delta).            (II)
```

The primary theorem supplies neither a value nor a computable bound for
`C(delta)`.  Unlike the Gallagher 1997 gate below, the right-hand form
`C exp(-(2 pi)^2 V0/C)` is unbounded as `C -> infinity`, so (II) cannot be
falsified for all positive `C` merely from its algebraic shape.  The factor
`(2 pi)^2` is required because Iftimie's `L2(T2)` norm is unnormalized, whereas
`V0` is the coefficient-space square sum.

Verdict: **UNDECIDABLE**.  This is the best direct theorem candidate, but it is
not an executable certificate for the frozen amplitude.

The endpoint Besov Theorem 3.2 has the same nonexplicit exponential-smallness
structure.  Its dyadic norm and constant are not numerically frozen by the
source, so it does not repair (II).

## Gallagher 1997: one weak estimate and one exact no-go

### Theorems

This primary paper is periodic on `T3`, permits three-component 2D reference
fields, and defines

```text
|a|_Hs^2=sum_(n in Zd)(1+|n|^2)^s |a_n|^2
```

on its p. 5.

Theorem 2.1 gives an `L2/H1` stability estimate for the difference between a
finite-energy 3D solution and its vertical-mean 2D3C solution.  It does not
construct a global strong solution for an arbitrary 3D perturbation; the 3D
finite-energy solution is an input to the estimate.

Theorem 2.3 (p. 4) says there exists a constant `C` such that, for equal
horizontal and vertical viscosities, global well-posedness follows if

```text
||w0||_(H^(1/2)(T3))^2
 +(C/nu)||f-fbar||_(L2_t H^(-1/2))^2
 <= C nu^2 exp[-(C/nu^2) E0^h].                       (III)
```

Here `w0=v0-v0^h`, and `E0^h` is the right side of the 2D energy identity;
for zero force it is `||v0^h||_L2^2`.

### B56 comparison and constant-free rejection

For B56, take `w0=S0`, `v0^h=P0`, `f=fbar=0`, and `nu=1`.  The exact norm is

```text
||S0||_(H^(1/2))^2
 =2 sqrt(2)+(8/81)sqrt(5)
 =3.0492733447461693268783575638....                  (IV)
```

The right side of (III) is `C exp(-C V0)`.  For every `C>0`, putting
`x=C V0` gives

```text
C exp(-C V0)=x exp(-x)/V0 <=1/(e V0)
              =4.8796551477679915...e-13.             (V)
```

Thus (IV) is more than twelve orders of magnitude above the greatest value the
published right side can take.  This conclusion does not guess `C`; it holds
for every positive `C` using the one constant displayed in Theorem 2.3.

Verdicts:

- Theorem 2.1: **APPLIES** as a finite-energy weak stability estimate, but it
  does not answer the global-strong-solution question.
- Theorem 2.3: **DOES NOT APPLY** to B56 because (III) fails for every `C>0`.

The isotropic `H^(1/2)` weight penalizes, rather than discounts, vertical
grades `1,2`.  There is no vertical-frequency loophole here.

## Ponce--Racke--Sideris--Titi 1994: wrong domain and base class

The paper treats a domain in `R3` with zero Dirichlet boundary conditions, or
the whole space in the relevant application.  Its general Theorem 1 assumes an
already known global strong reference solution satisfying

```text
integral_0^infinity ||grad v(t)||_L2^4 dt < infinity,
```

and then supplies an existential perturbation radius `delta>0`.

Theorem 4 (journal p. 333) is the explicit near-2D application:

```text
v0=(v01,v02) in L1(R2) intersect H1(R2),
div v0=0,
w0 in V(R3),
||w0||_(H1(R3))<delta,
```

with the embedded base exactly `(v01,v02,0)`.  The theorem then gives a unique
global strong solution on `R3`.

B56 is periodic, not in `L1(R2)` when extended to the plane, and its natural
base `P0` has a nonzero third component.  Its periodic shear is not an `H1(R3)`
perturbation either.  The paper only comments on a periodic *pipe* for a
different helical application; it does not state a periodic-torus version of
Theorem 4.

Verdict: **DOES NOT APPLY**.  This is a hypothesis failure, independent of the
nonexplicit `delta`.

## Zadrzynska--Zajaczkowski 2014: periodic, but strictly two-component

The paper works on `Omega=[0,L]^3` with periodic boundary conditions and
viscosity `nu>0`.  Its definition of a two-dimensional reference motion is
strictly

```text
v_s=(v_s1(x1,x2,t),v_s2(x1,x2,t),0),
f_s=(f_s1(x1,x2,t),f_s2(x1,x2,t),0).
```

Theorem 1.3 assumes the base hypotheses of Theorem 1.1, a three-dimensional
initial value in `H1(Omega)`, and force differences controlled on every time
slab.  It states that there exists `gamma>0` such that

```text
||u(0)||_(H1(Omega))^2 <= gamma,
Gbar(t) <= epsilon gamma for all t>=0,       0<epsilon<1,
```

implies a unique global strong solution.  The setup introduces constants
`c1,c2,c_s1` only as "some constants"; `gamma` is not evaluated.  The paper's
`H1` norm is the unnormalized sum of spatial-integral derivative norms.

The natural choice `v_s(0)=P0`, `u(0)=S0` is forbidden because `P0` is 2D3C,
not `(v_s1,v_s2,0)`.  Choosing only the first two components of `P0` as the base
moves the large passive-scalar component of `P0` into `u(0)`.  The locked
component ledger already gives its coefficient `H1` seminorm as about
`2.89066e7`, before the unnormalized torus factor.  No numerical `gamma` is
available to compare with this alternate perturbation.

Verdict: **DOES NOT APPLY** to the stipulated `P0+S0` split.  The alternate
two-component split is **UNDECIDABLE**, not a certificate.

There is no anisotropic or vertical-frequency smallness hypothesis in this
theorem: ordinary `H1` charges the `k3=1,2` derivatives.

## Chemin--Gallagher 2006: exact decomposition, nonexplicit interaction gate

Definition 1.2 and Theorem 1 (journal pp. 681--682) use the vertical average
`M`, the heat fluctuation `u_F=exp(t Delta) u0_tilde`, and a three-component
two-dimensional solution `u_2D`.  The paper explicitly notes on p. 683 that the
2D Leray theorem still holds for three-component vector fields.

The hypotheses are, schematically but with the theorem's exact norms,

```text
(H1) ||u0_bar||_L2(T2)
     +||M P(u_F dot grad u_F)||_(L1_t L2(T2)) <= A,

(H2) ||u0_tilde||_(B^(-1)_(infinity,2)) <= A,

(H3) ||(Id-M)P(u_F dot grad u_F)+Q(u_2D,u_F)||
     _(L1_t B^(-1+3/p)_(p,2)) <= B,
```

for `p>3`.  Theorem 1 supplies a positive, nonexplicit `C0` and requires

```text
B exp[C0 A^2(1+A log(e+A))^2] <= C0^(-1).             (VI)
```

The underlying Theorem 4 uses the equivalent perturbation gate

```text
||R0||+||F||
 <=C0^(-1) exp[-C0||u^(0)||_(L2_t Linfinity)^2].      (VII)
```

For B56, `M U0=P0`, `u_F=exp(t Delta)S0`, and
`P(S0 dot grad S0)=0`.  Therefore the mean forcing in (H1) vanishes and the
paper's `u_2D` is precisely the global 2D3C evolution from `P0`.  Structurally,
this is an exact match.  However, already

```text
A>=||P0||_(coefficient L2)=868276.7932117603...,
```

and the cross interaction `Q(u_2D,u_F)` is nonzero.  Neither its full
`L1_t B^(-1+3/p)_(p,2)` norm nor a numerical `C0` is supplied by the source or
the locked exact ledger.  As `C0 -> 0`, the right side of (VII) is not bounded
above, so the algebraic optimization used for Gallagher 1997 cannot reject all
positive `C0`.

Verdict: **UNDECIDABLE**.  The theorem cannot presently be instantiated as a
certificate.

The high-frequency mechanism in the paper's constructed examples uses a
tunable frequency `N -> infinity`.  B56 has only vertical grades `1,2`; support
at those grades alone does not imply the (H3) smallness condition.

## Vertical-frequency/anisotropic conclusion

The requested possible loophole was checked explicitly:

1. Iftimie's anisotropic exponent can reduce the grade-2 contribution by
   choosing `delta>1/2`, but the grade-1 pair leaves the uniform lower bound
   `|S0|>1.2076`.  The unknown theorem constant remains decisive.
2. Gallagher 1997 uses isotropic `H^(1/2)` and its exact gate fails for every
   theorem constant.
3. Zadrzynska--Zajaczkowski uses ordinary `H1`, which penalizes the vertical
   derivative.
4. Chemin--Gallagher uses heat smoothing, but grades `1,2` provide no large
   frequency parameter; the actual cross-interaction Besov norm must be proved.
5. The thin-domain results discussed by Iftimie vary the torus thickness.  B56
   is on the fixed standard torus, so a small-thickness parameter is not
   available.

Therefore no primary theorem audited here turns the four-mode shear into a
certified small perturbation merely from its vertical support.

## Exact truth boundary

- This report proves that Gallagher 1997, Theorem 2.3's displayed sufficient
  condition fails for the exact B56 split.  It does **not** prove failure of the
  Navier--Stokes solution or lower-bound its signed nonlinear remainder.
- **UNDECIDABLE** means the source theorem may or may not cover the datum; its
  published constants/norms are insufficient for a checked decision.  It is
  not a negative theorem.
- No theorem was modified, no secondary source was used for a hypothesis, and
  no constant was guessed.
- No numerical bridge, trajectory, continuation, arbitrary-data result,
  singularity statement, maximality statement, or Clay Millennium claim is
  made.
