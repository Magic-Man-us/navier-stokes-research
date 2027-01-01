# Quartic strain-pressure coercivity no-go research record

## Result

An exact rank-three field whose conjugate-pair interaction graph is connected
now gives a narrow no-go for the proposed
universal instantaneous estimate

\[
 N_4(u)\leq C\nu D_4(u).
\]

For the certified field \(v=-u\), complete Gaussian-rational convolution gives

\[
 N_4(v)/(2\pi)^3=2038/15,
 \qquad D_4(v)/(2\pi)^3=774.
\]

Here \(N_4\) is the total Euler strain production from the \(S^2\),
\(\Omega^2\), and deviatoric pressure-Hessian terms. It is not the pressure
contribution alone.

The amplitude ray has \(N_4(av)=a^5N_4(v)\) and
\(D_4(av)=a^4D_4(v)\). Hence every finite \(C\geq0\), \(\nu>0\), and
\(a>C\nu(5805/1019)\) supplies a counterexample. If \(u^{(a)}(t)\) is the
local smooth solution initialized by \(u^{(a)}(0)=av\), its initial \(F_4\)
derivative is positive for \(a>\nu(5805/1019)\).

## Evidence

- The ten signed modes are a Hermitian completion of five nonzero modes.
- Every polarization is exactly transverse, including the two formerly
  suspect mixed modes.
- Two active triads share \((1,0,0)\) and connect all five vertices after each
  conjugate pair \(\{k,-k\}\) is identified. The raw signed triad graph is not
  claimed connected. The support includes the determinant-one basis
  \(e_1,e_2,e_3\).
- The connecting interactions remain nonzero after Leray projection: their
  exact Euler RHS coefficients are \((0,0,-2i)\) at \((1,1,0)\) and
  \((0,-2i,0)\) at \((1,0,1)\).
- The pressure-Hessian route reconstructs \(N_4\) and the
  integration-by-parts route reconstructs \(D_4\).
- An independently assembled projected Euler RHS gives the same \(F_4\)
  derivative, while a direct Laplacian RHS gives \(-D_4\).
- All values use `Fraction` Gaussian pairs and sparse convolution; there are no
  floating values or symbolic-algebra dependencies.

## Boundary and next target

This is an exact instantaneous continuum counterexample, not a global
regularity theorem. It refutes only universal \(N_4\leq C\nu D_4\)-type
quartic dissipation domination and the corresponding attempt to make \(F_4\)
a global Lyapunov functional. It does not refute all pressure-Hessian depletion
mechanisms, conditional bounds along solutions, or cancellations accumulated
over time.

The true-Navier--Stokes strain identity depends on the local material equation
and the exact pressure Poisson source; neither is asserted for Tao's averaged
Euler operator. The surviving research target is a trajectory-dependent signed
pressure-alignment estimate, with both true-equation provenance and an explicit
averaged-equation negative-oracle check.
