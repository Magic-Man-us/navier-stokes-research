# B189 centered-Laplacian portal exclusion

B189 closes the B187 portal for the one sealed B182 smooth-preimage hypothesis.
It verifies B187's complete local evidence closure first, then combines the
portal bounds with the centered-Laplacian identity, Lu Lu--Doering's published
scalar Agmon estimate, and a written local fixed-direction vector extension.

The exact finite comparison is

```text
rho < 67201/12000 < 6,
x < 64/9,
Lambda^4 < 3025/4096 < 19/20 < theta.
```

An independent direct sign barrier uses `alpha=E/H`, `t=x/alpha`, and
`p=EH/nu^4=rho^2/alpha`: positive production forces
`p>(pi^4/16)t^3/(t-1)^2>=27*pi^4/64>2187/64`, whereas the portal forces
`p<=rho^2<(67201/12000)^2<2187/64`.

The Lu Lu--Doering primary scalar Agmon source (Appendix A, (A.7), (A.14), DOI
`10.1512/iumj.2008.57.3716`) is not vendored. The certificate records its DOI,
the sign convention `A=-Delta`, `N=-P[(u dot grad)u]`, and the local
fixed-direction component argument that avoids a `sqrt(3)` loss. It does not
represent the primary source as a local byte-locked dependency. The standalone
B189 verifier does lock and recursively verify B187's local artifact/dependency
closure.

The result excludes only an assumed smooth B182 preimage, conditional on that
cited lemma. It gives no result for arbitrary trajectories, continuation,
regularity, blowup, or the Clay problem.
