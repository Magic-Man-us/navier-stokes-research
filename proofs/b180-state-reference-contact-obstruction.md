# B180 exact state/reference contact obstruction

## Scope and result

Work on

```text
T3=(R/(2*pi*Z))^3,
Lambda=-Delta,
E(u)=(1/2)(u,u)_E,
R(u)=E'(u)=(u,N(u)-nu Lambda u)_E,
```

with `nu>0`. Let `w` be the exact B175 stationary shape. B175 and B179 prove

```text
S(w)>0,       D log Theta(w)=0 in X*,       w is smooth.
```

This packet proves, with an exact rational upper bound, that

```text
0<Theta(w)<1/51200<1.                                      (1)
```

At the unique positive-production ray optimum `u_*=c_theta w`, it then constructs a unique
implicit positive number `z_*` and a reference enstrophy `E_ref<E(u_*)` for which `u_*` lies
exactly on a logarithmic efficiency barrier. The barrier gap points strictly toward its adverse
side:

```text
F(0)=0,       F'(0)>0,       G(u_*)<0.                     (2)
```

The reference enstrophy is not the actual initial enstrophy of the solution launched at `u_*`.
Consequently (2) is an exact obstruction to an all-state, all-reference instantaneous barrier
inequality, not a realized canonical first contact. It does not refute a condition restricted to
contacts reachable from their fixed initial datum. It uses no `E''` convolution and proves no
blowup, global continuation, unrestricted regularity, or Clay claim.

## Execution provenance

A fresh `python -m ns_persistence.certification.stationary_shape_contact_obstruction` process
executes both package initializers and twelve additional project modules before it executes the
B180 module. The certificate records an ordered, typed, current-byte SHA-256 closure for all
fourteen package-import files. The promoted evidence summary separately locks the executing B180
source itself as its `python_source` artifact.

These package-import files are execution provenance, not theorem inputs. The B168, B170, B175,
and B179 theorem dependencies remain a separate sixteen-artifact ledger. B180 parses the needed
historical certificate fields through local strict replay models, so the historical B170, B175,
and B179 Python modules and their transitive imports are not executed during this proof replay.

## Active normalization

The displayed torus has periodic side length

```text
L=2*pi.
```

We retain `L` in the efficiency and barrier formulas below so their physical scaling remains
visible. The periodic cubic estimate uses

```text
gamma=27/(8*pi^4),
theta(u)=nu^3 R(u)/[gamma E(u)^3].                          (3)
```

The coefficient `gamma` is unchanged under transfer between periodic side lengths. For a
nonconstant shape `v`, put

```text
e=E(v),       S=(v,N(v))_E,       D=(v,Lambda v)_E.
```

On its positive amplitude ray,

```text
E(c v)=e c^2,
R(c v)=S c^3-nu D c^2.                                    (4)
```

When `S>0`, direct differentiation gives

```text
c_theta=4 nu D/(3S),
Theta(v)=max_(c>0) theta(c v)
        =27 S^4/(256 gamma e^3 D^3)
        =pi^4 S^4/(32 e^3 D^3).                            (5)
```

The B175 objective

```text
4 log S-3 log e-3 log D
```

omits only the constant `log[27/(256 gamma)]`. Its certified stationarity is therefore exactly
stationarity of `log Theta` in the convention (5).

## A strict rational upper bound for the B175 root

The exact B168 Machin enclosure gives

```text
pi<355/113<22/7,       pi^4<100.                            (6)
```

B170 encloses the `v12` center by

```text
D(v12)<1666467/500000<4,
10709/250000<S(v12)<42837/1000000.                          (7)
```

B175 proves

```text
||w-v12||X<R0=1917/1000000000000<1/100000000,
e(w)>597/500>1,
D(w)>833/250>1,
S(w)>8567/200000>0.                                        (8)
```

The upper bound on `S(w)` must be reconstructed separately. The serialized
`d3.stretching_minus` interval is a lower denominator envelope; its upper endpoint is not an
upper enclosure of the root stretching and is not used here. The polarized cubic estimate with
`C_cub=143/500<1` instead gives

```text
S(w)
 <=S(v12)+C_cub[3D(v12)R0+3sqrt(D(v12))R0^2+R0^3]
 <42837/1000000
   +(143/500)[3*4*R0+3*2*R0^2+R0^3]
 <1/20.                                                     (9)
```

Every comparison in (6)--(9) is an exact rational comparison. Substitution in (5) yields

```text
0<Theta(w)
 <100(1/20)^4/32
 =1/51200
 <1,                                                        (10)
```

which proves (1). No floating evaluation of `Theta(w)` occurs.

## The unique ray optimum

Put

```text
x=c/c_theta.
```

Equations (4)--(5) give the exact factorization

```text
theta(c w)=Theta(w) psi(x),
psi(x)=(4x-3)/x^4.                                         (11)
```

Positive production is equivalent to `x>3/4`. On this domain,

```text
psi'(x)=12(1-x)/x^5.                                       (12)
```

Thus `x=1` is the unique positive-production maximum, `psi(1)=1`, and
`psi'(1)=0`. Define

```text
u_*=c_theta w,       E_*=E(u_*),       R_*=R(u_*).
```

Substitution of `c_theta` in (4) gives, without enclosure,

```text
R_*=16 nu^3 D^3/(27 S^2)>0.                                (13)
```

## Full saturation stationarity

The scale-invariant maximum in (5) obeys the exact envelope differential identity

```text
D log theta(c_theta w)=(1/c_theta)D log Theta(w).           (14)
```

Indeed, differentiating `log theta` at the ray optimum makes the coefficient of the radial
variation vanish by (12); the remaining `DS`, `De`, and `DD` terms are exactly `1/c_theta` times
the differential of `4 log S-3 log e-3 log D`. B175 therefore gives

```text
D log theta(u_*)=(1/c_theta)D log Theta(w)=0 in X*.         (15)
```

B179 supplies a smooth local projected Navier--Stokes solution through `u_*`. Applying (15) to
its material velocity gives

```text
d/dt log theta(u(t))|_(t=0)=0.                             (16)
```

B179's strict negative second derivative concerns `log Theta` along this solution. It is not
needed for (15)--(16), and it is not substituted for the first-contact derivative below.

## The implicit reference contact

Define

```text
q(z)=(1+z)e^(-z),       z>=0.
```

Then

```text
q(0)=1,
q'(z)=-z e^(-z)<0 for z>0,
q(z)->0 as z->infinity.                                    (17)
```

By (10) and (17), there is a unique `z_*>0` such that

```text
(1+z_*)e^(-z_*)=Theta(w).                                  (18)
```

No numerical approximation to `z_*` is introduced. Put

```text
E_ref=E_* e^(-z_*),
C0=gamma L E_ref/nu^2,
Acal=L nu R/E^2,
F=Acal-C0[1+log(E/E_ref)].                                 (19)
```

The exact scale-conversion identity is

```text
theta=(nu^2/(gamma L)) Acal/E.                             (20)
```

At `u_*`, equations (11), (18), and (20) give

```text
Acal_*
 =(gamma L/nu^2)E_*Theta(w)
 =(gamma L/nu^2)E_*e^(-z_*)(1+z_*)
 =C0(1+z_*).                                                (21)
```

Also `log(E_*/E_ref)=z_*`, so (20) proves

```text
F(0)=0.                                                     (22)
```

## Strict adverse sign

Logarithmically differentiate (20). At the state (16),

```text
Acal'(0)/Acal_*=R_*/E_*.                                   (23)
```

The derivative of the barrier term in (19) is `C0 R_*/E_*`. Therefore (21) gives

```text
F'(0)
 =(Acal_*-C0)R_*/E_*
 =Acal_* [z_*/(1+z_*)] R_*/E_*
 >0.                                                        (24)
```

For comparison with the existing division-free contact defect, put

```text
Q=E E''-2R^2,
G=C0 R^2-Acal Q.                                           (25)
```

The exact logarithmic material identity is

```text
d/dt log theta=(R/E)[Q/R^2-1].
```

Equations (13) and (16) therefore also give

```text
Q_*=R_*^2.                                                  (26)
```

Direct differentiation of `Acal=L nu R/E^2` gives

```text
Acal'=L nu Q/E^3.
```

At a contact, multiply the derivative of `F` by the positive factor
`Acal E^3/(L nu)`. Using `Acal=L nu R/E^2` in the barrier term yields the exact identity

```text
[Acal E^3/(L nu)]F'
 =Acal(EE''-2R^2)-C0R^2
 =-G.                                                       (27)
```

Equations (24), (26), and (27) prove

```text
G(u_*)
 =(C0-Acal_*)R_*^2
 =-C0 z_* R_*^2
 <0.                                                        (28)
```

The sign is obtained without reconstructing `E''`: (25) is an algebraic identity, and all sign
information comes from `z_*>0`, `R_*>0`, and the positive definitions.

## Why this is not a canonical realized first contact

The construction deliberately uses

```text
E_ref=E_*e^(-z_*)<E_*.
```

If the Navier--Stokes solution is launched at `u_*`, its actual initial enstrophy is instead
`E0=E_*`. The canonical coefficient tied to that launch is

```text
C0_launch=gamma L E_*/nu^2.
```

Equation (19) and `theta(u_*)=Theta(w)<1` then give

```text
Acal(u_*)=Theta(w)C0_launch<C0_launch.                      (29)
```

Thus `u_*` starts strictly below its canonical barrier. No earlier solution segment from a datum
with enstrophy `E_ref` is constructed in this packet, and this packet does not decide reachability
of the adverse state/reference pair. Merely defining an implicit `z(t)` at a later state would not
close this gap: a canonical contact would additionally require `E(t)e^(-z(t))=E(0)`, exclusion of
every earlier crossing, and control of the intervening solution segment. The proved conclusion is
exactly

```text
EXACT_STATE_REFERENCE_CONTACT_OBSTRUCTION_ONLY.
```

It blocks promotion of B179's local shape curvature to an all-state, all-reference instantaneous
barrier sign. A history- or reachability-restricted barrier remains logically open.
