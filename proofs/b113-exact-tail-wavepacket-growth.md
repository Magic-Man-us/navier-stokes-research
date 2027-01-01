# B113 exact vertical-tail wavepacket growth lemma

Date: 2026-08-29

## Statement

Let `a(t)=H(t)+D1(t)` be the exact B96 first-Picard center and fix

```text
t*=1/168575810,
M=100000,
K_h=77910.
```

There is an explicit real, mean-zero, divergence-free Fourier polynomial `q`
supported in

```text
|m|>M,    |k_h|<K_h,
```

for which the frozen linearized Navier--Stokes energy form satisfies

```text
-||grad q||_2^2-Re<q,(q dot grad)a(t*)>
   >3000000000 ||q||_2^2.                              (1)
```

The transport term is absent because

```text
Re<q,(a(t*) dot grad)q>=0.                              (2)
```

Equation (1) is an instantaneous positive numerical-range witness for the
finite B96 center's linearized low-horizontal vertical-tail operator.  It
rules out a uniformly dissipative internal-tail estimate at this time and
cutoff.  It does not assert that this direction is reached by the correction,
that a perturbation grows on an interval, or that nonlinear evolution grows.

## Exact wavepacket

Use the transformed horizontal lattice matrix

```text
B=[[-46,9],[9,46]],       B^T B=2197 I.
```

Fix

```text
R=768,
L=1,
V=(58240399,664117652),
x*=(3838/4096,1104/4096,14/64)
```

in units of `2 pi`.  For

```text
(alpha,beta) in [-R,R]^2,
m in {100001,100002,100003},
p=(B(alpha,beta),m),
P=p_h dot V,
```

put

```text
d_p=(V_1,V_2,-P/m),
q_p=d_p exp(-i p dot x*),
q_(-p)=conj(q_p).
```

Every coefficient is exactly divergence-free because `p dot d_p=0`.  The
positive cluster has

```text
3(2R+1)^2=7087107
```

modes, and Hermitian reflection gives a real field with `14174214` modes.  The
two clusters are disjoint and contain no zero mode.  Their closest vertical
grades differ by `200002`, while the center has exact vertical bandwidth two,
so the center cannot couple the positive cluster to the negative one.

The vertical support obeys `|m|>100000`.  The transformed lattice identity
gives the exact horizontal corner check

```text
max |p_h|^2=2197*2*768^2
             =2591686656
             <77910^2
             =6069968100.                              (3)
```

Thus `q` lies strictly in the declared sector.

## Exact energy and dissipation

Write

```text
A=(-46,9) dot V,
C=(9,46) dot V,
n=2R+1,
S2=sum_(j=-R)^R j^2,
S4=sum_(j=-R)^R j^4.
```

For the positive cluster, direct summation gives

```text
E_+=sum_m [n^2 |V|^2+n S2(A^2+C^2)/m^2],              (4)

D_+=sum_m {
 |V|^2[2197*2nS2+m^2 n^2]
 +2197(A^2+C^2)[nS4+S2^2]/m^2
 +nS2(A^2+C^2)}.                                       (5)
```

The mixed odd moments vanish on the symmetric box.  The negative cluster
contributes the same energy and dissipation, so the common factor two cancels
from all quotients.  The permanent certificate evaluates (4)--(5) as exact
rational numbers.

## Exact stretching reduction

For a center mode `k=(B(f,g),z)`, let the intersection moments range over the
horizontal indices for which both `p` and `p+k` remain in the box:

```text
N=sum 1,
P1=sum P,
P2=sum P^2,
H=A f+C g.
```

For every retained positive vertical grade `m` with `m+z` also retained,

```text
k dot d_p=H-zP/m,

C_(k,h)=V[H N-z P1/m],

C_(k,3)=-[H(P1+H N)-z(P2+H P1)/m]/(m+z),              (6)
```

where `C_k=sum d_(p+k)(k dot d_p)`.  Fourier convolution and the fixed phases
then give

```text
-Re sum_p conj(q_(p+k)) dot [i(k dot q_p)a_k(t*)]
 =Im[C_k dot a_k(t*) exp(i k dot x*)].                  (7)
```

Both signs of every Hermitian center mode are genuine ordered interactions in
the positive cluster.  The negative cluster supplies the same real value and
therefore the same common factor two as (4)--(5).

The certificate reconstructs all 44 exact launch rows and all 630 exact B96
rate groups.  It evaluates

```text
H_k(t*)=U0_k exp(-|k|^2 t*),

D1_k(t*)=sum_lambda G_(k,lambda)
  [exp(-lambda t*)-exp(-|k|^2 t*)]/(|k|^2-lambda),      (8)
```

with the resonant value `t* exp(-|k|^2 t*)`.  Exact rational range reduction
and alternating Taylor bounds enclose every exponential.  A rational Machin
formula and alternating sine/cosine bounds enclose every 4096th-root phase.
All coefficient, moment, and accumulation arithmetic is rational interval
arithmetic.

## Certified gate

Let `F_+` be the outward interval sum of (7).  The permanent success gate is

```text
lower(F_+)-D_+ > 3000000000 E_+.                       (9)
```

The independently replayed scratch certificate closed (9).  In quotient
form its directed endpoints are approximately

```text
lower(F_+/E_+)  14509530893.596037...,
D_+/E_+         10879764632.378330...,
lower((F_+-D_+)/E_+)
                 3629766261.217706... .                 (10)
```

The exact comparison, not the displayed decimals, is authoritative.  Its
excess over the three-billion gate has integer floor `629766261`.

## Consequence for the B111 route

B111's transport cancellation and boundary-shell identity remain correct.
This lemma shows that at `M=100000` the complete signed internal tail form is
not uniformly dissipative for the B96 finite center: a divergence-free field
inside the declared low-horizontal tail has positive combined
viscous-plus-stretching form.  A valid continuation attempt must therefore
move the cutoff, permit transient/non-normal growth in an evolution-family
bound, or change the storage functional.  Replacing the pointwise strain cap
by the sharp unweighted sector form does not rescue this cutoff.

## Truth boundary

The witness concerns one frozen time, one explicit finite Fourier polynomial,
and the linearization about the finite first-Picard center.  It proves no
spectral eigenvalue, semigroup growth interval, nonlinear perturbation growth,
trajectory enclosure, endpoint box, B95 entry, continuation theorem, blowup,
global regularity, arbitrary-data theorem, or Clay Millennium result.
