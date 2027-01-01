# B114 anisotropic vertical-portal coefficient

Date: 2026-08-29

## Statement

Let `a=H+D1` be the exact B96 first-Picard center on

```text
0<=t<=T=1/2500000.
```

In the low-horizontal sector `|k_h|<K_h`, with `K_h=77910`, let `Q_M`
project onto vertical grades `|m|>M`.  At the fixed cutoff

```text
M=500000,
```

the B111 vertical boundary portal has a certified one-shell transfer
coefficient

```text
theta_M < 1/700.                                       (1)
```

This coefficient owns the complete finite center and the whole time slab.  It
does not own the high-horizontal portal, the shell input, the center defect,
the nonlinear correction, or an endpoint bound.

## Exact support sharpening

Write

```text
a=a_0+a_x,
```

where `a_0` contains center modes of vertical grade zero and `a_x` contains
the four nonzero grades `{-2,-1,1,2}`.  Since multiplication by `a_0`
preserves vertical grade,

```text
Q_M [(a_0 dot grad)p+(p dot grad)a_0]=0                (2)
```

whenever `p` is supported in `|m|<=M`.  Thus only `a_x` enters the
low-to-tail portal.  The exact B96 reconstruction gives four nonzero-grade
heat-shear modes and 160 nonzero-grade D1 rate rows, 40 at each grade.

For a complex coefficient, use the component box magnitude

```text
|z|box=|Re z|+|Im z|.
```

Define the whole-slab coefficient-Wiener caps

```text
A_h=sum_(k_3!=0)(|a_(k,1)|box+|a_(k,2)|box),
A_3=sum_(k_3!=0)|a_(k,3)|box,
G_x=sum_(k_3!=0)|k|_1 |a_k|box.                        (3)
```

The heat-shear rows use their launch magnitude.  Each D1 rate group with
input heat rate `mu` and output rate `r=|k|^2` uses the exact whole-slab
Duhamel cap

```text
0<=Phi_(r,mu)(t)<=min(T,1/r,1/mu).                     (4)
```

All rate groups are summed, so (3) remains outward even when groups sharing
an output mode cancel in the true center.

## Anisotropic portal inequality

For an input Fourier mode `ell` in the declared low-horizontal, low-vertical
sector,

```text
|ell_h|<K_h,    |ell_3|<=M.
```

Consequently

```text
|a_(k,x) dot ell|
 <=K_h(|a_(k,1)|+|a_(k,2)|)+M|a_(k,3)|.               (5)
```

Young's convolution inequality, the `L2` contraction of Leray projection,
and the matrix bound for `(p dot grad)a_x` give

```text
||Q_M P_L[(a dot grad)p+(p dot grad)a]||_2
 <=c_M ||B_(M,2)p||_2,

c_M=K_h A_h+M A_3+G_x.                                (6)
```

Here `B_(M,2)` is the exact two-shell boundary projector.  Equation (2), not
smallness, removes every grade-zero center row from (6).

## Internal damping and exact gate

The complete coarse signed center cap is reconstructed independently as

```text
S_bar=2 C_105+G_planar_heat+G_shear+G_D1,              (7)
```

where `C_105` bounds positive strain of the trace-free planar launch.  The
factor two converts it outward to negative strain.  B111 then gives

```text
delta_M=(M+1)^2-S_bar,
eta_M<=1/delta_M,
theta_M<=c_M/delta_M.                                  (8)
```

The executable certificate reconstructs all 44 launch modes, all 630 D1 rate
groups, all 160 crossing D1 rows, and the exact four-grade count before
checking

```text
delta_M>0,
700 c_M<delta_M.                                       (9)
```

The second strict integer/rational comparison proves (1).  No floating-point
quantity enters (9).

## Consequence

B113 proves that the unweighted internal tail form grows at `M=100000` for
one frozen time.  B114 does not contradict it: viscosity at the nested cutoff
`M=500000` dominates the complete coarse signed strain cap, while exact
support localization prevents the large grade-zero planar velocity from
being charged as boundary transport.  This proves one robust linear
low-horizontal vertical-shell coefficient and makes an iterated boundary
hierarchy numerically plausible.

## Truth boundary

The certificate does not bound `E_(M-2)`, iterate shells, own either
high-horizontal portal, include residual or nonlinear forcing, construct a
trajectory, close the B106 endpoint box, enter B95, prove continuation,
blowup, arbitrary-data regularity, global regularity, or a Clay result.
