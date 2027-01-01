# B232 research record: diagonal shell telescopes collapse to L2 energy

## Question

Can B231's newly opened shell cascade be closed by a weighted sum whose
internal transfers telescope and whose boundary flux vanishes in
`H^(s+2)`?

## Exact classification

The full `xi=0` streamwise cascade is `A_qH=q dot grad H`. Its block from
shell `n` to `n+p` is

```text
Q_p partial_z-(n/p)Q_p'.
```

For a real diagonal multiplier `W=diag(w_n)`, universal vanishing of
`Re<W H,A_q H>` is equivalent to `[W,A_q]=0`. The `(n+p,n)` commutator block
is

```text
(w_(n+p)-w_n)[Q_p partial_z-(n/p)Q_p'].
```

Every active `p` forces `w_(n+p)=w_n`. Because `Q1=W` is nonzero in the
B225/B228 profile, every weight is constant. No nonconstant Sobolev,
polynomial, exponential, or alternating diagonal shell weight universally
telescopes the cascade.

## What the surviving identity says

For constant weight, the truncated transport is the boundary flux

```text
Phi_N=Re<P_N H,A_q(I-P_N)H>.
```

It tends to zero for smooth `q` and `H in H^(s+2)`, `s>3/2`. In the
homogeneous streamwise equation, the beta term then yields only

```text
lambda=sum_n int(|H_n'|^2+n^2|H_n|^2)/sum_n int|H_n|^2.
```

At `lambda=5/2`, the `n=1` shell can balance higher shells. For the actual
source-driven returned block, the external source pairing remains on the
right, so this quotient is conditional and is not a current-root
obstruction.

## Why B225 does not generalize linearly

For a streamwise pair `H_(+-r)=H_r`, the shell transfer has the exact extra
term

```text
H_r'(Q_(n-r)+Q_(n+r)).
```

The old difference part telescopes under `a_(p-r)=a_(p+r)`, while cancelling
this new term requires `a_(p-r)=-a_(p+r)`. Variable `H_r` therefore forces
the connected weights to vanish. B225 works because `H2=h` is constant.

Allowing profile-dependent linear weights is exactly the full adjoint PDE

```text
(-A_q+beta D)a=0.
```

Non-diagonal quadratic multipliers must commute jointly with transport and
diffusion; the nonzero commutator `[A_q,D]` is the first obstruction.

## Verdict

This is a scoped no-go for a broad outside-PDE idea: no stronger universal
diagonal or linear shell telescope survives the variable streamwise channels
and nonzero beta. The next gate is a certified periodic adjoint kernel or
resolvent estimate, or a quantitative bound on the external source pairing.
No full stationary root, trajectory, regularity theorem, or Clay conclusion
follows.

A parallel attempt to enumerate the complete new `eta=0,1,2,4` finite-shell
DAE did not return a bounded certified packet and was stopped. No equation or
conclusion from that attempt is used here.
