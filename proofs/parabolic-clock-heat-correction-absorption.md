# The parabolic clock makes the principal high-frequency history correction absorbable

## Exact scope

The B24 corrected-history identity contains a transported covector-jet correction. B25 proves
that this correction is not made perturbative by merely shortening time at a fixed state, and
that its endpoint norm can grow by two ultraviolet powers. This note identifies a different,
genuinely spacetime mechanism: after changing to the exact viscous clock, the principal
high-frequency correction is a heat-semigroup difference with sharp relative `L2` norm
`1/sqrt(6)`.

The heat theorem below is exact in an arbitrary Hilbert space and its finite-time constant is
cutoff uniform. The B25 isolated pair realizes its sharp one-rate case at principal order. Extending
the strict margin to the complete normalized Navier--Stokes trajectory requires a nonlinear
high-symbol perturbation theorem, transport and projector commutator bounds, and a separate
low-frequency correction estimate. None is assumed silently. This packet does not prove trajectory
closure, continuation, or blowup. It does not prove regularity, and it does not solve the Clay
Millennium problem.

## The exact parabolic clock

On the unit-enstrophy sphere use

```text
v_tau=yY+3Z/2,
Y=N/(2S)-v/2,
Z=N/S-Lambda v/D,
d tau/dt=2nuD/3.                                        (1)
```

Define the parabolic clock from a base time `t_0` by

```text
d theta/d tau=3/(2D),             theta(t_0)=0.
```

The physical-time identity in (1) gives, without freezing `D`,

```text
d theta/dt=nu,                    theta=nu(t-t_0).        (2)
```

Writing `W=v_theta=(2D/3)v_tau` and expanding `Y,Z` gives the exact normalized generator

```text
W=-Lambda v+((y+3)D/(3S))N(v)-(yD/3)v.                  (3)
```

Thus the second-order principal part in `theta` is exactly `-Lambda`; every normalization and
amplitude term is displayed in the lower-order remainder. Reparameterizing the B24 history by
`theta` preserves its form. With sphere transport back to the base point and the base translation
projector fixed, put

```text
r_theta(s)=Pi^S W(theta_0+s),
q_theta(s)=R_0 r_theta(s),
A_theta[W]=nabla_W h.
```

Then

```text
m_tilde_theta(s)
 =H_theta(theta_0+s)
  -(integral_0^s Pi^S A_theta[W](r)dr,r_theta(s))_E
 =(h(theta_0),q_theta(s))_E.                             (4)
```

This is only a change of parameter in the exact B24 identity.

## Exact heat-correction absorption

Let `L` be a nonnegative self-adjoint operator on a real Hilbert space, let the spectral support of
`g` lie in `[K^2,infinity)`, and let `kappa` be a scalar. Define

```text
E_s=exp(-sL),
h_heat(s)=E_s g,
q_heat(s)=kappa E_s g,
phi(s)=(g,E_s g),

m_tilde_heat(s)=kappa phi(s),
c_heat(s)=(h_heat(s)-g,q_heat(s))
         =kappa(phi(2s)-phi(s)).                         (5)
```

The last line is the exact transported-covector correction for this parallel, constant-principal
model. If `d mu` is the positive spectral measure of `g`, then

```text
phi(s)=integral exp(-lambda s)d mu(lambda).
```

On the infinite interval, the squared signal has kernel

```text
I(lambda,mu)=1/(lambda+mu),
```

whereas the squared correction has kernel

```text
J(lambda,mu)
 =3/[2(lambda+mu)]
  -1/(lambda+2mu)-1/(2lambda+mu).                        (6)
```

The difference from one sixth of the signal kernel is exactly

```text
I/6-J
 =(lambda-mu)^2
  /[3(lambda+mu)(lambda+2mu)(2lambda+mu)]>=0.            (7)
```

Integrating (7) against the positive product measure proves the sharp estimate

```text
||c_heat||_(L2(0,infinity))
 <=1/sqrt(6) ||m_tilde_heat||_(L2(0,infinity)).          (8)
```

Equality holds for a spectral measure supported at one rate. For a finite window, spectral support
above `K^2` gives

```text
||m_tilde_heat||_(L2(T,infinity))^2
 <=exp(-2K^2T)||m_tilde_heat||_(L2(0,infinity))^2.
```

Combining this tail estimate with (8) yields

```text
||c_heat||_(L2(0,T))
 <=1/sqrt(6(1-exp(-2K^2T)))
   ||m_tilde_heat||_(L2(0,T)).                           (9)
```

The factor in (9) is strictly less than one precisely when

```text
K^2T>(1/2)log(6/5).                                     (10)
```

This is the required order of limits: the observation window must contain a fixed fraction of the
parabolic lifetime `K^(-2)`. Taking `T` to zero first at a fixed state is the B25 obstruction and
does not contradict (9).

## Exact B25 isolated-mode boundary layer

For the B25 sequence put

```text
alpha_N=(2N^4-1)/(2N^4+1),
a_N=2N/(2N^4+1),
D_N=alpha_N^2 D_0+2N^4a_N^2,
D_0=19/18.                                               (11)
```

At `y=0`, support separation makes the isolated coefficient of the exact `theta`-velocity

```text
What_N(+/-k_N)=-N^2a_N e_2.                             (12)
```

The complete residual coefficient and its second-order principal part are

```text
hhat_N(+/-k_N)=-(1+2N^2/D_N)a_N e_2,
ghat_N(+/-k_N)=-(2N^2/D_N)a_N e_2.                      (13)
```

Freeze the principal scalar `D_N` across the rescaled boundary layer and evolve the isolated pair
by `exp(-N^2 theta)`. All following finite-`N` formulas are then exact:

```text
||g_N||_E^2=8N^6a_N^2/D_N^2,
mu_N=N^4a_N^2,

||m_tilde_N||_L2^2=8N^10a_N^4/D_N^2,
||m_raw,N||_L2^2=4N^10a_N^4/D_N^2,
||c_N||_L2^2=(4/3)N^10a_N^4/D_N^2.                     (14)
```

Here `mu_N` is the heat-history Gramian on the unit `E`-direction of the isolated Hermitian pair.
In particular,

```text
||c_N||_L2^2/||m_tilde_N||_L2^2=1/6,
||g_N||_E^2 mu_N=||m_tilde_N||_L2^2.                    (15)
```

Since `N^3a_N->1` and `D_N->D_0`, the exact boundary-layer limits are

```text
||h_N^high||_E^2 ->8/D_0^2,
N^2 mu_N ->1,
N^2||m_tilde_N||_L2^2 ->8/D_0^2,
N^2||m_raw,N||_L2^2 ->4/D_0^2,
N^2||c_N||_L2^2 ->4/(3D_0^2).                           (16)
```

Thus parabolic damping makes the correction and the high observation decay at the same `N^(-1)`
norm scale, but the exact relative constant is the absorbable value `1/sqrt(6)`. Formula (16) is a
principal boundary-layer theorem. Promoting it to the full nonlinear trajectory requires the
perturbation estimates listed below; the note does not claim that promotion has already occurred.

## Why a fixed scalar time weight cannot replace spectral correlation

The principal `theta`-covector jet on the isolated pair has

```text
||A_theta,N(theta)||_E^2
 =8N^10a_N^2 D_N^(-2) exp(-2N^2theta).                  (17)
```

Write `lambda_N=N^2`. Formula (17) is equivalently

```text
||A_theta,N(theta)||_E^2
 =b_N lambda_N^2 exp(-2lambda_N theta),
b_N=8N^6a_N^2/D_N^2.                                    (18)
```

For every B25 frequency `N>=4` (and algebraically already for `N>=1`), the rational formulas in
(11) give the cutoff-independent lower bound

```text
2N^4+1<=3N^4,       N^6a_N^2>=4/9,
2N^4a_N^2=8N^6/(2N^4+1)^2<=8/9,
D_N<=19/18+8/9=35/18<2,       b_N>=8/9=:b_* .            (19)
```

Let `w:(0,1)->(0,infinity)` be any fixed positive measurable scalar weight. Suppose that weighted
control of the principal B25 family were cutoff uniform: for some finite `C>0`,

```text
integral_0^1 w(theta)||A_theta,N(theta)||_E^2 dtheta<=C   (20)
```

for every dyadic `N=2^j`, `j>=2`. Put

```text
I_N=[1/(2lambda_N),1/lambda_N].
```

On `I_N`, `exp(-2lambda_N theta)>=exp(-2)>1/8`. The last strict rational comparison follows, for
example, by bounding the exponential series as
`e^2<=109/15+28/225=1663/225<8`. Equations (18)--(20) therefore imply

```text
integral_(I_N) w(theta)dtheta
 <=8C/(b_* lambda_N^2).                                  (21)
```

Cauchy--Schwarz on `I_N`, whose length is `1/(2lambda_N)`, then gives the exact rational lower
bound

```text
integral_(I_N) 1/w(theta)dtheta
 >=|I_N|^2/(integral_(I_N)w)
 >=b_*/(32C)=1/(36C).                                    (22)
```

The intervals for `N=2^j` are pairwise disjoint and accumulate at zero. Summing (22) proves

```text
integral_0^epsilon 1/w(theta)dtheta=infinity
```

for every `0<epsilon<=1`. Thus no fixed positive measurable scalar weight can both make the principal
B25 covector-jet family uniformly square integrable and have the locally integrable reciprocal
required by the weighted Cauchy--Schwarz estimate for the Volterra primitive. This conclusion is
not restricted to regularly varying weights.

Power and logarithmic weights illustrate the same exact boundary. For every `alpha>-1`, exact
integration gives

```text
integral_0^infinity theta^alpha||A_theta,N||_E^2 dtheta
 ~[2^(2-alpha) Gamma(alpha+1)/D_0^2]N^(2-2alpha).       (23)
```

Uniformity over B25 therefore requires `alpha>=1`. On the other hand, weighted
Cauchy--Schwarz for the Volterra primitive uses

```text
integral_0^s theta^(-alpha)dtheta,
```

which is finite at zero only for `alpha<1`. At `alpha=1` it diverges logarithmically. Power weights
have no admissible exponent. On `0<theta<=1`, the standard logarithmic refinement
`theta log(e/theta)^p`, extended arbitrarily as a positive measurable weight beyond `1`, controls
the B25 family only for `p<=0`, whereas local integrability of its reciprocal requires `p>1`.
The strict heat estimate (8) succeeds because it retains the common spectral evolution of the
covector increment and the material velocity instead of separating their norms.

## Conditional smoothing tail

Parabolic smoothing can control the endpoint residual only at a base time with positive prior
viscous age. Fix `delta>0` and assume, on the actual normalized trajectory, the tame smoothing
estimate

```text
||h(theta_0)||_(Hdot^(1+sigma))
 <=C_sigma delta^(-sigma/2),              sigma>0,       (24)
```

where the solution is known on `[theta_0-delta,theta_0]` and the constant includes the required
positive stretching floor and normalized Sobolev bounds. Then Fourier orthogonality gives

```text
||P_(|k|>K)h(theta_0)||_E
 <=C_sigma delta^(-sigma/2)K^(-sigma).                  (25)
```

The parabolic cutoff

```text
K=M/sqrt(delta)                                          (26)
```

reduces (25) to `C_sigma M^(-sigma)`. If instead one proves the Gevrey estimate

```text
||exp(c sqrt(delta)Lambda^(1/2))h(theta_0)||_E<=G,
```

then the tail is at most `G exp(-cM)`. The pure heat semigroup has the stronger Gaussian factor
`exp(-M^2)`. These are conditional trajectory estimates, not consequences of the endpoint
`Q,S,D,H3` bounds excluded by B25.

A forward moving cutoff `K(theta)=M/sqrt(theta)` hides a B25 mode until its heat damping is small,
but `K(theta)` tends to infinity at the base time. Its low-frequency spaces do not form one fixed
finite-dimensional B24 observation space. A prior age, a frequency envelope, or a different
history theorem is essential.

## Nonlinear theorem still required

To transfer (9) to normalized Navier--Stokes, one must prove on a constant-rank interval:

1. uniform positive lower and upper bounds for `S,D`, a bounded amplitude coordinate, and the
   Sobolev or Gevrey envelope needed for tame products;
2. high-symbol decompositions

   ```text
   P_>K h=-(2/D_0)Lambda P_>K v+e_h,
   P_>K W=-Lambda P_>K v+e_W,
   ```

   with relative errors tending to zero as `K` increases over a window of size comparable to
   `K^(-2)`;
3. cutoff-uniform commutator bounds for sphere transport, the fixed translation projector, and
   dyadic Fourier projection;
4. a Duhamel estimate showing that the nonlinear high-symbol perturbation changes the factor in
   (9) by `epsilon_K->0`, so that

   ```text
   1/sqrt(6(1-exp(-2K^2T)))+epsilon_K<1;                 (27)
   ```

5. a quantified lower bound for the finite low-mode history Gramian compatible with the smoothing
   tail in (25), and control of cancellation between low and high scalar observations;
6. a separate estimate or augmented observation for the low-frequency covector correction.

The final item cannot be obtained by shrinking `T`: B25 gives a nonzero fixed-state short-time
ratio at both exact witnesses. The heat theorem supplies a strict ultraviolet margin, not the
missing low-mode identity, Gramian lower bound, or prior smoothing interval. Consequently this
packet is a proof-ready principal absorption mechanism and a precise nonlinear target, but not a
Navier--Stokes continuation theorem.
