# B190 research record: centered product envelope

## Question

B189 uses the centered Laplacian identity to exclude the narrow B187
portal. B190 asks what the same identity says after optimizing the
dissipation scale at an arbitrary smooth state and coupling the result to
the exact kinetic-energy budget.

## Design and evidence boundary

The owned boundary is an immutable Pydantic v2 certificate plus a hashed
summary. All arithmetic constants that can be represented rationally are
reconstructed with `Fraction`. The calculus theorem is written explicitly
in the proof and encoded as literal identities with independently tested
rational special points.

B190 does not depend on the unsealed B189 work. It verifies the sealed B187
summary and certificate only for the B182 portal corollary. The centered
Agmon input is attributed to Lu and Doering, DOI
`10.1512/iumj.2008.57.3716`, Appendix A.7 and A.14. Those primary-source
bytes are not packaged or hashed, and the certificate says so.

The unavailable workspace-manager Pydantic discipline path named by the
outer instructions was checked and did not exist in this checkout. The
repository's Pydantic 2.12.5 configuration, neighboring B187 certificate,
and the complete Python-engineer Pydantic references were used instead.

## Exact pivot

With

```text
p=EH/nu^4,
delta=16pi^4/(81p),
q=[D/(2E)]/[81(E/nu^2)^2/(16pi^4)],
```

the statewise centered estimate reduces exactly to

```text
theta<=4q^(1/4)sqrt(q-delta)-3q.
```

The unique maximum is parameterized by `0<y<1`:

```text
delta=(y+2)^4(1-y)/(81y^2),
M=(y+2)^3(3y-2)/(27y^2),
p/pi^4=16y^2/[(y+2)^4(1-y)].
```

This gives two distinct thresholds:

- `p<=27pi^4/64`: enstrophy cannot increase;
- `p<pi^4`: the product is driven into the no-growth region in finite
  kinetic clock, yielding global smooth continuation.

The strict `pi^4` threshold is the strongest result from this scalar
envelope. Equality is left open.

## Falsifiable gates

The focused tests must independently check:

1. the sealed B187 tag, mathematical digest, dependency bytes, and portal
   constants;
2. the special point `y=2/3`, giving `delta=1024/2187`, `M=0`, and
   `p/pi^4=27/64`;
3. the sign polynomial `y^2+4y-4` and the exact radical cancellation at
   `y0=2(sqrt(2)-1)`, giving `p=pi^4` and `M=16/27`;
4. the exact B187 portal margin
   `17370463909/1800000000`;
5. rejection of independently re-signed mathematical forgeries;
6. artifact hash, path, scope, and truth-boundary mutations; and
7. byte-identical in-process and fresh-module rebuilds.

## High-product no-go

The result is not an unrestricted continuation mechanism. As `p` grows,
the optimized centered envelope tends to the original value one and the
optimizing dissipation ratio tends to infinite concentration. The scalar
direct-`p` comparison coefficient becomes positive above `p=pi^4` and
grows like `gamma p`. This shows exactly where that scalar mechanism's new
information ends; it is not a no-go for every possible use of the centered
identity.

No high-product NSE saturator, trajectory, singularity, unrestricted
regularity theorem, or Clay result is claimed.
