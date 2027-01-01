# B227 research record: both B226 resonances are positive

## Gate

B226 reduced smooth local solvability of its displayed `Q3/H4` rescue to the
fourth-order compatibility coefficient

\[
 r_4=-\frac1{12B^2}[D_W^4(q^2)]_{W=0}.
\]

Its two point-layer values were floating reconnaissance.  B227 asks only
whether both signs can be made rigorous and whether they persist for each
fixed sufficiently narrow B218 layer.

## Exact replay

The new B227 certificate uses `Fraction` endpoints throughout.  It encloses
`pi` with Machin's identity, verifies a rational enclosure of `sqrt(3/2)` by
exact squaring, encloses trigonometric and hyperbolic functions by rational
Taylor sums with explicit remainders, and rounds every operation outward to
the exact `10^-45` grid.  No binary floating-point value is load-bearing.

The phase primitive is evaluated in the exact closed form

\[
 \phi=\frac{110\pi}{3}
 [I_{a,1}-I_{2,1}-2(I_{a,2}-I_{2,2})],
\]

where `I_(c,n)` is the elementary antiderivative of
`sin(nx)sinh(c(pi-x))/sinh(c pi)`.

The directed results at `B=1` are

| phase | root interval | `theta'` interval | `r4` interval |
|---|---:|---:|---:|
| `theta0=+pi/4` | `[0.22810110266, 0.22810110267]` | `[-9.228737189170,-9.228737186870]` | `[0.002478604839379260,0.002478604855009362]` |
| `theta0=-pi/4` | `[0.34872505512, 0.34872505513]` | `[-16.74168378123,-16.74168377856]` | `[0.000245136166646167,0.000245136167601065]` |

The phase residual has a strict positive sign at each left endpoint and a
strict negative sign at each right endpoint.  Both roots are therefore unique
and simple in their displayed intervals.  Both `r4` lower endpoints are
strictly positive.  The general positive amplitude factor `B^-6` preserves
the signs.

## Finite-width persistence

For a fixed B218 layer, normalize
`rho=phi^2/integral(phi^2)`.  Its multiplier is

\[
 m_\varepsilon(n)=\int\rho(t)\cos(n\varepsilon t)dt,
\]

so the finite-width response is exactly the periodic convolution

\[
 q_\varepsilon(x)=\int\rho(t)q_0(x-\varepsilon t)dt.
\]

Both roots lie in `[1/5,2/5]`, away from the layer center.  On compact
neighborhoods of these roots that remain separated from the center, the
periodic approximate identity converges to `q0` in `C4`.  No global `C4`
convergence is asserted.  The separate global `C1` convergence from B225 keeps
the winding normalization nonzero.  Simple-root continuation and continuity
of the B226 jet formula therefore give `r_(4,epsilon)>0` at both continued
roots for all sufficiently small positive widths.

This is profilewise: `epsilon0` may depend on the fixed layer shape.  No
uniform numerical threshold over all profiles is certified.

## Scope

The result closes the exact B226 point-sign gate and its qualitative
finite-width continuation.  Combined with B226, it obstructs only the
displayed local rescue in `X=H^(s+2)` for `s>=5/2`.  It does not exclude the
lower-regularity logarithmic correction, solve the other generated shell
equations, exclude larger simultaneous closures, construct a stationary root,
prove continuation or global regularity, solve a Clay problem, or claim
novelty.
