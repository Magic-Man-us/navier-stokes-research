# Nested-window finite-time blowup criterion

Status: proved conditional implication. The recurrence hypotheses are not
proved for any Navier--Stokes trajectory. This is not a Clay solution.

## Theorem

Let `u_0` be a smooth, mean-zero, divergence-free vector field on the periodic
cube `T_L^3`, and let `u` be its unique maximal smooth unforced
Navier--Stokes solution with viscosity `nu>0` on `[0,T_max)`. Fix `m>1` and a
nonzero radial function `chi in C_c^infinity(R^3)` satisfying `0<=chi<=1` and
supported in the unit ball. Set

```text
A_chi = integral_(R3) chi > 0,
ell_j = ell_0 m^(-j),
0 < ell_0 < L/2.
```

For centers `x_j in T_L^3`, use the nonoverlapping periodization

```text
chi_j(x) = sum_(n in Z3) chi((x-x_j+nL)/ell_j).
```

Suppose there are strictly increasing times `t_j in [0,T_max)` such that

```text
K_j = (1/2) integral_(T_L^3) chi_j(x)|u(t_j,x)|^2 dx > 0,
eta_j = K_(j+1)/K_j,
tau_j = nu (t_(j+1)-t_j)/ell_j^2.
```

If

```text
limsup_(J->infinity) product_(j=0)^(J-1)(m eta_j) = infinity,
sum_(j=0)^infinity tau_j m^(-2j) < infinity,
```

then `T_max<infinity`. Hence this datum has no global smooth solution.

For dyadic shrinkage, `m=2`, the product is
`product_(j<J)(2 eta_j)`. A sufficient uniform condition is

```text
eta_j >= eta_* > 1/m,
tau_j <= tau_* < infinity
```

for every `j`.

## Proof

Because `ell_j<L/2`, the lifted window supports do not overlap. Therefore

```text
0 <= chi_j <= 1,
integral_(T_L^3) chi_j = ell_j^3 A_chi.
```

Define

```text
C_j^3 = integral_(T_L^3) chi_j |u(t_j)|^3.
```

Weighted Holder gives

```text
2K_j
 <= C_j^2 (ell_j^3 A_chi)^(1/3).
```

Consequently

```text
||u(t_j)||_L3
 >= C_j
 >= sqrt(2K_j) ell_j^(-1/2) A_chi^(-1/6).
```

The definitions of `eta_j` and `ell_j` telescope exactly:

```text
K_J/ell_J
 = (K_0/ell_0) product_(j=0)^(J-1)(m eta_j).
```

The product hypothesis therefore makes `||u(t_J)||_L3` unbounded along a
subsequence.

The duration definition also gives the exact identity

```text
t_J-t_0
 = (ell_0^2/nu) sum_(j=0)^(J-1) tau_j m^(-2j).
```

Thus the increasing times converge to a finite `T_*`. Since every
`t_j<T_max`, one has `T_*<=T_max`. If `T_*<T_max`, smoothness makes
`t -> u(t)` continuous into `L3` on a compact neighborhood of `T_*`, which
contradicts the unbounded subsequence. Hence `T_*=T_max<infinity`.

Under the uniform conditions, the product is bounded below by
`(m eta_*)^J`, which diverges, and the duration series is bounded by a
geometric series. This proves the corollary.

## Exact scope

The norm implication does not require nested centers or profile similarity.
Those are construction devices for proving the hypotheses. A replicator
interpretation should additionally require

```text
dist_T3(x_(j+1),x_j) + ell_(j+1) <= ell_j
```

and a return rule showing that every window belongs to one coherent lineage.

No finite computation can prove the two infinite hypotheses. To reach Clay
door D from this criterion one must still construct one smooth periodic datum
and certify, on its one exact solution, an all-generation return/trapping map,
cutoff-uniform tail and exterior bounds, and the two displayed cumulative
conditions. The present project has not done that.

Door labels follow
[Fefferman's official problem statement](https://www.claymath.org/wp-content/uploads/2022/06/navierstokes.pdf).
