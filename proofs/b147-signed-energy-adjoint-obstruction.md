# B147 signed energy-adjoint obstruction

Date: 2026-08-30
Status: exact theorem for the frozen B56 datum; restricted dual ansatz rejected

## Theorem

Let

```text
k0=(-338,1690,0),
lambda=|k0|^2=2970344,
T4=1/2500000,
zeta=P_k0 e_x=(25/26,5/26,0).
```

Let `u` be any real mean-zero periodic Leray--Hopf solution with the frozen
B56 initial datum and define the terminal functional

```text
ell(u)=-Im u_k0,x.
```

Consider the fixed backward-heat covector

```text
Phi(t)=exp[-lambda(T4-t)]Psi,
Psi_k0=-(i/2)zeta,
Psi_-k0=+(i/2)zeta,
```

and any nonnegative absolutely continuous scalar energy multiplier represented
in reverse time by `beta(s)`. If `beta(0)>=0` and it satisfies the universal
full-state Rayleigh-envelope condition sufficient to make

```text
<Phi(t),u(t)>+alpha(t)E(t)
```

nonincreasing, then

```text
beta(T4) ||U0||_2^2
>3659276781833916369347178351147
 /204743985632117044812500
>17872450.
```

B146 improvement requires this cost to be strictly below

```text
X*=150406478727049/250000000
  =601625.914908196.
```

Therefore no multiplier enforcing this fixed-covector scalar-total-energy
universal full-state Rayleigh comparison can improve the B146 signed support
bound. The exact excess is

```text
14144389976624173662926931633565867
/818975942528468179250000000
>0.
```

This is a no-go theorem for the declared universal comparison. It is not a
no-go for a reachable-set estimate for the frozen datum, a time-dependent
multimode covector, a matrix- or mode-weighted energy, extra moments, or a
trajectory-local phase argument.

## 1. Endpoint support is already exhausted

B146 proves the strict coefficient disk

```text
|u_k0(T4)|<C,
C=76692557/125.
```

Transversality at `k0` gives `u_y=u_x/5`, hence

```text
|u_x|^2<=(25/26)|u_k0|^2<(25/26)C^2.
```

The supremum is approached by imaginary transverse vectors with

```text
u_x=-i(5/sqrt(26))(C-epsilon),
u_y=u_x/5,
u_z=0.
```

Adding the conjugate coefficient at `-k0` preserves reality. Thus the support
value `5C/sqrt(26)` is sharp under the B146 coefficient disk and
transversality, although the disk is strict and the supremum is not attained.
The stored `10^-9` rational grid cap is minimal because its predecessor
squares below this support square and the cap squares above it.

This statement concerns the B146 coefficient disk, not the larger raw endpoint
energy ball.

## 2. Exact terminal Riesz identity

Under the full Fourier pairing, Hermitian reality gives

```text
<Psi,u>
=conj(Psi_k0).u_k0+conj(Psi_-k0).u_-k0
=-Im(zeta.u_k0).
```

Since `zeta=P_k0 e_x` and `u_k0` is transverse, this is exactly
`-Im u_k0,x`. The factor `1/2` is necessary because both target signs occur
in the full pairing. The executable certificate checks the projection and the
identity on four real-linear probes spanning the complex transverse fiber.

## 3. Energy-adjoint comparison

Write

```text
u_t=-Lambda u+Q(u,u),
E=||u||_2^2,
D=<u,Lambda u>,
E'+2D<=0.
```

For `q(s)=exp(-lambda s)` define

```text
Lambda_*(q,beta)
 =sup_(v nonzero) [q b_Psi(v,v)-2 beta D(v)]/E(v),
b_Psi(v,v)=<Psi,Q(v,v)>.
```

The standard distributional energy calculation shows that any outward scalar
comparison must satisfy almost everywhere

```text
beta'(s)>=Lambda_*(exp(-lambda s),beta(s)),
beta(0)>=0.
```

It would then prove

```text
-Im u_k0,x(T4)<=beta(T4)||U0||_2^2,
```

because the frozen launch has no coefficient at either target sign. A positive
`beta(0)` adds a nonnegative terminal energy term that can be dropped; it does
not weaken the bound.

## 4. A physical Hermitian quartet

Choose

```text
p=(0,0,1),
r=k0-p=(-338,1690,-1),
a=(-338,1690,0),
b=(1690,338,0).
```

Then

```text
p.a=0,
r.b=0,
|a|^2=|b|^2=lambda.
```

The repository's exact cross-curl bilinear map reconstructs the sum of the two
ordered target interactions as

```text
Q_k0^(p,r)(a,b)
=-i(5019881360,1003976272,0).
```

Pairing with `Psi` gives

```text
b_Psi=5019881360=1690 lambda.
```

The genuine real field contains the four coefficients at `+/-p,+/-r`.
Consequently

```text
E=4 lambda,
D=2 lambda(lambda+2).
```

This physical doubling is essential. Treating the two complex coefficients as
independent is an outward relaxation for an upper envelope but is not a valid
lower witness. The Hermitian quartet instead proves

```text
Lambda_*(q,beta)>=(845/2)q-(lambda+2)beta.       (1)
```

A separate Hermitian field supported only at `+/-(0,0,1)` has zero target
interaction and `D/E=1`, so

```text
Lambda_*(q,beta)>=-2 beta.                       (2)
```

The low-mode search region `0<|p|^2<=4` contains exactly 32 modes, with shell
counts `6,12,8,6`. The selected witness belongs to its first shell. One
physical witness already triggers the obstruction, so evaluating the other 31
blocks cannot reverse it.

## 5. Exact reverse-time lower comparison

Set

```text
A=lambda+2=2970346,
delta=1/(2A)=1/5940692<T4,
q0=1-lambda delta=742587/1485173.
```

For `0<=s<=delta`, `exp(-lambda s)>1-lambda s>=q0`. From (1),

```text
beta'+A beta>(845/2)q0.
```

Multiplication by `exp(As)` and integration, retaining the nonnegative
`beta(0)exp(-A delta)` term if present, gives

```text
beta(delta)>(845/2)(q0/A)(1-exp(-1/2)).
```

Since `exp(1/2)>1+1/2`,

```text
1-exp(-1/2)>1/3,
beta(delta)>209162005/8822955359716.
```

On `[delta,T4]`, (2) gives `beta'+2beta>=0`. Hence

```text
beta(T4)>=beta(delta)exp[-2(T4-delta)].
```

Using `exp(-x)>1-x` for positive `x` yields the strict rational bound

```text
beta(T4)
>77660404629864384627
 /3275903770113872717000000
>2.37065585803715e-5.                           (3)
```

B146's attached and strictly revalidated predecessor certificate gives

```text
||U0||_2^2>868276^2.
```

Multiplying this inequality by (3) proves the theorem.

## 6. Evidence and truth boundary

The certificate directly reconstructs

- the B146 predecessor digest and the three inherited quantitative fields;
- the projected Riesz vector and four spanning pairing probes;
- the 32-mode low-shell count;
- both ordered bilinear interactions of the physical witness;
- the Hermitian energy and enstrophy normalization;
- every rational comparison constant and the final positive gap; and
- a fail-closed outcome and truth ledger.

The theorem proves neither a better signed target bound nor B106 entry. It
does not prove strong or mild existence through `T4`, uniqueness, B95 entry,
continuation, global regularity, arbitrary-data regularity, or a solution of
the Clay problem.
