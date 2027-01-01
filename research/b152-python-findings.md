# B152 exact reachable Fock-jet findings

Date: 2026-08-30
Status: proven
Scope: exact finite core, material jets, row-zero Taylor boundary, and one selected homogeneous channel

## Frozen certificate

The executable schema is
`b152-reachable-fock-jet-boundary-v1`. Its outcome is
`exact_reachable_core_and_third_material_jet_boundary` and its mathematical
digest is

```text
18257b3fb7a9415ebb0819536a12581b38783125a36d5f398fcda9b22db5a6fc
```

The builder strictly revalidates the B151 certificate with digest

```text
ce76b7f8e9940489dc45247e238efa0bd7b4745e05efe656167495416d3b5dd4
```

and the 44-mode launch with exact-field digest

```text
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
```

## Finite core census

The depth-five Hermitian ladder contributes 22 modes and is disjoint from the
launch. The union has 66 modes, or 33 Hermitian representatives. Its sorted
support digest is

```text
247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4
```

There are 330 ordered core pairs whose sum stays in the core. Their outputs
reach all 66 core modes. The core contains 12 heat rates and its maximum heat
rate is `1254970340`. Because the full launch lies in the core, the initial
tail energy is exactly zero.

## Complete material jets

The exact replay produced:

| field | nonzero coefficients | exact-field digest | nonzero core projection | target-fiber rows |
| --- | ---: | --- | ---: | ---: |
| `Q(U0,U0)` | 622 | `3991691cd02f9234fd6488e94e2f4a80672e29b925032e2512185956f82a3c5d` | not frozen separately | 0 |
| `J1` | 658 | `4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a` | 44 | 0 |
| `J2` | 7,478 | `98c0f508a9cdbc79c964e767087a4f2c00338adb568fcb224193f9bf94174788` | 54 | 5 |
| `J3` | 58,142 | `a778a5f92569f2a2059befac3c8d561b394c5c94136ef0395e15913fdcc223eb` | 62 | 9 |

The core-projection digests are

```text
J1 450d992b5ea892f4e5af3c7604f9f7757caf3dbbacf6ed887ca64c2ad9062775
J2 40f068f2d4f4f1ec5059c269c69719ad01ccd1b8820e5f25859abac654add878
J3 ac4bb0972b8b5f1121204e23aec9408f079382aa6bfc73415c0c2ee4eeb8d873
```

Every coefficient in `Q0`, `U0`, `J1`, `J2`, and `J3` passed the exact
mean-zero, Hermitian, transverse, and invariant-Gamma checks.

## Delayed dangerous polarization

At `r_2=(-338,1690,-2)`, the complete second material jet is

```text
J2_r2=A2*(1,-5,-4394),

A2=
127903633641306322383639802736053517639680000
/35277477240236655454725727590844804569.
```

Its reduced-fraction digest is
`d241d39c479a969086f5a79d69bc5d7bbeca05ad7bef81580c8c4f99d27d18ee`.
The direction is orthogonal to both `r_2` and `b=(1690,338,0)`, so the chain
coordinate is zero through material order two.

The first nonzero chain material derivative is

```text
c2'''(0)=i*A3,

A3=
7826110290392169463701553382098920870665564280615665947244819914277535150080000
/3043975721373276798152013100210754625816411440942507841591021.
```

Its digest is
`d01c07de6f2a403fc750b911b0a37c675164a3bb9656b3d6e02425b9fec7b018`.
The bare exact term `A3*T4^3/6` has digest
`5461be175f50e553ca686c48e2009d02ddf7872b0fb94362ad48edd29a2bd805`.
No remainder enclosure is claimed for it.

## Complete row-zero residual

Direct complete target convolution and the independent chain-ODE identity
agree exactly:

```text
R0(t)=C1*t+(C2+i*B2)*t^2+O(t^3).
```

The coefficient digests are

```text
order 0 b046757b1e5c3945fd149a35aaf22851c8b21d0453f3678458a6b1ca09f776e5
C1      65ac6ba8d71ee90a3433c01509d6017aeadd5ec1f5b5168b315ecc854c8e8999
C2+iB2 8fc38d005ae585a47e75321888239d6d0051c504527d7f976dfa446b09dbf692
```

Here `C1>0`, `C2<0`, and `B2>0`. The complete degree-zero dual coefficient
`-1690*B2` is negative. This is an infinitesimal coefficient statement, not a
complete time-interval sign.

The selected `(2e,r_2)` pair contributes

```text
i*(845/1521)*A2
```

at quadratic order. It is strictly smaller than the complete `B2`; the model
and tests reject promotion of that selected block to the complete residual.

## Exact selected homogeneous resummation

Enumeration finds one unordered nonvertical launch pair summing to `k0`:

```text
alpha=(6591,2197,0),
beta=(-6929,-507,0).
```

Both have heat rate `H=48268090`. Their complete ordered direct interaction at
`k0` is zero. Adding the leaf `-2e`, the two shear-first tree digests are

```text
710ed4df7d90ae98ec7ab2003451fea790fef768e2e0369010adecdd3e63725e
d42d480d598317e9c1d78f28b8d496afa15f15b804b0c7419e3b00d8d615ee52
```

Their exact sum is `A2*(1,-5,-4394)`. The reconstructed rates are

```text
L=2970348,
delta=93565836,
2H+4=L+delta=96536184.
```

The selected degree-three Duhamel row is therefore

```text
u_r2,sel^[3](t)
=A2*exp(-L*t)
 *(1-exp(-delta*t)*(1+delta*t))/delta^2
 *(1,-5,-4394).
```

Pairing it with the degree-one `2e` row gives the selected residual amplitude
`1690*A2/1521`, with digest
`1c4323cbe162eff89d20aa106547c4e173b91066cf3fedd133c71a44a47a9f10`.
The scalar factor is positive for every `t>0`, so this selected degree-four
imaginary residual is positive and its degree-zero dual pairing is negative
for every positive time. This does not sign the complete degree-four
homogeneous sum or the complete residual.

## Verification evidence

The first TDD run collected the test and failed at the deliberate builder
`NotImplementedError`:

```text
1 failed in 0.16s
```

After implementation, the first complete focused replay was

```text
/usr/bin/time -v uv run pytest -q tests/test_b152_reachable_fock_jet_boundary.py
...... [100%]
6 passed in 53.13s
elapsed 53.43s
maximum resident set size 424424 KB
```

Focused static gates were also green:

```text
uv run ruff check \
  src/ns_persistence/certification/reachable_fock_jet_boundary.py \
  tests/test_b152_reachable_fock_jet_boundary.py

uv run mypy \
  src/ns_persistence/certification/reachable_fock_jet_boundary.py \
  tests/test_b152_reachable_fock_jet_boundary.py
```

The floating scout was useful only for choosing the next exact target. None
of its values appears in the certificate payload, mathematical digest, or
truth flags.

## Remaining gate

B152 does not prove the action bound, rational 66-mode tube, zero-start tail
envelope, complete interval residual sign, signed finite residual integral,
endpoint target bound, B106/B95 entry, strong or mild lifespan, uniqueness,
continuation, global regularity, arbitrary-data regularity, or a Clay result.
The next mathematical task is a directed reachable tube plus tail envelope,
not another interpretation of the exact Taylor signs.
