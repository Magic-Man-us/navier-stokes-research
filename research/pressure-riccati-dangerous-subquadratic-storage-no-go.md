# Pressure--Riccati dangerous-region subquadratic storage no-go research record

## Result

The bounded kinetic-ball theorem used the negative branch and therefore could
not address an estimate imposed only when stretching is dangerous. Joint
amplitude--frequency covariance now closes the subquadratic endpoint escape
inside that dangerous region.

For every theta below 201, choose one fixed eta strictly above
3/(201-theta). The exact family is

    b_n=nu eta n,
    V_s=Delta V+eta N(V),  V(0)=v,
    u_n(t,x)=b_n V(nu n^2 t,nx).

The authenticated positive witness has

    r=2/9, H=268/27, G=-4/27.

Its normalized initial margin is

    F_(theta,eta)(v)
      =H-theta r^2+G/eta
      =(4/81)[201-theta-3/eta] > 0.

Continuity of this one fixed-eta local trajectory preserves both positive r
and a positive margin over a fixed interval in rescaled time. On the physical
interval of length c/(nu n^2), the adverse integral grows like n^2. The
kinetic radius grows like n, so every fixed endpoint envelope satisfying
M_Z(R)=o(R^2) contributes only o(n^2). Both endpoint orientations fail.

Status: proven E3 route elimination. This is a true-three-dimensional
periodic local theorem, not a global regularity theorem, not a blowup theorem,
and not a Clay solution.

## Why this is the correct boundary

The preceding turnover theorem directly excluded only endpoint terms too
small relative to its amplitude scaling, and the negative heat-layer theorem
excluded all storage bounded on one fixed kinetic ball. The present theorem
uses an amplitude proportional to frequency, keeping the effective rescaled
coefficient eta fixed while moving through growing kinetic balls.

This raises the excluded dangerous-region class exactly to subquadratic
L2-ball growth. It does not eliminate arbitrary quadratic growth:

    R_n^2 is order n^2,
    the adverse integral is order n^2.

Thus the scaling orders tie at M_Z(R)=O(R^2). Calling the exponent sharp means
only that this construction cannot beat that order. It does not assert that a
quadratic endpoint functional actually closes the universal inequality.

## Evidence split

The finite certificate authenticates and transitively verifies the sealed
kinetic-storage packet, reconstructs the positive Fourier invariants, derives
the negative sign G=-4/27, and binds every power of nu, eta, and n. Its exact
helper verifies the strict eta threshold, physical margin, integrated powers,
kinetic energy, and L2 radius.

The analytic proof supplies the fixed-eta local existence and continuity step.
There is no eta-to-zero heat limit here. The constants c, rho, and delta may
depend on v, theta, and eta and are existential rather than numerically
certified.

## Boundary

The theorem applies for theta below 201, which includes every theta below one
needed by the simple Riccati comparison. It does not cover theta at least 201,
threshold equality, arbitrary O(R^2) or faster storage, derivative-sensitive
storage unbounded on L2 balls, an n-dependent functional, history terms, or a
fixed positive physical horizon.

The physical amplitude and kinetic radius grow linearly with n, and the
physical interval shrinks like n^-2. No all-time control follows.

## Falsifier and next gate

The record is falsified by an incorrect positive-source sign, a failure of the
integer-cover solution identity, a wrong n^4 or n^2 exponent, loss of the
strict local margin, or failure of the whole-ball subquadratic hypothesis.

The next exact target is the quadratic boundary. The first useful question is
not whether an arbitrary O(R^2) term can be removed by the same scaling—it
cannot—but whether the signed Navier--Stokes kinetic-energy drop excludes
specific quadratic endpoint candidates or yields a finite coefficient
threshold. Any surviving functional must then identify pressure-Poisson
structure absent from Tao's averaged equation and control a named continuation
norm.
