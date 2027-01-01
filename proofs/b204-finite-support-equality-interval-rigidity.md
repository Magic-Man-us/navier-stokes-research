# B204: finite-support equality-interval rigidity

## Theorem

Let `u` be a nonzero, mean-zero, smooth periodic divergence-free solution of

$$
u_t+\nu Lu=N(u),\qquad L=-\Delta,\qquad
N(u)=P(u\times\operatorname{curl}u),\qquad \nu>0,
$$

on a nonempty open time interval. Use the physical `L2` pairing and define

$$
H=\frac12(u,u),\quad E=\frac12(u,Lu),\quad D=(Lu,Lu),\quad
S=(Lu,N),
$$

and

$$
x=\frac{D}{2E},\qquad \lambda=\frac EH,\qquad
\alpha=\frac{S}{2E},\qquad n=N-\alpha u,\qquad m=Lu-xu.
$$

Assume throughout the interval that

$$
n=2\nu m. \tag{1}
$$

Then

$$
N=2\nu(L-\lambda)u,qquad
u_t=\nu(L-2\lambda)u. \tag{2}
$$

For any base time `t0`, put `tau=t-t0`, `v=u(t0)`, and

$$
w(\tau)=e^{\nu L\tau}v,\qquad
A(\tau)=(w,w),\qquad B(\tau)=(w,Lw),\qquad A_0=(v,v).
$$

The solution has the exact reverse-heat representation

$$
u(t)=\frac{A_0}{A(\tau)}e^{\nu L\tau}v,qquad
\lambda(t)=\frac{B(\tau)}{A(\tau)}. \tag{3}
$$

If `v` has finite Fourier support, that support occupies one Stokes shell.
Moreover, equality (1) then forces `N=0`, and for its shell eigenvalue `M`,

$$
u(t)=e^{-\nu M(t-t_0)}u(t_0). \tag{4}
$$

The conclusion is an equality-interval theorem. It does not say that every
single-shell field has zero nonlinearity.

## Equality reduction

Euler energy orthogonality gives `(u,N)=0`. Expanding (1),

$$
N=\alpha u+2\nu(Lu-xu).
$$

Pairing with `u` and using `(u,u)=2H` and `(u,Lu)=2E` gives

$$
0=2H\alpha+4\nu E-4\nu xH.
$$

Therefore

$$
\alpha=2\nu\left(x-\frac EH\right)=2\nu(x-\lambda),
$$

which proves the first identity in (2). Substitution into the NSE equation
proves the second. For a Fourier mode with Stokes eigenvalue
`mu_k=|kappa_k|^2`,

$$
\frac{d}{dt}u_k=\nu(\mu_k-2\lambda(t))u_k. \tag{5}
$$

Thus a Fourier zero stays zero, and every nonzero Fourier coefficient keeps
its complex direction. In particular, the Fourier support is fixed throughout
the interval.

## Reverse-heat representation

Solving (5) separates a common scalar factor from the mode-dependent factor:

$$
u_k(t)=\gamma(\tau)e^{\nu\mu_k\tau}v_k,qquad
\frac{\gamma'}\gamma=-2\nu\lambda,qquad \gamma(0)=1.
$$

Hence `u=gamma*w`. The common factor cancels in the quotient `E/H`, so

$$
\lambda=\frac{(w,Lw)}{(w,w)}=\frac BA.
$$

Also

$$
A'=2\nu B,qquad \frac{A'}A=2\nu\lambda.
$$

It follows that `(gamma*A)'=0`. Since `gamma(0)=1` and `A(0)=A0`,
`gamma=A0/A`, which proves (3). The representation also proves that the support
and mode directions are time-independent even though their relative weights
evolve by reverse heat.

## Full ordered convolution identity

Write

$$
v=\sum_k v_k e^{i\kappa_k\cdot x},\qquad \mu_k=|\kappa_k|^2,
$$

and let the Parseval convention be

$$
(f,g)=c_{\mathbb T}\sum_k\operatorname{Re}(\overline{f_k}\cdot g_k),
\qquad c_{\mathbb T}>0.
$$

For each occupied shell define

$$
a_r=c_{\mathbb T}\sum_{\mu_k=r}|v_k|^2.
$$

Thus

$$
A=\sum_r a_r e^{2\nu r\tau},\qquad
B=\sum_r r a_r e^{2\nu r\tau}. \tag{6}
$$

Because `N` is quadratic and `u=(A0/A)w`, (2) gives

$$
N(w)=\frac{2\nu}{A_0}(ALw-Bw). \tag{7}
$$

Define the ordered Fourier interaction

$$
\mathcal B_k(v_p,v_q)
=P_k\!\left[v_p\times(i\kappa_q\times v_q)\right].
$$

The `k` coefficient on the left of (7) is the full, untruncated convolution

$$
\sum_{p+q=k}e^{\nu(\mu_p+\mu_q)\tau}\mathcal B_k(v_p,v_q).
$$

Using (6), the `k` coefficient on the right is

$$
\frac{2\nu}{A_0}v_k
\sum_r(\mu_k-r)a_r e^{\nu(\mu_k+2r)\tau}.
$$

Equating each exponential rate `sigma` yields

$$
\boxed{
\sum_{\substack{p+q=k\\\mu_p+\mu_q=\sigma}}
\mathcal B_k(v_p,v_q)
=\frac{2\nu}{A_0}v_k
\sum_{\substack{r\\\mu_k+2r=\sigma}}(\mu_k-r)a_r.} \tag{8}
$$

This identity holds for every output `k`, including when `v_k=0`. In that
absent-output case every right-side coefficient is zero, so (8) retains all
full-PDE convolution constraints. No Galerkin projection or omission of absent
modes is being used.

For finite support, (8) is just uniqueness of a finite exponential polynomial.
For infinite support, choose the base time strictly inside the open interval.
The reverse-heat representation at a later time gives a positive exponential
spectral moment of `v`. On a smaller subinterval the Fourier and quadratic
series therefore converge with enough exponential margin to compare the
discrete rates. This supplies the same ratewise identity, but not a maximal
shell.

## Finite-support contradiction

Assume that the fixed finite support occupies at least two shells. Let

$$
m=\min\{\mu_k:v_k\ne0\},\qquad
M=\max\{\mu_k:v_k\ne0\}.
$$

Mean zero gives `m>0`, and the two-shell assumption gives `m<M`. Choose a
lowest-shell mode `k0` with `mu_k0=m` and `v_k0` nonzero. In (8), inspect the
rate

$$
\sigma_*=m+2M.
$$

Every occupied input satisfies `mu_p,mu_q<=M`. Therefore the left side has no
pair at this rate because

$$
\mu_p+\mu_q\le2M<m+2M=\sigma_*.
$$

Its coefficient is zero. On the right, the only shell with
`m+2r=sigma_*` is `r=M`, and its coefficient is

$$
\frac{2\nu}{A_0}(m-M)a_Mv_{k_0}\ne0. \tag{9}
$$

Indeed `nu>0`, `A0>0`, `m-M<0`, `a_M>0`, and `v_k0` is nonzero. Equations
(8) and (9) contradict one another. Hence finite support occupies one shell.

If the shell eigenvalue is `M`, then `lambda=M` and `Lu=Mu`. Equation (2)
now gives

$$
N=2\nu(L-M)u=0,
$$

and the NSE reduces to `u_t=-nu*M*u`, proving (4). The order of the statement
matters: the equality hypothesis plus single-shell support forces `N=0`.
Single-shell support alone was not used to assert zero nonlinearity.

## Infinite-support helicity constraint

Let `omega=curl u`. Euler helicity orthogonality is

$$
(\omega,N)=0,
$$

because the Leray projector is self-adjoint on divergence-free test fields and
`omega dot (u cross omega)=0` pointwise. Combining this with (2) gives

$$
(\operatorname{curl}w,Lw)=\lambda(\operatorname{curl}w,w). \tag{10}
$$

Define the signed shell helicity

$$
h_r=c_{\mathbb T}\sum_{\mu_k=r}
\operatorname{Re}\!\left(\overline{v_k}\cdot(i\kappa_k\times v_k)\right)
$$

and

$$
G(\tau)=\sum_r h_r e^{2\nu r\tau}.
$$

Equation (10) says `G'=2nu*lambda*G`, while `A'=2nu*lambda*A`.
Consequently `(G/A)'=0`, so `G=cA` for one real constant `c`. Uniqueness of
the exponentially convergent shell series gives the shellwise condition

$$
h_r=c a_r \tag{11}
$$

on every occupied shell. In helical sectors this is

$$
a_r^+-a_r^-=\frac{c}{\sqrt r}(a_r^++a_r^-).
$$

If total helicity vanishes, then `c=0`, and every occupied shell has zero net
helicity.

Condition (11) is necessary, not sufficient. With infinite support there is
no maximal shell. At the low output `k0`, high nearly opposite modes can have
`p+q=k0` and feed each exponent rate. Thus the finite-support ceiling
`mu_p+mu_q<=2M` has no analogue. The exponential tail obtained above does not
by itself exclude exact high--high-to-low cancellations.

## Exact rational witnesses

The certificate contains a two-shell pointwise algebra witness with shell
eigenvalues `(1,4)`, squared shell norms `(4,2)`, and `nu=1/2`. It reconstructs

```text
H=3, E=6, D=36, lambda=2, x=3, alpha=1, S=12.
```

The nonlinear multipliers `(-1,2)` obey energy orthogonality. The centered
nonlinear multipliers and the `(L-x)` multipliers are both `(-2,1)`, so
`n=2nu*m`. At the base time, `A0=6`, `B0=12`, `A'=12`, and `gamma'=-2`; the
two mode rates are `(-3/2,0)` on both sides of the reverse-heat derivative.
This is a pointwise algebra witness, not an NSE equality interval.

A separate forbidden-rate witness takes `m=1`, `M=4`, shell masses `(3,2)`,
and `nu=1/2`. It gives

```text
sigma*=9, maximum input-pair rate=8, strict gap=1,
(2nu/A0)(m-M)a_M=-6/5.
```

It checks the strict inequality and nonzero scalar in (9) without claiming to
be an NSE state.

## Truth boundary

B204 proves rigidity only for an equality that persists on an open interval
and whose Fourier support is finite. It also proves the necessary shellwise
helicity constraint for infinite support. It proves no infinite-support
rigidity, no uniform residual gap away from equality, no continuation theorem,
no all-data global regularity, no Clay result, and no literature-novelty claim.
