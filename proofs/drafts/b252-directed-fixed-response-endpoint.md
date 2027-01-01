# B252: directed fixed-response endpoint certificate

## Claim

For the exact B249 dyadic trial `U`, the exact Gaussian-dyadic B251 response
`X`, and the current B234 analytic heat profile, define `Y=UX`.  In the B251
completion inequality, the resulting eight-dimensional lower matrix satisfies

~~~text
lambda_min(L_X) >= 1.3237114512680098e-10 > 1e-10.
~~~

Consequently the current-profile adjoint in the B233/B247 periodic Feshbach
reduction is invertible.  The accepted comparison is an exact integer
inequality.  The decimal above is only a readable rendering.

Since `P_beta=L_beta*`, the forward frozen streamwise operator is also
invertible.  Thus every mean-zero `L2` source, including the smooth B233
exterior source, is compatible and has a unique response in `H2`.  This
theorem does not construct that response, close the other stationary
equations, control a Navier--Stokes trajectory, prove global regularity, or
solve the Clay problem.

## 1. Completion inequality

Let

~~~text
H = beta^2 I + T* T,
f = D_Q^(-1/2) K,
V = D_Q^(1/2) U,
g = V X,
Y = U X,
C = U* K,
beta = 1e-8.
~~~

For every frozen `g`, without requiring a solve or injectivity of `U`,

~~~text
f* H^(-1) f >= f* g + g* f - g* H g.
~~~

Indeed, the difference is

~~~text
(H^(-1/2)f-H^(1/2)g)*(H^(-1/2)f-H^(1/2)g) >= 0.
~~~

Therefore

~~~text
L_X = beta [D_P + C*X + X*C
                 - beta^2 Y*D_QY
                 - (A_qY)*D_Q^(-1)(A_qY)]
      <= Herm(F).
~~~

Strict positivity of `L_X` proves strict accretivity and invertibility of `F`.
B233's exact block equivalence then proves invertibility of the current-profile
adjoint `L_beta`.  Because `P_beta=L_beta*`, closed-operator adjoint duality
also makes `P_beta` invertible from `H2 intersect L2_0` onto `L2_0`.

## 2. Exact finite inputs

The B249 archive stores `U` as signed int16 Gaussian numerators with
block-column dyadic exponents.  Its 271,616 ordered rows are the complete high
rectangle `|n|<=132`, `|m|<=512`, with 215,072 nonzero rows.  The B251 response
is a frozen 153 by 8 complex-binary64 matrix, interpreted exactly as Gaussian
dyadics; all components admit common exponent `-75`.

The source term `R_J=C_J*X` is reconstructed from B251's exact source cross.
The finite binary-profile window needed by the source is exactly
`|j|<=513`; no source tail can pair with `Y` outside this window.

B250 constructs `G_D=U*D_QU` exactly at common exponent `-125`.  Contracting it
with the exact response by Python-integer Gaussian products gives

~~~text
D_Y = X*G_DX
~~~

at common exponent `-275`.  Its canonical digest is
`412089f8a282028d02b4d0e89cac09e87aa4aa2f418844c8314cb9280ece6fc7`.
An independent long-double endpoint contraction contains every exact entry.

## 3. Directed finite-head action

The interval kernel uses the platform's 80-bit x87 `long double`: 63 explicit
mantissa bits in 16-byte storage, exponent maximum 16,384, round-to-nearest,
and gradual underflow.  Exact rationals are converted by comparison through
`as_integer_ratio()` and then widened by two `nextafter` steps.  Every
addition, subtraction, multiplication, integer scaling, reciprocal, and
inverse-transform division is outward widened.  The proof path contains no
NumPy FFT, eigensolver, linear solve, BLAS reduction, or matrix multiplication.

The 8,192-point B242 exact root table is converted endpoint by endpoint and
then sampled with stride two.  Thus the 4,096-point forward roots enclose
`exp(-2 pi i k/4096)` after conjugation.  The maximum converted rectangular
root width is `9/2^64`, below `5e-19`.

The response length is 1,025 and the retained profile-head length is 1,537.
Since

~~~text
1025 + 1537 - 1 = 2561 < 4096,
~~~

the first 2,561 cyclic-convolution entries equal the desired linear
convolution and no exterior reentry term exists.  For each planar shift
`ell` in `{-3,-2,-1,1,2,3}`, the stored scaled action is

~~~text
6 A_ell Y = i [6 q_ell*(mY) - (6n/ell)(j q_ell)*Y].
~~~

The factor six clears every planar denominator.  If `R=6A_JY`, then

~~~text
N_J = (A_JY)*D_Q^(-1)(A_JY)
    = sum_(n,m) R_(n,m)* R_(n,m)
      / [18(2n^2+2m^2-5)].
~~~

All six shifts are accumulated before the Gram, preserving their cross terms.
The output census is 694,022 rows.  The raw action endpoint width is about
`2.0172e-10`; after the weighted Gram and multiplication by `beta`, the full
rowwise interval-width allowance is at most `2.616077412240311e-17`, below the
predeclared `1e-12` stop gate.

The Gram is intersected with its conjugate transpose.  Empty intersections or
an imaginary diagonal not containing zero abort the certificate.

## 4. Analytic-profile bridge

The finite action uses binary profile coefficients on `|j|<=768`.  For each
shift `p=1,2,3`, four independent errors are bounded in exact rational
arithmetic:

1. the directed B242 sample-to-binary-coefficient interval;
2. the omitted 96-term heat-series contribution;
3. cyclic aliasing from the 8,192-point grid;
4. the true analytic action tail beginning at `|j|=769`.

The heat and alias moments are replaced only by larger simple rational caps,
`1e-30` and `1e-290`, after exact comparison.  With `q=10/11` and the B239
coefficient caps `C_p`, the omitted action tail is

~~~text
T_(p,0) = 2 C_p q^769/(1-q),
T_(p,1) = 2 C_p q^769(769-768q)/(1-q)^2.
~~~

Let `E^A_(p,0/1)` be the four-part action moments and `E^S_(p,0/1)` the
three-part source moments.  Direct interval Grams give rational upper bounds

~~~text
nu_Y = 4.844521331247645e6,
nu_m = 1.3204686974236417e8,
nu_n = 4.2104360364248745e7,
nu_B = 1.410338731360858e1.
~~~

Here `nu_B` bounds `||D_Q^(-1/2)A_JY||`.  Set

~~~text
xi     = 2 sum_p(E^A_(p,0) nu_m + E^A_(p,1) nu_n/p),
rho    = 816497/1000000 > sqrt(2/3),
eta    = rho xi,
kappa  = 2 sum_p(E^S_(p,0) + E^S_(p,1)/p).
~~~

The divisors are exactly `1,2,3`; the erroneous historical `/30` is not used.
Exact integer arithmetic gives

~~~text
3*816497^2 - 2*1000000^2 = 2053027 > 0,
eta   <= 2.739410731061432e-7,
kappa <= 3.830514947581480e-15.
~~~

The complete lower-matrix allowance is

~~~text
epsilon_an = beta(2 nu_Y kappa + 2 nu_B eta + eta^2)
           <= 7.764108208033155e-14
           < 5e-13.
~~~

The exact rational value, rather than the displayed decimal, is subtracted
from every diagonal entry.

## 5. Exact endpoint reduction

Form the Hermitian interval

~~~text
L_cert = beta[D_P + R_J + R_J*
                   - beta^2 D_Y - N_J]
         - epsilon_an I.
~~~

Every endpoint is enclosed in the minimal dyadic hull at exponent `-100` by
exact integer floor or ceiling.  Its canonical digest is
`f90d2a9b48c093eedc45c7dffa34ff844f18aec46f0139efb0310823795253fb`.

The frozen Gaussian-integer preconditioner represents `P=2^-30 P_Z[i]` and
has file digest
`1078e5c486721df949fac86dd48115615af96d5525fab34934c06140b90c0652`
and raw-array digest
`0bef86708e8dfdb8c05380645f2e142688080869ea89f044c98a46f70bea10fa`.
Pure Python-integer interval products form

~~~text
B = P* L_cert P,     exponent -160,
S = P* P,            exponent  -60.
~~~

Hermitian interval Gershgorin and the `|Re|+|Im|` magnitude majorant give

~~~text
g = 193460646476343800501910129205097504416,
u = 1152921511389654708.
~~~

Thus

~~~text
lambda_min(L_cert) >= (g/u) 2^-100
 = 6045645202385743765684691537659297013
   / 45671926435285412840817505683057934174670290944
 = 1.3237114512680098e-10.
~~~

The acceptance test performs no division:

~~~text
10^10 g - u 2^100
 = 473104818834304794112941110193121150570550689792
 > 0.
~~~

The certified surplus above `1e-10` is about
`3.237114512680099e-11`.

## 6. Scope

B252 proves positivity of one rigorously enclosed eight-dimensional
fixed-response lower matrix and therefore invertibility of the adjoint for the
current analytic profile.  This closes the finite/directed endpoint gate left
open by B251.

The B233 exterior source is smooth and mean-zero, so it lies in the range of
the forward operator and has a unique `H2` streamwise response.  B252 does not
compute or enclose that response, solve the other nonlinear stationary
equations, establish persistence of a stationary shape, construct a
Navier--Stokes trajectory, or prove any global regularity statement.  Those
are separate gates and remain false in the machine-readable truth boundary.
