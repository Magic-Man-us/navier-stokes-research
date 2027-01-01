# B201 research record: projective square identity

## Result retained

B201 replaces the indirect Fisher/Cauchy derivation of the centered-action toll with
an exact completed square. For every smooth periodic NSE interval with \(E>0\),

\[
\frac{E\mathcal A_c}{\nu}
=2(\log x)'
+\frac{\|n-2\nu m\|_1^2}{\nu D}.
\]

After integration,

\[
J=2\log(x_b/x_a)+R,
\]

with \(R\ge0\). An upward factor \(q\) therefore costs at least \(2\log q\)
directly. Equality is the projective alignment \(n=2\nu m\), equivalently
\(\phi_t=\nu(L\phi-x\phi)\).

## What the identity improves

The argument is exact and avoids the two Cauchy--Schwarz steps in the earlier
Fisher route. It identifies
the full nonnegative remainder rather than only its optimized lower bound. It also
gives the direct endpoint estimate

\[
x(t)\le x(0)e^{J[0,t]/2}.
\]

Consequently, finite centered action is a conditional hypothesis sufficient for
continuation of a periodic strong solution. B201 now derives internally, with its
own Parseval convention,

\[
\frac{I_N}{x}\le4E\mathcal A_c,\qquad
\operatorname{Fisher}=\frac1\nu\int\frac{I_N}{x}\,dt\le4J.
\]

Thus finite \(J\) implies finite Fisher action without relying on another packet.

## Sharpness and the genuine-NSE obstruction

An exact \(H^1\)-orthonormal two-shell path on eigenvalues \(1\) and \(4\) realizes
\(R=0\) while \(x\) doubles from \(7/4\) to \(7/2\). Along it,

\[
K=A=\tfrac12\log2,
\]

so the geometric action is exactly \(2\log2\). This proves sharpness only for the
projective Hilbert geometry. The path is not a Navier--Stokes trajectory.

The exact shear

\[
u(t,z)=(2e^{-\nu t}\cos z+e^{-4\nu t}\cos2z,0,0)
\]

is a complementary no-go on a genuine globally smooth NSE solution. It has
\(N=n=0\), hence \(J=0\), while \(V>0\) and \(\|\phi_t\|_1>0\) at every finite
time. The positive projective-speed and variance terms cancel the negative
logarithmic endpoint exactly. Therefore no unsigned total-speed or total-variance
bound follows from \(J\) alone.

## Decision boundary

Finite centered action is a conditional hypothesis; B201 does not prove it for
arbitrary data. The lower toll does not bound total centered action, and the exact
shear shows why signed endpoint bookkeeping cannot simply be removed. No all-data
global regularity, Clay solution, or novelty claim is made.

The next falsifiable theorem gate is NSE-specific:

\[
R[a,b]\ge\delta\log(x_b/x_a)
\]

for a universal \(\delta>0\) on every upward episode, versus a sequence of smooth
periodic upward NSE episodes with \(R/\log(x_b/x_a)\to0\). The abstract saturator
rules out proving a positive \(\delta\) from projective Hilbert geometry alone.

## Reproduction record

The certificate uses exact Fraction arithmetic for a nondegenerate pointwise
identity witness, the two-shell endpoints, and the decaying-shear moments. Strict
frozen Pydantic models reject extra fields and altered literals. The focused test
re-signs mutated mathematical payloads, mutates artifact paths and digests, rebuilds
both JSON artifacts byte for byte, and performs a fresh-copy module replay.
