# Pressure--Riccati strong-H5/2 sharpness

## Statement

On the standard periodic torus, let

```text
E=(1/2)||omega||_2^2,
R=integral omega^T S omega,
r=R/E
```

for a nonzero smooth mean-zero divergence-free field, and set `r(0)=0`.
Then there is a universal torus constant `C_*` such that

```text
|r(u)|<=C_* ||u||_(H^(5/2)).                              (1)
```

Thus `Z_r(u)=r(u)` is uniformly bounded on every strong `H^(5/2)` ball. For
every `nu,lambda1>0` and every classical unforced periodic Navier--Stokes
trajectory of viscosity `nu` which satisfies `E(u(t))>0` and `r(u(t))>=0` on
`[0,T]`, every `theta>=1` and `C0>=0` obey

```text
integral_0^T [Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2] dt
 <=r(u(T))-r(u(0)).                                      (2)
```

For the opposite endpoint convention, use `Z=-r`. At `theta=1` and `C0=0`,
(2) is equality. This is a sharpness result for the preceding below-`H^(5/2)`
no-go family, not a useful Riccati damping estimate.

## 1. Critical Sobolev bound

Hölder, the bounded relation between strain and velocity gradient, Sobolev
embedding, and homogeneous interpolation give

```text
|R(u)|
 <=||S||_3 ||omega||_3^2
 <=C ||grad u||_3^3
 <=C ||u||_(Hdot^(3/2))^3
 <=C ||u||_(Hdot^1)^2 ||u||_(Hdot^(5/2)).               (3)
```

For a mean-zero divergence-free periodic field,
`||u||_(Hdot^1)^2=||omega||_2^2=2E`. Dividing (3) by `E` proves
(1), with homogeneous norms first and the displayed inhomogeneous consequence
following immediately. No false endpoint embedding into `W^(1,infinity)` is
used.

For Euclidean heat flow, `r_sigma=G` and the `H^(5/2)` seminorm contracts. Let
`C_R3` be the corresponding Euclidean constant in (1). Every nonzero smooth
compactly supported divergence-free field and every finite heat interval then
satisfy

```text
|integral_0^c G(exp(sigma*Delta)W) d sigma|
 =|r(exp(c*Delta)W)-r(W)|
 <=2 C_R3 ||W||_(Hdot^(5/2)).                            (4)
```

Equation (4) includes all cross-shell and separated-copy interactions. It
rules out an unbounded critical heat-increment ratio, so logarithmic stacking
does not push the localized counterfamily through strong `H^(5/2)`.

## 2. Exact endpoint identity

Along a classical Navier--Stokes trajectory,

```text
E'=R-nu*P,
R'=Qp+nu*Qnu.                                            (5)
```

With

```text
Qcal_nu=(Qp+nu*Qnu)/E+nu*r*P/E,
```

differentiating `r=R/E` gives the exact identity

```text
r'=Qcal_nu-r^2.                                          (6)
```

On an interval where `r>=0`, substitute (6):

```text
Qcal_nu-theta*r_+^2-C0*nu^2*lambda1^2
 =r'+(1-theta)r^2-C0*nu^2*lambda1^2
 <=r'                                                    (7)
```

when `theta>=1`. Integration proves (2).

## 3. Exact ceiling and next gate

The coefficient range in (2) cannot yield the desired Riccati damping. That
damping requires `theta<1`. When `C0=0`, `Z=r` then leaves exactly the positive
history

```text
(1-theta) integral_0^T r_+(u(t))^2 dt.                   (8)
```

For `C0>=0`, (8) is the only positive nonconstant residual; the remaining
term is `-C0*nu^2*lambda1^2*T`.

The next admissible route must control (8), or an equivalent named
continuation quantity, using a property of the true pressure/Leray structure
which fails for Tao's averaged nonlinearity. Generic energy, scaling, Sobolev,
or Calderon--Zygmund estimates do not pass that filter.

This result does not cover intervals crossing into `r<0`, does not control the
history (8), proves no continuation estimate, and proves neither global
regularity nor blowup. It does not solve a Clay case.
