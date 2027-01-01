# B145 exact second-feedback findings

Date: 2026-08-30
Status: corrected certificate verified for sealing

## Owned boundary

B145 owns the exact second signed nonautonomous Volterra feedback at the B121
critical mode and the finite algebraic identity for the aggregate omitted
response after that prefix. It does not own a bound for that omitted response,
a nonlinear radius, a B106 endpoint classification, or existence through
`T4`.

## Exact recurrence

With the B144 sign convention, define

```text
Lz=K[C(a,z)+C(z,a)],
N(w)=KQ(w,w),
y0=K g,
y1=L y0,
y2=L y1.
```

No frozen-in-time operator is substituted. Every center coefficient keeps its
exact exponential-polynomial time dependence and every heat edge uses the
full confluent Duhamel transform.

## Depth-two reverse reach

Every path to `k0` is uniquely parameterized by two complete center modes:

```text
q1=k0-p2,
q0=q1-p1=k0-p2-p1.
```

Both `p1` and `p2` range over all 658 center modes before intersection with
the complete B116 source. Exact replay gives:

| object | count | SHA-256 |
| --- | ---: | --- |
| `q1` modes | 658 | `7fe1d82ebe5a22d272925f128e85ddcc44cf205389f5bc2103673035875a014f` |
| source ancestors | 14,074 | `7415958bd0ef0e2e54a1272cd3d8bfeed96cf93d57d20afcae49eb7afe553b35` |
| source rows | 96,419 | `4af2a581641189c7dd0e96d69df81fa8269b7f18f8669f20eace9cc878e6060c` |
| free-response rows | 143,885 | `64c50e1e195f136f3553273da61162c247f5d6cddd8f9133880720c6bc6766ae` |
| inner nonzero ordered interactions | 4,277,984 | exact count |
| outer nonzero ordered interactions | 1,221,949 | exact count |
| aggregated outer source | 30,923 | `dd1d69683aabab142fa6d10ed7711b5a6dd27753950c84dad79f245dfa3c1eb4` |
| exact `y2` response | 37,000 | `dc4fcc1aa0124921290f2fd54d866c2f2e7d0bf4c938f147ffe783f21d2e4652` |

The 658-row intermediate ledger has 171,438 canonical JSON bytes and digest
`1cf8ecaf1df4afed9fbdac027b6c32f8a4936c72d86dc6b1dcd72671d22486e8`.

## Directed endpoint result

The corrected full signed replay gives

```text
|y2_k0(T4)|
 in [1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827349424,
     1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827382084],

|(y0+y1+y2)_k0(T4)|
 in [1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085761667,
     1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085794327].
```

The first attempted seal is withdrawn. Unary `Decimal` negation and
`abs(Decimal)` both applied the ambient 28-digit context to 90-digit directed
endpoints. The repaired path uses `copy_negate()` and `copy_abs()`. Its
independently computed positive and normalized-negative magnitude intervals
are exactly equal; component intervals and exact symbolic field digests are
unchanged.

The second layer is more than 400 times larger than the first feedback. It
does not provide early signed cancellation. That fact alone does not imply
divergence of the Volterra series and does not exclude later cancellation.

## Finite omitted-response identity

The exact mild equation is

```text
w=y0+Lw+N(w).
```

Two finite substitutions, with no Neumann convergence assumption, give

```text
h2:=w-y0-y1-y2
   =L^3w+(I+L+L^2)N(w).
```

If a solution exists through `T4` and satisfies B106 `R(w(T4))<213/50`, then
Hermitian symmetry requires `|w_k0|<213/100`. The reverse triangle inequality
therefore requires

```text
|h2_k0(T4)|
 >1145512.18971040524395068684682528631767339233044199579546057011033376901638283775085761667.
```

This is conditional necessary cancellation by the aggregate omitted response.
It is not an unconditional lower bound, analytic Fourier-tail bound, or
contradiction.

## Temporary-artifact defects repaired permanently

Independent review found no mathematical defect but rejected the temporary
script as proof evidence until four issues are fixed:

1. It imports a mutable `/tmp` helper without a source lock.
2. It checks transversality but does not replay `-k0` to executable-check
   Hermitian conjugacy at depth two.
3. It direct-checks `y2` but not the combined `y0+y1+y2` prefix.
4. It includes hardware worker count in the mathematical digest and labels
   parent-process RSS too broadly.

The permanent builder now validates the complete inputs through the public
sealed B144 builder, replays both target signs from separately derived
substrates, retains all 1,316 intermediate work ledgers, directly evaluates
both signed combined forcings, and excludes execution metadata from the
mathematical payload. Exact coefficient fields, rather than independently
rounded interval bytes, own the Hermitian proof. Each sign separately passes
its 150-digit direct-kernel inclusion check.

The permanent mathematical payload digest is
`00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1`.

## Resource boundary

The positive-target temporary run used 16 forked workers, completed in about
2 minutes 20 seconds, and reported about 960 MiB parent-process maximum RSS
with zero swap. That is not pool-total memory.

The final immutable two-sign certificate used 32 forked workers and passed all
7 focused tests in 381.42 seconds. `/usr/bin/time -v` reported 1,618,136 KiB
maximum resident set size for the test process and zero swap. The corrected
B121 suite passed 22 tests, B144 passed 5 tests, and the adjacent
B95/B106/B116/B121/B122/B125/B143/B144 chain passed 120 tests in 236.46
seconds. Repository-wide Ruff lint and strict mypy passed. The owned five-file
format check passed; the repository-wide format check retains a pre-existing
40-file baseline outside B145's owned paths. Both deterministic scanners
parsed all 197 Python files without error and retained the existing 415
general and 159 Pydantic review sites; neither scanner reported a new B145
parse failure or owned-path defect.

A separate frozen-launch audit found 71,878 modes after two applications of
the launch operator. A dense interval inverse on 143,756 real degrees of
freedom would have more than 20.6 billion scalar entries: over 330 GiB even at
16 bytes each. The successor must use a small signed core and matrix-free
analytic complement.

## Truth boundary

B145 is a finite-prefix theorem. It proves no bound on `L^3w`, no bound on
`(I+L+L^2)N(w)`, no full linear inverse, no B106 endpoint failure, no
trajectory through `T4`, no B95 entry, no continuation theorem, no global
regularity, and no Clay solution.
