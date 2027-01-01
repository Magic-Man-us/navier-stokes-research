# A common Fourier fiber defeats every positive monotone scale-critical shell envelope

## Exact theorem and scope

Let `r=h_perp` be the moving endpoint-normal residual at the production threshold, with the
orthogonal complement taken in the enstrophy metric after projecting `h` away from the moving
frame `span{Y,Z}`. For each squared Fourier radius `m`, let `E_m` be the enstrophy of `r` on that
shell. Given any fixed state-independent `C^1` profile
`psi:(0,infinity)->(0,infinity)` with `psi'>=0`, define

```text
F_psi=sum_m psi(m/D) E_m.                                (1)
```

This is not another scalar weight `Phi(S,D)||r||_E^2`: different Fourier shells can receive
different weights. The normalized coordinate `m/D` also makes (1) invariant under critical integer
dilation.

Two exact six-representative Fourier states at the same normalized `(S,D)` point prove

```text
(F_psi)_tau(v_+)>0,                 (F_psi)_tau(v_-)<0    (2)
```

for every such profile. Thus no positive monotone scale-critical isotropic shell envelope of this
residual has a universal nonnegative or universal nonpositive threshold derivative.

The result is statewise and instantaneous. It does not exclude nonmonotone or signed profiles,
anisotropic or helical multipliers, off-diagonal shell couplings, a normal projector rebuilt in a
different metric, or genuinely nonlocal-in-time observables. It gives no persistence,
continuation, blowup, or regularity theorem and does not solve the Clay Millennium problem.

## The complete moving residual derivative

Use coefficient-sum Parseval, `Lambda=-Delta`, and a unit-enstrophy shape with

```text
N=N(v),
S=(v,N)_E>0,
D=(v,Lambda v)_E>0,

Y=N/(2S)-v/2,
Z=N/S-Lambda v/D,
V=3Z/2,
h=grad_E^T log(S/D).                                    (3)
```

Let `L:R^2->T_v` have columns `Y,Z`, put `G=L^*L`, and assume `det G>0`. Define

```text
alpha=G^(-1)L^*h,                 r=h-L alpha.           (4)
```

All derivatives below are sphere-covariant derivatives along the actual threshold velocity `V`.
Writing a dot for `nabla_V`, exact differentiation of the normal equations gives

```text
G_dot=L_dot^*L+L^*L_dot,
b_dot=L_dot^*h+L^*h_dot,
G alpha_dot=b_dot-G_dot alpha,

r_dot=h_dot-L_dot alpha-L alpha_dot.                    (5)
```

The final field in (5) is sphere-tangent projected. Although `(r,L alpha_dot)_E=0` after summing
all Fourier modes, this term does not vanish shell by shell. It is therefore essential for (1).
The executable certificate reconstructs `h_dot`, both columns of `L_dot`, `G_dot`, `b_dot`, and
`alpha_dot`; solves the differentiated normal equations; applies the final tangent projection;
and verifies

```text
(r_dot,L_i)_E+(r,(L_i)_dot)_E=0,          i=1,2.         (6)
```

It also verifies that deleting `-L alpha_dot` changes the exact shell-rate ledger, even though the
deleted term has zero total pairing with `r`.

## Shell material rates and the full derivative law

For `m` in the positive integer shell set, put

```text
E_m=sum_(|k|^2=m) m |rhat(k)|^2,
C_m=2 sum_(|k|^2=m) m Re(conj(rhat(k)) rdot_hat(k)),
r_D=D_tau/D,
x_m=m/D.                                                 (7)
```

Thus `(E_m)_tau=C_m`. Since `(x_m)_tau=-r_D x_m`, ordinary differentiation gives the exact law

```text
boxed:
(F_psi)_tau
 =sum_m {psi(x_m) C_m-r_D x_m psi'(x_m) E_m}.           (8)
```

Every state-dependent coefficient in the finite certificate is rational, so (8) is an exact
finite real identity for arbitrary profile jets. For an infinite Fourier field, the same law
requires enough summability to differentiate the weighted series; that analytic extension is not
asserted here.

### Critical-dilation covariance

Under the critical enstrophy isometry

```text
U_n v(x)=n^(-1)v(nx),
```

the mode shell `m` moves to `n^2m`, while `D` moves to `n^2D`. The normalized coordinate
`x_m=m/D` is unchanged. The fields `r,r_dot` transport by `U_n`, and their shell enstrophy and
shell pairing are unchanged after relabeling `m->n^2m`. Therefore

```text
F_psi(U_n v)=F_psi(v),
(F_psi)_tau(U_n v)=(F_psi)_tau(v).                       (9)
```

This critical dilation law distinguishes (1) from an absolute Fourier cutoff or an unnormalized
higher Sobolev norm.

## A finite polar-cone criterion

At a finite state, regard the profile data on its occupied shells as

```text
u_m=psi(x_m)>0,                    g_m=psi'(x_m)>=0.      (10)
```

Equation (8) is the pairing of this positive jet vector with

```text
q(v)=((C_m)_m,(-r_D x_m E_m)_m).                         (11)
```

The following polar-cone criterion is sufficient and exactly executable. Suppose two states have
the same `D`, the same finite residual shell set `M`, and

```text
E_(m,+)>0,        C_(m,+)>0,        r_(D,+)<=0,
E_(m,-)>0,        C_(m,-)<0,        r_(D,-)>=0            (12)
```

for every `m in M`. Then `q(v_+)` lies in the positive orthant and `q(v_-)` lies in the negative
orthant, with strictness supplied by every `C_m`. Pairing with any jet (10) proves (2). This
criterion is stronger than a fitted finite-dimensional profile: it does not assume that the
values and derivatives in (10) are independent, so all monotonicity and integrability constraints
on a genuine single function `psi` are automatically respected.

The finite acceptance test is therefore:

1. reconstruct both moving residual fields and their complete derivatives from (3)--(6);
2. verify common normalized `D` and the signs of `r_D`;
3. group the exact Hermitian pairings by `m=|k|^2`;
4. verify common shell support, positive `E_m`, and the strict `C_m` signs in (12);
5. check the critical-dilation transport (9) if a new field family is used.

No optimization or floating sign decision occurs.

## Two exact states on one B23 common fiber

Use the first two states from the B23 fiber excluding universal nonnegativity. Their raw positive
Fourier representatives are as follows; conjugate modes are implicit.

For `w_+`:

```text
(0,0,1) -> (       -1-i,       -1+2i,            0),
(0,1,0) -> (        -3i,            0,         4-2i),
(1,0,0) -> (          0,         2-2i,       -14+6i),
(1,1,0) -> (         6i,          -6i,         3+23i),
(2,1,0) -> (       -3+i,         6-2i,        -23+3i),
(2,1,1) -> (       2+2i,         9+6i,       -13-10i).
```

For `w_-`:

```text
(0,0,1) -> (        -6i,           -i,            0),
(0,1,0) -> (       -4+5i,           0,         3+12i),
(1,0,0) -> (           0,       5-10i,           -2),
(1,1,0) -> (      -11+8i,       11-8i,       -12+6i),
(2,1,0) -> (        6+8i,     -12-16i,         6-8i),
(2,1,1) -> (         -10,       13-6i,         7+6i).
```

Both have the exact raw invariants

```text
Q_w=13600,                 S(w)=6052,                 D(w)=63200,
```

and hence the common normalized point

```text
S=89/(4000 sqrt(34)),                    D=79/17.       (13)
```

Their relative dissipation rates have opposite signs:

```text
r_(D,+)=-833988/2777245<0,
r_(D,-)=3199197/555449>0.                              (14)
```

The residual fields, and hence their nonzero shell-energy/rate-pairing ledgers, have the same 13
occupied squared shells

```text
M={1,2,3,4,5,6,8,9,10,11,13,14,21}.                    (15)
```

Exact `Fraction` arithmetic gives the complete sign table

```text
m       1  2  3  4  5  6  8  9 10 11 13 14 21
C_m(+)  +  +  +  +  +  +  +  +  +  +  +  +  +
C_m(-)  -  -  -  -  -  -  -  -  -  -  -  -  -
E_m(+)  +  +  +  +  +  +  +  +  +  +  +  +  +
E_m(-)  +  +  +  +  +  +  +  +  +  +  +  +  +.        (16)
```

The signs in (14)--(16) satisfy (12) term by term and prove (2). The regression additionally
evaluates the normalized Sobolev profiles `psi(x)=1+x^p` for `p=0,1,2,3`; all retain the strict
opposite signs. Those examples orient the result but are not used to quantify over `psi`.

The complete derivative support has 154 signed modes and none outside
`K union M_V union (K+M_V)`, where `K` is the shape support and `M_V` the threshold-velocity
support. Summing the 13 exact shell rates reproduces the independently sealed B23 scalar
`e_tau` at both states. Computing the shell ledger before the `alpha_dot` correction gives a
different vector, which guards the shellwise part of the theorem against the total-pairing
shortcut.

## Why the smaller B20 comparison is misleading

The adverse and opposite four-representative B20 states do not reveal this obstruction. Their
exact data are

```text
adverse:
r_D=1944/361>0,              M={1,2,3,5},

opposite:
r_D=175/726>0,               M={1,2,3,5,6,9}.
```

Exact arithmetic shows that both B20 shell-rate ledgers are negative on every occupied shell.
Therefore both terms in (8) are
nonpositive, and the `C_m` term is strict, for every positive nondecreasing `psi`. On this smaller
family, every natural monotone frequency envelope appears to decrease. The common-fiber B23 pair
shows that this favorable behavior is not universal.

## Sharp surviving boundary

The obstruction fixes the original enstrophy-metric residual `r` and covers fixed state-independent
positive isotropic diagonal multipliers whose scale-critical profile is nondecreasing. A candidate
outside this theorem must change at least one of those structural choices:

- use a nonmonotone or signed profile, sacrificing the natural high-frequency coercivity;
- let the profile depend on additional current-state invariants, introducing their material-rate
  terms;
- distinguish lattice direction, helicity, or polarization rather than only `|k|^2/D`;
- rebuild the moving normal projector in the weighted metric;
- introduce a positive-semidefinite off-diagonal kernel coupling different shells or modes; or
- use genuine trajectory history or an adjoint transport, rather than an instantaneous quadratic
  form.

The narrowest executable next target is the off-diagonal option. At a finite cutoff, write
`F_K=(r,K_Dr)_E` with a dilation-covariant positive-semidefinite matrix `K_D`. Its derivative is
linear in `K_D` and its material derivative, while positivity is certified by exact principal
minors or an exact `LDL^*` factorization. The B23 fields then define a finite semidefinite
feasibility problem using cross-shell phase correlations that the diagonal polar-cone obstruction
cannot see. Cutoff-uniform coercivity, compatibility under dilation, and control of the material
kernel derivative remain independent proof obligations.

Nothing here controls one actual trajectory for positive time, supplies a uniform high-frequency
tail estimate, or bounds the B24 covector-jet correction. The theorem closes one natural route; it
does not establish Navier--Stokes regularity and does not solve the Clay Millennium problem.
