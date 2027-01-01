# B230 research record: the canonical local source is not in the two-response span

## Gate and normalization

B228 left the local condition

```text
ell(z) Phi(z) Y0 = F(z)
```

open.  B230 evaluates it at the two B227 point-layer zeros for the single
exact choice

```text
delta=1/100, B=delta^2, q_low=delta^3, beta=delta^4,
lambda=5/2, h!=0.
```

All derivatives are `d/dz`.  With `S=W/B`, `Q=q/B`, and `Y=(H4,H5)^T`, the
adjacent equations are `A Y'+C Y=0`, where

```text
A=[[S,Q],[Q,S]],
C=[[4S',(5/2)Q'],[-2Q',-5S']].
```

Thus `Y'=M Y`, `M=-A^-1 C`.  The two fundamental solutions are the columns
of `Phi'=M Phi`, `Phi(z0)=I`.

## Deterministic shortcut

Set `P=M'+M^2`.  The eta-five equation is `L0 Y=hF`, with

```text
F=-(2/3)(S(1-2Q^2))',
L0=(S M11-4S'-kappa P21,
    S M12+kappa(mu5-P22)).
```

Repeated differentiation along the adjacent flow gives
`L_(n+1)=L_n'+L_n M`.  A local solution would make the three rows
`(L0,F)`, `(L1,F')`, `(L2,F'')` linearly dependent.  This replaces numerical
fundamental-matrix integration with a fourth-jet calculation at the root.

## Exact interval result

The roots are respectively enclosed by `[0.22810110266,0.22810110267]` and
`[0.34872505512,0.34872505513]`.

The normalized determinant `S^2-Q^2` is strictly negative over each entire
certified B227 root bracket.  With determinant columns ordered `(H4,H5,F)`,
the exact outward intervals are

| phase | two-row determinant | source-span determinant at `h=1` |
|---|---:|---:|
| `theta0=+pi/4` | `[-5.990700160057820e15,-5.990700133123194e15]` | `[-1.115973671809223e26,-1.115973662064855e26]` |
| `theta0=-pi/4` | `[3.703285572939003e16,3.703285583683943e16]` | `[-2.593367076796474e27,-2.593367062193080e27]` |

The physical source-span determinant is `h B^3` times the displayed value.
Thus every `h!=0` is incompatible; changing the sign of `h` only changes the
determinant sign.

Strict nonvanishing persists in an unspecified open neighborhood of the
normalized parameter triple `(1/100,1/10000,45/2)`.  Because only fourth
jets enter, B227's local `C4` convergence gives `S,Q in C4`, hence `M in C3`,
`L0 in C2`, `L1 in C1`, continuous `L2`, and `F in C2`.  This also gives
profilewise persistence for each fixed sufficiently narrow finite-width
layer.  Neither conclusion has a numerical uniform threshold.

## Scope

This closes only B228 equation (53) locally for the displayed `H4/H5`
ansatz and parameter point.  It leaves the other generated shells, global
periodicity and monodromy, stationary roots, trajectories, Navier--Stokes
regularity, and the Clay problem open.
