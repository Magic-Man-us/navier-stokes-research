# B198: spectral Fisher-action toll and conditional continuation

## Result

Let `u` be a smooth, mean-zero, divergence-free solution of the unforced three-dimensional
periodic Navier--Stokes equation

`u_t + nu L u = N`, where `L=-Delta` and `N=P(u cross curl u)`.

For every nonzero solution define

- `H=(1/2)||u||_2^2`, `E=(1/2)||curl u||_2^2`;
- `D=||Lu||_2^2`, `Q3=<Lu,L^2u>`;
- `S=<Lu,N>`, `T=<L^2u,N>`;
- `x=D/(2E)`, `V=Q3/D-x`, and `C=2T/D-S/E`.

Define the extended spectral Fisher action below. Then every interval `[a,b]` whose endpoints
satisfy `x(b)=q x(a)` with `q>1` obeys

`Fisher[a,b] >= 8 log(q)`.

No monotonicity of `x` inside the interval is assumed. Consequently, at every time `t`,

`x(t) <= x(0) exp(Fisher[0,t]/8)`.

There is no factor 2 in this endpoint bound. If the total action stays finite on a finite maximal
smooth interval, the standard periodic `H^1` blow-up alternative extends the solution.

This is a conditional continuation criterion. This packet does not prove that the Fisher action
is finite for arbitrary data.

## 1. Exact balances

The sign convention gives

`H'=-2 nu E`, `E'=S-nu D`, and `D'=2T-2nu Q3`.

Therefore

`(log x)' = D'/D-E'/E = C-2nu V`.                                      (1)

All pairings are physical periodic `L^2` pairings. The repository uses raw Fourier coefficients

`hat f_k=(1/c_T) integral_T f(x) exp(-ik dot x) dx`,

where `c_T=volume(T)`. Parseval is therefore

`||f||_2^2=c_T sum_k |hat f_k|^2`.

The factors `c_T` must remain explicit in the spectral probability and current below.

## 2. Spectral probability and centered nonlinear current

Let `omega=curl u`, `xi=curl N`, and `lambda_k=|k|^2`. For `E>0`, set

`p_k=c_T |omega_hat_k|^2/(2E)`.

Then `p_k>=0`, `sum_k p_k=1`, and

`x=sum_k lambda_k p_k`.

Because `omega_t=xi-nu L omega`, differentiation gives

`p_k'=-2nu(lambda_k-x)p_k+j_k`,                                        (2)

where

`j_k=c_T Re(conj(omega_hat_k) dot xi_hat_k)/E-(S/E)p_k`.

The normalization and first moment of this current are

`sum_k j_k=0`, `sum_k lambda_k j_k=xC`.                                (3)

Indeed, `c_T sum Re(conj(omega_hat_k) dot xi_hat_k)=S`, while
`c_T sum lambda_k Re(conj(omega_hat_k) dot xi_hat_k)=T`. The second centered
moment is

`sum_k (lambda_k-x)^2 p_k=xV`.                                        (4)

In particular, `V>=0`.

## 3. Extended Fisher convention

For a probability-current pair define

`phi(p,j)=j^2/p` if `p>0`, `phi(0,0)=0`, and `phi(0,j)=+infinity` if
`j` is nonzero. Set

`I_N=sum_k phi(p_k,j_k)`.

The time action is the extended nonnegative Lebesgue integral, so it is allowed to equal
`+infinity`. For an actual smooth solution, `omega_hat_k=0` makes the displayed formula for
`j_k` zero at that mode. The extended definition is retained so the boundary statement does not
silently divide by zero.

When `I_N` is finite, weighted Cauchy--Schwarz applied to (3)--(4) yields

```
(xC)^2
 = (sum_k (lambda_k-x)j_k)^2
 <= (sum_k (lambda_k-x)^2 p_k)(sum_k j_k^2/p_k)
 = xV I_N.
```

Thus

`C^2 <= (V/x) I_N`.                                                    (5)

If `I_N=+infinity`, (5) and every lower bound on the action are understood in the extended sense
and are immediate.

## 4. The exact episode toll

Fix any interval `[a,b]` with `x(b)=q x(a)` and `q>1`. Put

`ell=log q`, `A=nu integral_a^b V dt`, and
`Fisher=(1/nu) integral_a^b I_N/x dt`.

Integration of (1) gives the signed identity

`ell+2A=integral_a^b C dt`.                                           (6)

If `A>0` and `Fisher<infinity`, (5), the triangle inequality, and time Cauchy--Schwarz give

```
ell+2A
 <= integral_a^b |C| dt
 <= integral_a^b sqrt(V I_N/x) dt
 <= sqrt(A Fisher).
```

Consequently,

```
Fisher >= (ell+2A)^2/A
       = ell^2/A+4ell+4A
       >= 8ell.
```

The last constant is exact: the rational function is minimized at `A=ell/2`, where its value is
`8ell`.

If `A=0` and `Fisher` is finite, then `V=0` almost everywhere. Inequality (5) forces `C=0` almost
everywhere, contradicting (6) because `ell>0`. Therefore a growing episode with `A=0` necessarily
has infinite Fisher action, and the same toll remains true. This also dispatches the `V=0` case
without dividing by `V`.

## 5. Direct endpoint bound: no factor 2

Let `Fisher_t=Fisher[0,t]`.

If `x(t)<=x(0)`, then `x(t)<=x(0)exp(Fisher_t/8)` is immediate because the action is nonnegative.
If `x(t)>x(0)`, apply the episode theorem directly to `[0,t]`, with
`q=x(t)/x(0)`. It gives

`8 log(x(t)/x(0)) <= Fisher_t`.

Exponentiation gives exactly

`x(t)<=x(0)exp(Fisher_t/8)`.                                          (7)

Neither a first-crossing construction nor a dyadic partition is present, hence neither can
introduce an extra factor 2.

## 6. Conditional continuation

If `E` reaches zero at any time, mean zero and Poincare imply that `u` is zero at that time;
forward uniqueness continues the zero solution. The quotients `x` and `I_N/x` are not needed
after that point. It remains only to consider an interval on which `E>0`.

For a nonzero solution, Fourier Cauchy--Schwarz gives

`(2E)^2=<u,Lu>^2 <= ||u||_2^2 ||Lu||_2^2=2HD`.

Since `D=2Ex`, division by `2E>0` yields

`E<=Hx<=H(0)x`,                                                       (8)

where the energy identity supplies `H(t)<=H(0)`. If the total Fisher action is finite, (7) bounds
`x`; then (8) bounds `E`, while the energy identity bounds `H`. Hence the periodic `H^1` norm is
bounded.

Invoking the standard periodic strong-solution blow-up alternative as an explicit premise,
bounded `H^1` on a finite maximal interval implies continuation. The new content is the exact
action-to-`H^1` estimate; the standard local theory is not reproved here.

## 7. Exact critical scaling

For a unit-viscosity seed `v` on `T_(2pi)`, define a viscosity-`nu` solution on the scaled torus
`T_(2pi/Lambda)` by

`u_(nu,Lambda)(t,x)=nu Lambda v(nu Lambda^2 t,Lambda x)`.

Direct changes of variables give:

| quantity | factor relative to the seed |
| --- | --- |
| `H` | `nu^2 Lambda^-1` |
| `E` | `nu^2 Lambda` |
| `D` | `nu^2 Lambda^3` |
| `Q3` | `nu^2 Lambda^5` |
| `S` | `nu^3 Lambda^3` |
| `T` | `nu^3 Lambda^5` |
| `x`, `V` | `Lambda^2` |
| `C`, `j_k` | `nu Lambda^2` |
| `I_N` | `nu^2 Lambda^4` |
| `dt` | `(nu Lambda^2)^-1` |

For raw coefficients, `c_T` scales as `Lambda^-3`, `omega_hat` as `nu Lambda^2`, and
`xi_hat` as `nu^2 Lambda^4`. The explicit volume factors therefore make `p_k` invariant and
make `j_k` scale as `nu Lambda^2`, exactly as recorded in the table. Thus `log q`, `A`, and the
Fisher action are invariant. This is a scaling statement between scaled domains, not a claim
about fixed-torus replication.

## 8. Kinetic-budget no-go

The kinetic identity gives

`Delta H/(2nu^2)=integral_a^b E/nu dt`.

For the scaled episode this quantity is `Lambda^-1` times its seed value. Therefore, for any
realized fixed-`q` seed episode, fixed finite `C1>=0`, and `0<epsilon<2`, the candidate estimate

`log q+epsilon A <= C1 Delta H/(2nu^2)`

fails for all sufficiently large `Lambda`: the left side is positive and scale invariant, while
the right side tends to zero. This no-go is conditional on a seed episode actually existing. It
does not produce an NSE trajectory and does not refute estimates containing the Fisher action.

## Truth boundary

The verdict is
`EXACT_CONDITIONAL_SPECTRAL_FISHER_ACTION_CONTINUATION_ONLY`.

The packet proves exact spectral-current identities, the `8 log q` Fisher toll, the direct
endpoint estimate, and a continuation criterion conditional on finite action. It does not prove
finite action for arbitrary data, construct a B195/B196 trajectory, prove unconditional all-data
continuation, prove or disprove finite-time blowup, solve the Clay problem, or claim literature
novelty.
