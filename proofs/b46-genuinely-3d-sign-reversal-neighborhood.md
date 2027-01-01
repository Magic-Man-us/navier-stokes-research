# A genuinely three-dimensional open neighborhood of the B46 sign reversal

## Result

Retain the smooth 2D3C B46 orbit at scalar scale `lambda=20`, unit viscosity, dilation

```text
L=2197,                 rho=61,                 s=L^2 t,
q=4L,                   S_H=19/20000000000.                    (1)
```

The B52 certificate proves strict positive and negative `H_gamma` signs on this orbit.  This proof
transfers those signs to an explicit open set of genuinely three-dimensional `H^2` data.  The set
is extremely small, but it is nonempty, exact, and transverse to every planar Fourier-support
subspace.

Put

```text
C_L=582583,                         C_N=5 C_L/2,
M_0=77 rho+(C_p+K_Y S_H^7)/L,
A=C_N(2M_0+1),                      K=A+A^2/2,
N=93452058075=ceil(K S_H).                                  (2)
```

Here `C_p` and `K_Y` are recomputed at the B52 common horizon `S_H`; no shorter-horizon B51
constant is substituted.  Define the two symbolic dyadic radii

```text
eta_H=2^(-110),
delta_0=2^(-(2N+111)).                                      (3)
```

The enormous power in `delta_0` is never materialized as an integer.  It is an exact exponent
certificate.

Let `u_46(0)` be the physical B46 datum and let `e_3` be the Hermitian shear supported at
`k_3=+(0,0,1)` and `-k_3`, with real velocity polarization `(1,0,0)` at the positive mode.  Set

```text
eta_3=delta_0 L^2/[8(L^2+1)],
u_*=u_46(0)+eta_3 e_3.                                      (4)
```

In the physical Hilbert norm

```text
R_L(f)=||(I-Delta/L^2)f||_2,                                (5)
```

the open ball

```text
O={u_0: R_L(u_0-u_*)<eta_3/4}                               (6)
```

is a genuinely three-dimensional open ball.  Every mean-zero divergence-free datum in `O` has a
unique strong solution through `0<=s<=S_H`, remains within physical `R_L` distance `eta_H` of the
B46 orbit, has `Gamma>1` at `s=1/(2*10^9)`, and has `Gamma<1` throughout the B52 negative slab

```text
[13/16000000000,4063/5000000000000].                        (7)
```

On these two promoted sets `X,P,T,G`, and `M_P2=q^2X-P` retain the strict signs required to define
`Gamma=PG/(X^2T)`.  Continuity gives at least one intervening zero of `H_gamma`, but the present
ledger does not preserve `T,G>0` on the whole bridge.  There is therefore no Gamma=1 crossing claim.
This is an open-set pair of opposite observations, not a centered-history estimate or continuation
theorem.

## Exact lattice product bound

Use normalized-average Fourier coefficients on the periodic torus and write

```text
H=-Delta/L^2,                 B=I+H,
b(k)=1+|k|^2/L^2.                                            (8)
```

Counting the integer lattice points on the max-norm shell `|k|_infinity=n` by `24n^2+2`, then
bounding the Euclidean weight `b(k)^(-2)` on those shells, gives the rational bound

```text
sum_(k in Z^3) b(k)^(-2)
 <=32L^3+12L^2+20L/3+1
 <582583^2.                                                   (9)
```

The preceding integer fails this same explicit shell bound:

```text
582582^2<32L^3+12L^2+20L/3+1.                               (10)
```

Thus Cauchy--Schwarz convolution gives the safe algebra constant `C_L=582583`.  The elementary
weight inequality

```text
sqrt(b(p+k)) |k|/L <= b(p)/2+2b(k)                           (11)
```

and the norm-one Leray projector give, for the scaled bilinear Navier--Stokes term
`N_L(f,g)=-L^(-1) P(f dot grad g)`,

```text
||B^(1/2)N_L(f,g)||_2 <= C_N ||Bf||_2 ||Bg||_2,
C_N=5C_L/2.                                                  (12)
```

The same estimate holds first on finite Fourier sums and then on `H^2` by density.  There is no
hidden smoothness or finite-support hypothesis in (12).

## Difference energy and exact symbolic Gronwall bound

Normalize physical velocity by `v=u/L`.  In scaled time it solves

```text
v_s+Hv=N_L(v,v).                                             (13)
```

For two strong solutions `v` and `v_46`, put `W=v-v_46` and

```text
R=||BW||_2,                   Z=||H^(1/2)BW||_2.              (14)
```

The spectral identity needed at the derivative endpoint is exact:

```text
||B^(3/2)W||_2^2=R^2+Z^2.                                  (15)
```

Pair the Galerkin difference equation with `B^2W`.  The nonlinear difference is
`N_L(W,v)+N_L(v_46,W)`.  Equations (12) and (15) yield

```text
(1/2)(R^2)' + Z^2
 <=C_N(||Bv||_2+||Bv_46||_2) R(R+Z).                         (16)
```

The literal horizontal shape satisfies

```text
V_shape=2(10alpha^2+10+30epsilon^2)<49.                      (17)
```

All five base modes have `H` eigenvalue 10, so `sqrt(V_shape)<7` gives the horizontal cap
`11*7*rho=77rho`.  The B51 center plus B52 tail oracle therefore gives, throughout
`0<=s<=S_H`,

```text
||Bv_46||_2<=77rho+(C_p+K_Y S_H^7)/L=M_0.                   (18)
```

Bootstrap `R<1`.  Then `||Bv||_2<=M_0+1`, so (16), Young's inequality, and (2) give

```text
(1/2)(R^2)'+(1/2)Z^2 <=(A+A^2/2)R^2=K R^2,
R(s)<=exp(Ks)R(0).                                           (19)
```

Because `N=ceil(KS_H)` and `e<4`,

```text
exp(KS_H)<4^N.                                                (20)
```

An initial physical bound `R_L(u_0-u_46(0))<delta_0` means
`R(0)<delta_0/L`.  Therefore (3), (19), and (20) imply

```text
R_L(u(s)-u_46(s))=L R(s)
 <delta_0 4^N=2^(-111)<eta_H.                                (21)
```

This strict estimate closes the `R<1` bootstrap.  Standard Fourier Galerkin solutions obey (19)
with constants independent of the cutoff.  Weak compactness, lower semicontinuity, and the usual
`H^2` local uniqueness pass the estimate to the limit.  If a maximal Galerkin/strong interval
ended before `S_H`, (18)--(21) would keep its `H^2` norm bounded, contradicting the `H^2`
continuation alternative.  This is the complete local-existence step; it does not assume that the
perturbed solution is already smooth through the target window.

## Full diagnostic transfer

For clarity, let the physical base cap be

```text
U_H=L M_0=77rho L+C_p+K_Y S_H^7.                             (22)
```

If `R_L(u-u_46)<=eta`, the exact quadratic and cubic perturbation radii are

```text
r_2=2U_H eta+eta^2,
r_3=3U_H^2 eta+3U_H eta^2+eta^3.                             (23)
```

The physical primitive errors are

```text
dE=r_2/2,                    dX=L^2 r_2,
dP=L^4 r_2,                 dT=L^3 C_L r_3,
dF=L C_L r_3.                                                (24)
```

For each B52 point or slab, take the maximum absolute base values
`Ebar,Xbar,Pbar,Tbar,Fbar,Gbar` from its complete center-plus-Hilbert-tail enclosure.  No center
value is used without its B52 error.  The full signal error is

```text
dG=2(Tbar dE+Ebar dT+dT dE)
   +Fbar dX+Xbar dF+dF dX,                                   (25)
```

and the full gamma error is

```text
dH=Pbar dG+Gbar dP+dP dG
   +(2Xbar dX+dX^2)(Tbar+dT)+Xbar^2 dT.                      (26)
```

Finally,

```text
dM_P2=q^2 dX+dP.                                             (27)
```

The exact Fraction regression reconstructs every term in (23)--(27).  It finds:

```text
eta=2^(-100):  the negative-H margin fails,
eta=2^(-101):  every promoted margin passes,
eta=2^(-110):  every promoted margin passes.                 (28)
```

The theorem deliberately promotes the round conservative value `eta_H=2^(-110)`.  At that value
the negative-slab gamma error is between `10^(-3)` and `2*10^(-3)` of the exact base margin.  Thus
the sign transfer is strict and includes `X,P,T,G,H_gamma,M_P2` at the positive point and negative
slab; it is not inferred from a decimal sample.

## Rank three, planar separation, and nonlinear activity

Two literal B46 base modes and the new shear mode are

```text
p_-=(-3L,-L,0),             p_+=(-3L,L,0),
k_3=(0,0,1).                                                  (29)
```

Their exact determinant is

```text
det(p_-,p_+,k_3)=-6L^2.                                     (30)
```

Hence the center has rank-three Fourier support.  The physical `R_L` norm of the shear in (4) is

```text
R_L(eta_3e_3)^2=delta_0^2/32.                               (31)
```

Any plane containing both `p_-` and `p_+` is the plane `k_3=0` and therefore misses the shear.
Using `sqrt(1/32)>1/8`, then subtracting the whole ball radius, gives the exact lower clearance

```text
delta_0/8-eta_3/4
 >[3L^2/(32(L^2+1))]delta_0>0.                               (32)
```

Any other plane misses at least one of the two old Hermitian mode pairs.  The smaller pair has
raw `L^2` norm squared `20rho^2L^2` and physical `R_L` norm squared
`121*20rho^2L^2=2420rho^2L^2`, so its distance is much larger than (31).  Thus the entire ball
(6) has positive distance from the union of planar Fourier-support subspaces.

Moreover,

```text
R_L(eta_3e_3)<delta_0/4,
eta_3/4<delta_0/32,
delta_0/4+delta_0/32=9delta_0/32<delta_0.                    (33)
```

Every datum in (6) therefore lies in the initial physical `delta_0` ball required by (20).

This transverse mode is dynamically visible.  Direct exact convolution of the literal B46 base
with the unit shear gives a nonzero mixed interaction on 20 modes.  At
`(-3L,-L,1)` its coefficient is

```text
i*(3515013259003863938635275/3979371285238477,
  -10545039777011591815905825/3979371285238477,
  0).                                                         (34)
```

Multiplication by the positive symbolic amplitude `eta_3` preserves nonvanishing.  Thus the
genuinely three-dimensional open ball is not based on a dynamically decoupled dummy mode.

## Truth boundary

This packet proves a short-time, unit-viscosity, strong-`H^2` open-neighborhood transfer of one
specific B46/B52 `Gamma` sign reversal.  It does not prove P1, does not prove blowup, does not give
a cutoff-uniform persistence theorem, and does not solve the Clay problem.  The radius is a valid
exact existence certificate, not a useful numerical stability scale.  No statement here extends
the B52 signs past `S_H`, asserts any `Gamma=1` crossing, or turns the local
sign reversal into a global Navier--Stokes conclusion.
