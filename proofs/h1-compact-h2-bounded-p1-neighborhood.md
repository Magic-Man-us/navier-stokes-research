# An H1 neighborhood with an H2 cap has one fixed local P1 cutoff

## Exact scope

This packet extracts the compactness mechanism behind B36 without using its isolated-wave
geometry. Let `w_*` be any smooth, real, mean-zero, divergence-free periodic datum with positive
enstrophy stretching. Fix an inhomogeneous `H^2` cap `M_0>||w_*||_(H^2)` and a scale parameter
`eta>=1`. Then one finite cutoff `q`, one `H^1` radius `epsilon`, and one common time `h` work for
every datum in that capped neighborhood: the trajectories stay in the positive chart, satisfy
P2, have two-sided bounds on the division-free signal `J_q`, and therefore satisfy fixed-`q`
forward and centered P1 estimates on every contained window.

The `H^2` cap and positive-stretching base are essential to this statement. An exact planar
family at the end converges strongly in `H^1` with a uniform `H^2` bound but has zero stretching;
for every fixed integer cutoff `q>=1` its forward-P1 ratio diverges at least quadratically in `n`.
The result is local and smooth.
It is not cutoff-uniform, weakly closed, a continuation theorem, a global-regularity theorem, or a
solution of the Clay Millennium problem.

Work at unit viscosity with

```text
x_theta=N(x)-Lambda x,             N(x)=P_Leray(x cross curl x).       (1)
```

Use the physical quantities

```text
X=||Lambda^(1/2)x||_2^2,           P=||Lambda x||_2^2,
T=(Lambda x,N(x))_2,               D=P/X,
E_q=(1/2)||P_qx||_2^2,             F_q=(P_qx,P_qN(x))_2,
B_q=2TE_q/X-F_q,
J_q=P^(1/4)X^(-5/4)B_q.                                      (2)
```

On `T>0`, `B_q=T delta_q` for `delta_q=2E_q/X-F_q/T`, so positivity of `T` and `B_q` is exactly
the positive-gap chart without dividing by a potentially small stretching scalar.

## Uniform local theory and compactness below H2

Periodic `H^2` local well-posedness gives `h_0>0` and `M<infinity`, depending only on `M_0`, such
that all data with `H^2` norm at most `M_0` have a unique strong solution on `[0,h_0]` and

```text
sup_(0<=theta<=h_0)||x(theta)||_(H^2)<=M.                   (3)
```

Let `x_*` be the trajectory from `w_*` and `z=x-x_*`. The mixed product estimate

```text
||N(x)-N(x_*)||_2
 <=C[||z||_6||grad x||_3+||x_*||_infinity||grad z||_2]
 <=C_M||z||_(H^1)                                          (4)
```

is the correct estimate at this level. Pairing the difference equation with `Lambda z`, absorbing
one half of `||z||_(H^2)^2`, and applying Gronwall gives, after decreasing `h_0` if needed,

```text
sup_(0<=theta<=h_0)||z(theta)||_(H^1)
 <=C_M||x(0)-w_*||_(H^1).                                  (5)
```

Interpolation between (3) and (5) is the compactness gain that B36 obtained by its explicit heat
layer. In particular,

```text
sup_(0<=theta<=h_0)||z(theta)||_(H^(3/2))
 <=(C_M epsilon)^(1/2)(2M)^(1/2).                          (6)
```

There is no claim of strong `H^2` convergence.

## The nonlinear scalars that survive H1 compactness

In vorticity form, `T` is a trilinear integral containing three first derivatives. The endpoint
embedding `H^(1/2)(T^3)->L^3(T^3)` therefore gives

```text
|T(u)-T(v)|
 <=C(||u||_(H^(3/2))^2+||v||_(H^(3/2))^2)
      ||u-v||_(H^(3/2)).                                   (7)
```

Thus (6) transfers the strict positive stretching of `x_*` to the whole neighborhood on a short
common interval.

For a fixed sharp cutoff, self-adjointness, incompressibility, and integration by parts give

```text
F_q(u)=(P_qu,N(u))=integral u tensor u : grad P_qu.         (8)
```

Finite-rank Bernstein estimates make `E_q` and `F_q` locally Lipschitz in `L^2`:

```text
|E_q(u)-E_q(v)|+|F_q(u)-F_q(v)|
 <=C_(q,M)||u-v||_2.                                       (9)
```

The constant may grow with `q`; no cutoff-uniform compactness is hidden in (9). Enstrophy `X` is
continuous in `H^1`. Palinstrophy `P` need not converge, but (3) bounds it from above, while the
zero-mean spectral gap gives `P>=X`.

## Selecting one cutoff after the packet bound

At the base datum,

```text
E_q(w_*) ->(1/2)||w_*||_2^2,
F_q(w_*) ->(w_*,N(w_*))_2=0.                              (10)
```

Consequently

```text
B_q(w_*) ->T(w_*)||w_*||_2^2/X(w_*)>0.                    (11)
```

The signed sequence `delta_q` need not be monotone in `q`; only the eventual positivity in
(10)--(11) is used. First choose preliminary `h_0` and `epsilon` so that `X>=X_->0`. Equation (3)
then gives the packet bound

```text
D<=D_*:=M^2/X_-.                                           (12)
```

Choose one integer `q` large enough that both `B_q(w_*)>0` and

```text
q>=eta sqrt(D_*).                                           (13)
```

Now keep that `q` fixed. Continuity of the base trajectory, followed by (5)--(9) and a final
decrease of `h` and `epsilon`, supplies constants

```text
T>=t_->0,             B_q>=b_->0,
X_-<=X<=X_+,          P<=M^2,             D<=(q/eta)^2     (14)
```

for every admissible trajectory on `[0,h]`. This proves the full positive chart and P2.

The division-free form in (2) avoids any unstable quotient. From `P>=X` and (14), with a finite
upper bound `B_q<=b_+`,

```text
j_-:=b_-/X_+ <=J_q<=M^(1/2)X_-^(-5/4)b_+=:j_+.             (15)
```

Let `0<c_0<=q^2h`. Every forward interval
`[theta,theta+c_0q^(-2)]` contained in `[0,h]` satisfies

```text
boxed:
J_q(theta)^2
 <=[j_+^2/(c_0j_-^2)] q^2
   integral_theta^(theta+c_0q^(-2))J_q(s)^2 ds.             (16)
```

Every centered interval of half-width `c_0q^(-2)` contained in `[0,h]` satisfies the same estimate
with constant `j_+^2/(2c_0j_-^2)`. The constants and cutoff depend on
`w_*,M_0,eta`; (16) is uniform only inside that one local packet.

Equivalently, if `w_n->w_*` strongly in `H^1` and `sup_n||w_n||_(H^2)<infinity`, then for every
`eta>=1` there are packet-dependent `q,h,N,c_0,C` for which (14)--(16) hold for all `n>=N`. A
finite prefix is not controlled by convergence alone.

## Exact boundary when positive stretching is removed

The division-free signal remains defined at `T=0`, and there P1 can genuinely fail. For `n>=5`
set

```text
p=(0,1,0),       k=(n,n,0),       ell=(-n,1-n,0),

hat u_n(p)=(1,0,0),
hat u_n(k)=n^(-3)(-n,n,0),
hat u_n(ell)=i n^(-3)(n-1,-n,0),                           (17)
```

and impose Hermitian symmetry. All modes and coefficients are planar and transverse. Put
`lambda_n=|ell|^2=2n^2-2n+1`. Direct rational convolution gives, for every fixed sharp cutoff
containing `p` but excluding `k,ell`,

```text
X_n=2+8/n^2+2lambda_n^2/n^6,
P_n=18+2lambda_n^3/n^6,
E_q=1,             T_n=0,             F_q=2(2n-1)/n^5.    (18)
```

Hence `u_n->u_0` strongly in `H^1`, where `u_0` is the shear supported at `+-p`, and
`sup_n||u_n||_(H^2)<infinity`. Moreover `2<X_n<3`, `18<P_n<34`, and

```text
J_q(0)^4
 =P_n[2(2n-1)/n^5]^4/X_n^5
 >=(32/27)n^(-16).                                         (19)
```

This is not merely an initial-jet example. Planarity and the `x`-frequency sublattice `n Z` are
invariant under (1). Write the actual solution as its `x`-average shear plus the nonzero part,

```text
u_n=L_n+h_n,             L_n=(U_n(y,theta),0,0).            (20)
```

The shear has `N(L_n,L_n)=0`. The exact projected energy identity and the nonzero-`x` spectral gap
give

```text
(1/2)d||h_n||_2^2/dtheta+||grad h_n||_2^2
 =-integral (h_n)_i(h_n)_j partial_j(L_n)_i,

||h_n(theta)||_2^2<=8n^(-4)exp(-n^2theta)                  (21)
```

for all sufficiently large `n` on one common `H^2` interval. The one-dimensional Sobolev bound
on `grad L_n` is uniform there.

Low--low interactions vanish and low--high interactions retain nonzero `x` frequency. Therefore

```text
F_q(theta)
 =integral (h_n)_i(h_n)_j partial_j(P_qL_n)_i,

|F_q(theta)|<=C_(q,M)n^(-4)exp(-n^2theta).                 (22)
```

Every planar trajectory has `T=0`. Uniform local `H^2` control also gives `X>=1` and `P<=M^2`, so
(2), (21), and (22) imply, for `c_0q^(-2)<=h`,

```text
integral_0^(c_0q^(-2))J_q(theta)^2dtheta<=C_(q,M)n^(-10). (23)
```

Equations (19) and (23) force

```text
J_q(0)^2/[q^2 integral_0^(c_0q^(-2))J_q^2]
 >=c_(q,M)n^2 ->infinity.                                  (24)
```

The fixed `q` may be chosen large enough, before sending `n->infinity`, that P2 also holds on the
common interval. Thus the obstruction is the loss of the positive chart, not a failure of scale
eligibility.

## Truth boundary

- The positive theorem is an open `H^1` neighborhood theorem intersected with a bounded `H^2`
  packet. It strictly generalizes the compactness mechanism used for the special B34 family.
- The cutoff is selected after the packet bound. Neither a preassigned universal cutoff nor a
  cutoff-uniform constant follows, because the Bernstein constant in (9) grows with `q`.
- Without the uniform `H^2` cap, strong `H^1` convergence does not bound `D`; a frequency-`n`
  perturbation of amplitude `n^(-3/2)` already has this defect.
- The planar family proves that positive stretching is necessary for this neighborhood theorem
  and that the division-free extension alone does not satisfy P1. It lies outside B30's
  positive-stretching chart and therefore is not a counterexample to B30.
- No Galerkin-uniform estimate, weak compactness, terminal trace, continuation criterion,
  global-regularity theorem, or Clay solution follows.
