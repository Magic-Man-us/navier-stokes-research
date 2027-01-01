# B111 vertical-boundary flux theorem design: hostile review

Date: 2026-08-29

## Verdict

**ACCEPT. No actionable findings.**

The reviewed bytes are:

```text
beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf
research/b111-vertical-boundary-flux-route.md
```

The projected energy identity, boundary-shell support, signed stretching
convention, Dini inequality, recursive variation-of-constants formula, and
asymptotic transfer all rederive correctly.  The design explicitly leaves the
application constants, complementary portals, nonlinear closure, and endpoint
trace open.  No B111 application was run.

## Independent derivation

### 1. Sharp projection, Leray, and skew transport

Let `R` be either the sharp vertical tail `Q_M` or its product with a real,
Hermitian-symmetric horizontal Fourier projection, and put `q=Rw`.  Fourier
projections commute with divergence and the Leray projection, so `q` remains
real and divergence-free.  Pairing the projected equation with `q` gives

```text
<q,R P_L z>=<q,z>.
```

For periodic divergence-free `a`, integration by parts gives

```text
Re <q,(a dot grad)q>
= (1/2) integral a dot grad |q|^2 =0.
```

This remains true after the combined sharp projection.  One does not need
`T_a q` to remain inside the retained sector: outputs orthogonal to `q` vanish
in the pairing.  Thus the design does not make an invalid post-projection
cancellation, and Leray introduces no extra term.

### 2. Exact bandwidth portal

If `a` has vertical grades `|r|<=b`, an input `|m|<=M-b` produces only
`|m+r|<=M`.  Therefore

```text
Q_M T_a P_M = Q_M T_a B_(M,b),
B_(M,b): M-b<|m|<=M,
```

exactly as stated.  The same support argument, with the derivative acting on
`a`, gives

```text
Q_M[(P_M-B_(M,b))w dot grad]a=0.
```

Hence both low-to-tail cross terms use the same finite input shell even though
only the first is literally the operator identity (2).  Positive and negative
vertical boundaries are both included by the absolute-grade shell.

### 3. Sign, stretching, and every energy cross term

The repository rotational convention is equivalent, after Leray, to the
dissipative convective sign in the design.  With `w=q+p`, the exact tail energy
identity contains:

```text
-||grad q||_2^2,
-Re<q,(a dot grad)q>                         =0,
-Re<q,(q dot grad)a>                         <=s_a||q||_2^2,
-Re<q,(a dot grad)p>,
-Re<q,(p dot grad)a>,
+Re<q,g>.
```

There is no diffusion cross term because the sharp Fourier projection
commutes with `Delta`.  The definition

```text
-Re<v,(v dot grad)a> <= s_a||v||_2^2
```

therefore has the correct sign; its matrix realization is the largest
eigenvalue of the matching negative symmetric strain form.

For the low-horizontal boundary input `p_b`, `|k_h|<K_h` and `|m|<=M` imply

```text
||grad p_b||_2 <= sqrt(K_h^2+M^2)||p_b||_2.
```

Consequently the two cross terms are bounded by

```text
||q||_2 [||a||_infty sqrt(K_h^2+M^2)
          +||grad a||_infty] ||p_b||_2.
```

Moreover `||p_b||_2<=e_(M-b)`.  This proves the stated `c_M` for the declared
low-horizontal sector, with no missing factor.  Boundary inputs outside that
sector are not silently charged to `c_M`: the design puts them in `h_M` and
requires both directions of the high-horizontal portal through the disjoint
B109 partition.  Horizontal mean grades `k_h=0` are inside the low-horizontal
estimate; if separated for B109, their cross portals are likewise part of the
declared `h_M` ownership.

Using `||grad q||_2^2>=(M+1)^2||q||_2^2`, Cauchy--Schwarz for the cross/source
terms, and the standard upper-Dini argument at `e_M=0` gives exactly

```text
D^+e_M <= -[(M+1)^2-s_a(t)]e_M
           +c_M e_(M-b)+h_M+||Q_Mg||_2.
```

Taking the time infimum in `delta_M` is outward.  The design therefore owns
transport, stretching, complementary portals, and source; no mean,
high-horizontal, or forcing term is missing from the stated conditional
hierarchy.

### 4. Variation of constants and recursion

For `delta_M>0` and zero initial correction, the scalar comparison equation
gives

```text
e_M(t)<=integral_0^t exp[-delta_M(t-s)]
  [c_M e_(M-b)(s)+h_M(s)+f_M(s)] ds.
```

Taking finite-horizon suprema yields (10) with

```text
eta_M=(1-exp(-delta_M T))/delta_M.
```

Writing `a_j=eta_(M_j)c_(M_j)` and
`b_j=eta_(M_j)[H_(M_j)+F_(M_j)]`, repeated substitution of
`E_j<=a_jE_(j-1)+b_j` gives

```text
E_N <= product_(j=1)^N a_j E_0
       +sum_(ell=1)^N b_ell product_(j=ell+1)^N a_j.
```

The source factor belongs at `ell`, and the homogeneous factors begin at
`ell+1`; there is no off-by-one product.

### 5. Large-cutoff behavior

With fixed `K_h` and uniform bounds on `s_a`, `||a||_infty`, and
`||grad a||_infty`, one has

```text
c_M=O(M),
delta_M=(M+1)^2-O(1)=M^2+O(M),
eta_M<=1/delta_M,
eta_M c_M=O(1/M).
```

Along `M_j=M_0+jb`, the product is bounded by a constant-to-the-`N` multiple
of `1/N!`.  The asymptotic claim is therefore correct and does not reintroduce
a bounded same-space norm for the vertical derivative.

## Application and truth-boundary audit

A fresh exact reconstruction from the permanent B96 sources returned:

```text
launch modes             44
nonzero rate groups      630
nonzero D1 modes         622
center modes             658
center vertical grades   {-2,-1,0,1,2}
nonzero-grade rows       160
vertical-component rows  80
```

Thus the B106 bandwidth `b=2` and the 658-center-row statement are exact.  The
source/support reconstruction was not a B111 application.

The remaining boundaries are explicit:

- predeclared cutoffs, whole-slab center bounds, all high-horizontal portals,
  every defect/source, and directed arithmetic are required;
- nonlinear contributions enter `F_M` only when their complete tail norm is
  independently owned, and the linear recursion cannot be used for `Q(w,w)`
  without a nonlinear shell-flux theorem;
- nonpositive damping, a transfer factor at least one, or an unowned portal is
  a named route failure; and
- no constants, nonlinear closure, trajectory, endpoint, continuation,
  general-regularity, or Clay result has been proved.

The theorem design is therefore internally sound and fail-closed at its stated
scope.
