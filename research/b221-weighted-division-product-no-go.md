# B221 research record: distinct passive profiles cannot repair the fixed mode

## Question

B220 excludes one common shrinking toroidal profile. Could two profiles with
different widths, centers, shapes, or amplitudes reproduce B218's nonzero
order-`delta^3` fixed vertical coefficient while remaining small and weakly
transmitted by the base shear?

## Weighted division theorem

For `f=cos z+cos2z` and every `s>3/2`, two iterations of one-dimensional
fractional Hardy division at the double zero, one iteration at the simple
zeros, and ordinary division elsewhere prove

\[
 \|u\|_{H^{s-2}}\le C_s\|fu\|_{H^s}.
\]

For `3/2<s<2`, interpolation with `H^(s+2)` gives

\[
 \|u\|_2
 \le C_s\|fu\|_{H^s}^{(s+2)/4}
 \|u\|_{H^{s+2}}^{(2-s)/4}.
\]

For `s>=2`, the simpler estimate `||u||2<=C_s||fu||Hs` holds.

## Fixed-mode consequence

Suppose two arbitrary profiles satisfy

```text
||u||H^(s+2)+||v||H^(s+2) <= C delta,
||fu||Hs+||fv||Hs <= C delta^2.
```

Every fixed Fourier coefficient of their product is bounded by their `L2`
product. Hence

```text
|hat(uv)(n)| <= C_s delta^(3+s/2),  3/2<s<2,
|hat(uv)(n)| <= C_s delta^4,        s>=2.
```

Both are `o(delta^3)`. The result is global in the vertical variable and
therefore covers distinct widths, centers, shapes, asymmetric amplitudes,
and noncompact profiles.

For a fixed streamwise-nonzero toroidal block, the exact linearization is
`Au=-i xi f u`. Thus no fixed finite set of passive toroidal pairs, each with
an individual `O(delta^2)` input residual, can cancel B218's nonzero
`12/275` fixed mode.

## Assessment

The multiscale-profile loophole is closed only under the individual input-
residual budget. A larger support could cancel those linearized residuals at
the same blocks using other quadratic interactions; growing horizontal
frequency or infinitely many pairs also remains open.

The next exact gate is active same-block closure, not another passive profile
optimization. No root, quartic theorem, trajectory, regularity, Clay, or
novelty claim is made.
