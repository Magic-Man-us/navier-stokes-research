# A sixth-order Hilbert-tail residence certificate for the B46 launch

## Result and exact boundary

Retain the B46 horizontal field, signed support graph, sharp cutoff, and terminal notation.  Set

```text
L=2197,              q=4L,
rho=61,              lambda=20,
s=L^2 t.                                                    (1)
```

The exact normalized residence certified here is

```text
S_*=1/1250000000=8*10^(-10).                               (2)
```

For the actual smooth 2D3C Navier--Stokes trajectory and every `0<s<=S_*`,

```text
T(s)>0,
G(s)=2T(s)E_q(s)-F_q(s)X(s)>0,
H_gamma(s)=P(s)G(s)-X(s)^2T(s)>0,
M_P2(s)=q^2X(s)-P(s)>0.                                   (3)
```

The launch values of the first three quantities vanish, so the strict statement deliberately
excludes `s=0`.  Since `X>0`, the second inequality gives `B_q=G/X>0`.  Since `T>0`, the third gives

```text
Gamma=P G/(X^2 T)>1.                                      (4)
```

The physical residence is `tau_*=S_*/L^2`, hence

```text
q^2 tau_*=16S_*=1/78125000=1.28*10^(-8).                 (5)
```

B50 certified `S=10^(-27)`.  Therefore the exact improvement in normalized and parabolic
residence is

```text
S_*/10^(-27)=8*10^17.                                    (6)
```

This theorem concerns one fixed smooth 2D3C orbit.  It is no centered-P1 theorem, no uniform
neighborhood theorem, no weak-solution theorem, and no continuation criterion.
It does not solve the Clay problem.

## Exact prescribed scalar equation

Write the velocity as `u=(v_1,v_2,b)`.  All horizontal modes lie on
`|p|^2=10L^2`.  The planar one-shell Euler term vanishes and heat acts by one scalar eigenvalue, so

```text
v(s)=rho exp(-10s)v_0,
b_s=-Hb+exp(-10s)Ab,
H=-Delta/L^2,
A=-rho v_0 dot grad/L^2.                                 (7)
```

Here `H` is self-adjoint and nonnegative.  The real divergence-free base makes `A` skew-adjoint.
The vertical scalar does not feed back into the horizontal equation, so (7) is the exact 2D3C
Navier--Stokes reduction, not a linearization of an unknown three-dimensional trajectory.

For the ten signed base modes write

```text
r_p=|p|_infinity/L,
c_p=rho |a_p| r_p.
```

If `x_1=(|k_1|+|k_2|)/L` and `h(k)=|k|^2/L^2`, then

```text
|(A_p f)_(k+p)| <= c_p x_1 |f_k|,
|h(k+p)-h(k)| <= 2r_p x_1+10.                            (8)
```

The elementary bounds

```text
x_1/(1+h)<=1,
x_1^2/(1+h)<=2                                           (9)
```

give the exact rational operator constants

```text
C_A=sum_p c_p
   =2914123758954015132/3979371285238477,

C_comm=sum_p c_p(10+4r_p)
   =64109877011300435304/3979371285238477.              (10)
```

Consequently

```text
||Af||_2 <= C_A ||(I+H)f||_2,
||[H,A]f||_2 <= C_comm ||(I+H)f||_2.                    (11)
```

Both estimates are uniform over arbitrary Fourier support.  The proof uses the triangle inequality
over the ten finite shifts, not a finite-support assumption on `f`.

## Sixth-order exact center and residual

Let `b_j=partial_s^j b(0)`.  Repeated differentiation of (7) gives

```text
b_0=b(0),
b_(n+1)=-Hb_n
        +sum_(r=0)^n binom(n,r)(-10)^r A b_(n-r).        (12)
```

The exact center is

```text
p_6(s)=sum_(j=0)^6 b_j s^j/j!.                          (13)
```

Literal complete-Fourier reconstruction gives support counts

```text
10, 102, 522, 1820, 4944, 11300, 22808                  (14)
```

for `b_0,...,b_6`, after exact collision collection.  Define

```text
R_6=p_6'+Hp_6-exp(-10s)Ap_6.                            (15)
```

Expand the exponential through degree six.  The coefficients of degrees zero through five in
`R_6` vanish fieldwise; the degree-six coefficient is nonzero.  For a complete Fourier field set

```text
|f|_(B,1)=sum_k (1+h(k)) |f_k|_1,                       (16)
```

where the coefficient norm is the sum of the absolute rational real and imaginary parts.  On
`0<=s<=S_*`, exact coefficient collection and the alternating exponential remainder give

```text
||(I+H)R_6(s)||_2 <= |R_6(s)|_(B,1) <= K_R s^6,

K_R=sum_(j=6)^12 |R_j|_(B,1) S_*^(j-6)
    +(10^7/7!)S_* sum_(j=0)^6 |A(b_j/j!)|_(B,1)S_*^j.   (17)
```

This is the only role of the coefficientwise norm in the tail estimate.
The weighted Fourier l1 quantities are only exact upper oracles for Hilbert norms of the finite
center and residual.  The propagated error radius is not a Wiener norm.

## Hilbert propagation of the infinite tail

Put `e=b-p_6`, `B=I+H`, and explicitly define

```text
Y(s)=||(I+H)e(s)||_2.                                   (18)
```

The error equation is

```text
e_s=-He+exp(-10s)Ae-R_6.                                (19)
```

Because `B` commutes with `H`,

```text
BAe=ABe+[H,A]e.
```

Skew-adjointness cancels `<Be,ABe>` exactly.  Thus the Hilbert energy inequality gives the sharper
bound

```text
Y'<=C_comm Y+K_R s^6.                                  (20)
```

For the promoted ledger we retain the larger conservative constant

```text
C_grow=C_A^2/2+C_comm
      =4501175644929078748004540231592480720
       /15835395825780528276922761279529.               (21)
```

The additional `C_A^2/2` is a safe heat-absorption allowance; it is not needed for the exact skew
cancellation.  Since `C_grow S_*<1/4000`, the inequality
`exp(x)<=1/(1-x)` yields

```text
Y(s)<=K_Y s^7,
K_Y=K_R/[7(1-C_grow S_*)].                              (22)
```

To justify (20) without presupposing an infinite-support classical Fourier calculation, apply it to
the orthogonal Fourier--Galerkin truncations of (19).  The skew cancellation and (11) are uniform
in the truncation radius.  The resulting `H^2` bound, the parabolic equation, and weak compactness
identify the unique linear scalar limit.  Fatou lower semicontinuity passes (22) to that limit.
The smooth finite-mode launch then gives the actual smooth solution of (7).  No ultraviolet cutoff
remains in the theorem.

## Transfer to the physical diagnostics

Let

```text
C_p(s)=|(I+H)p_6(s)|_(Fourier l1),
Delta_2(s)=2C_p(s)Y(s)+Y(s)^2.                          (23)
```

The exact center cap uses the positive coefficient sum at `S_*`, so it bounds `C_p(s)` throughout
the interval.  Hilbert Cauchy--Schwarz, (11), and the commutator identity

```text
L^(-4)T=(exp(-10s)/2)<b,[H,A]b>.                        (24)
```

give

```text
|E-E_c|       <=Delta_2/2,
|X-X_c|       <=L^2 Delta_2,
|P-P_c|       <=L^4 Delta_2,
|T-T_c|       <=L^4 C_comm Delta_2/2,
|F_q-F_(q,c)| <=L^2 C_A Delta_2.                        (25)
```

The harmless factors `exp(-10s)<=1` have been discarded from the last two upper bounds.  Since
`Y=O(s^7)`, every quotient error in (25), after division by `s^2`, is `O(s^5)`.

For compact notation let `dE,dX,dP,dT,dF` denote the five bounds in (25), with `dT,dF` already
divided by `s^2`, and let `T_c,F_c,G_c,H_c` below also denote their continuous `s^2`-quotients.
Straight product expansion gives the complete signal transfer

```text
dG=2(|T_c|dE+|E_c|dT+dT dE)
   +|F_c|dX+|X_c|dF+dF dX.                              (26)
```

The gamma transfer retains all five groups

```text
dH=|P_c|dG+|G_c|dP+dP dG
   +(2|X_c|dX+dX^2)(|T_c|+dT)
   +|X_c|^2dT.                                          (27)
```

Finally,

```text
dM_P2=16L^2 dX+dP.                                      (28)
```

No sign cancellation is used in (25)--(28).  The exact regression separately reconstructs every
positive product term, and its Pydantic validator rejects omission of any one of them.

## Exact interval certificate

The horizontal base contributions to `E_q,X,P` are enclosed with `exp(-20s)`.  The scalar center
contributions are exact rational polynomials of degree twelve.  The center values of `T/s^2` and
`F_q/s^2` are their exact quotient polynomials multiplied by `exp(-10s)`.  From them the certificate
forms `G/s^2`, `H_gamma/s^2`, and `M_P2` by interval arithmetic.

Partition `[0,S_*]` into 512 exact rational slabs.  On each slab Horner interval evaluation encloses
every center polynomial.  The degree-thirteen odd and degree-twelve even Taylor sums enclose the
two decreasing exponentials; here `20S_*<1`, so the alternating bounds apply directly.  Subtract
(25)--(28) at the upper endpoint of each slab.  The exact run finds no failed slab and gives strict
positive minima for all four diagnostics.  In particular the smallest factored gamma lower bound
is greater than

```text
5*10^59.                                                (29)
```

The 512 exact rational slabs reduce interval dependency relative to the exploratory 128-slab run;
they do not replace the analytic Hilbert-tail estimate.

The test also reconstructs the first four coefficients of all eight center functionals directly
from the full-vector Navier--Stokes jets.  It therefore checks the signs, the sharp projector, the
`L^2` and `L^4` conversions, and the nonlinear products independently of the interval loop.

## Graph, terminal, and truth boundary

Changing the scalar amplitude from B46's reference value to `lambda=20` changes no Fourier
support.  The complete signed transport graph and its terminal remain those sealed in B46.  The
terminal coefficient vanishes through the second scalar jet, while the third jet is the nonzero
sum of the same six shortest path contributions, scaled linearly by `lambda`.  The launch P2 margin
remains strictly positive.

The promoted endpoint is a proved lower residence, not an optimizer.  No assertion is made beyond
`S_*`, even if a finer or differently organized certificate might remain positive there.  The
argument is special to the prescribed one-shell 2D3C reduction and its exact launch data.  It does
not establish a general Galerkin-tail theorem, a scale-uniform observation inequality, a centered
history estimate, or regularity for arbitrary 3D Navier--Stokes data.
