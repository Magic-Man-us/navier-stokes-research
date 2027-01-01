# B245 centered block-LDU continuation theorem

## Scope

This note proves an exact finite-dimensional factorization theorem for the
B233 high compression. It also records how one factorization solves the
primal and genuine adjoint systems. The theorem applies to the exact analytic
compression under B233's stated smooth, real, divergence-free coefficient
hypotheses. The B245 computation instantiates the same formulas using B234's
sampled binary64 profile and is not directed arithmetic.

The numerical continuation does not prove convergence of the finite Schur
operators, an analytic residual bound, a singular-value enclosure, or an
infinite-dimensional kernel decision.

## Finite high space

For integers `Ny >= 1` and `Nz >= 2`, let

~~~text
Lambda_N = {(n,m): |n| <= Ny, |m| <= Nz}.
~~~

The finite mean-zero census omits `(0,0)`. B233's eight low modes, together
with the origin, are exactly the central square

~~~text
{(n,m): n,m in {-1,0,1}}.
~~~

Hence the high census is

~~~text
Lambda_Q,N = Lambda_N minus the central 3 by 3 square.
~~~

Every high mode obeys

~~~text
n^2 + m^2 >= 4,
n^2 + m^2 - 5/2 >= 3/2.
~~~

Write the exact high compression as

~~~text
B_N = Q_N (beta D - A_q) Q_N,
D e_(n,m) = (n^2 + m^2 - 5/2) e_(n,m).
~~~

With the inner product conjugate-linear in its first argument, skew-adjointness
of transport gives

~~~text
Re <x, B_N x>
= beta <x, D x>
>= 3 beta / 2 ||x||^2.
~~~

Thus `B_N` is invertible and `||B_N^-1|| <= 2/(3 beta)`.

## Centered width-three partition

For every integer `j`, set

~~~text
I_j = {3j-1, 3j, 3j+1} intersect [-Ny,Ny]
X_j = span{e_(n,m): (n,m) in Lambda_Q,N and n in I_j}.
~~~

The `X_j` form an orthogonal partition of the finite high space. Diffusion
preserves `n`; B234's transport has only horizontal shifts

~~~text
-3, -2, -1, 1, 2, 3.
~~~

Therefore a nonzero block can join only the same or adjacent width-three
groups:

~~~text
P_i B_N P_j = 0 when |i-j| > 1.
~~~

This is exact block tridiagonality. It makes no vertical-bandwidth claim: the
vertical interaction inside each block remains dense.

At `(Ny,Nz)=(17,224)`, one vertical line has dimension 449 and the 13 block
dimensions are

~~~text
449,
1347, 1347, 1347, 1347, 1347,
1338,
1347, 1347, 1347, 1347, 1347,
449.
~~~

The central block loses the full central `3 by 3` square, so its dimension is
`3*449-9=1338`. The total is 15,706.

## Exact block-LDU theorem

Order the nonempty groups increasingly. Write

~~~text
A_j = B_(j,j),
E_j = B_(j,j-1),
C_j = B_(j,j+1).
~~~

Define the first pivot by `S_first=A_first`. Recursively define

~~~text
H_(j-1) = S_(j-1)^-1 C_(j-1),
G_j     = E_j S_(j-1)^-1,
S_j     = A_j - E_j H_(j-1).
~~~

Then

~~~text
B_N = L_block diag(S_j) U_block,
~~~

where `L_block` and `U_block` have identity diagonal blocks, `G_j` on the
first lower block diagonal, and `H_j` on the first upper block diagonal.
Multiplying these three factors reconstructs the diagonal and both adjacent
block diagonals, while all other blocks remain zero.

Every pivot exists and inherits the original accretivity. To prove this,
suppose the preceding leading compression has already been inverted. For
`x in X_j`, let

~~~text
y = -B_<j^-1 C_<j,j x.
~~~

Block tridiagonality gives

~~~text
B_<=j (y,x) = (0,S_j x).
~~~

Therefore

~~~text
Re <x,S_j x>
= Re <(y,x), B_<=j (y,x)>
>= 3 beta / 2 (||y||^2 + ||x||^2)
>= 3 beta / 2 ||x||^2.
~~~

Thus each `S_j` is invertible and

~~~text
||S_j^-1|| <= 2/(3 beta).
~~~

This exact result justifies block elimination without a global pivot in exact
arithmetic. It does not certify the forward accuracy or pivot conditioning of
the sampled binary64 realization.

## Primal and adjoint solves

For `B_N X=F`, solve in the factor order:

~~~text
z_first = F_first,
z_j     = F_j - G_j z_(j-1),

y_j     = S_j^-1 z_j,

X_last  = y_last,
X_j     = y_j - H_j X_(j+1).
~~~

The adjoint factorization reverses the triangular roles:

~~~text
B_N^* = U_block^* diag(S_j^*) L_block^*.
~~~

Thus `B_N^* W=G` is solved by

~~~text
a_first = G_first,
a_j     = G_j - H_(j-1)^* a_(j-1),

c_j     = (S_j^*)^-1 a_j,

W_last  = c_last,
W_j     = c_j - G_(j+1)^* W_(j+1).
~~~

The same stored factors serve both systems, but the primal solve order cannot
be reused as though `B_N` were self-adjoint.

For the B244 sign convention, extract the two cross blocks independently:

~~~text
F = Q_N L P = -K_N,
G = (P L Q_N)^* = K_N.
~~~

The binary64 computation solves

~~~text
B_N Z_N = F,
B_N^* W_N = G,
Y_hat_N = -Z_N.
~~~

It evaluates the theorem-oriented retained residuals against the original
assembled blocks:

~~~text
R_N        = -F + B_N Z_N,
R_dagger_N =  G - B_N^* W_N.
~~~

Two same-precision refinement steps use conventional solve residuals and the
same block solver. Refinement is a numerical reliability measure only. It
does not enclose forward error or any analytic quantity.

## Exterior rows and truth boundary

Horizontal shifts leaving `[-Ny,Ny]` are omitted from the square factorization,
not wrapped. After the retained solves, B245 reconstructs primal and dual
graphs and evaluates their padded exterior actions on the full signed 8192
vertical grid. Exterior rows never enter the LDU factors.

The complete B245 result is therefore:

1. an exact finite block-tridiagonal and block-LDU theorem;
2. an independently checked binary64 implementation;
3. a nondirected four-row cutoff continuation with sampled exterior residuals.

The four rows do not falsify horizontal near-kernel behavior beyond Ny=129.
The result is not an analytic sufficient Schur gate, an infinite-cutoff
theorem, an adjoint-kernel decision, a stationary solution, a trajectory
estimate, a regularity proof, or a Clay solution.
