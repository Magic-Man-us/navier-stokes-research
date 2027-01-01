# B242 Python design

## Architecture

B242 is a strict Pydantic certificate layered on:

- B227 exact rational transcendental enclosures;
- B234's exact formula and sealed binary64 profile arrays;
- B239's analytic strip majorants;
- B241's sealed maximum support and report identity.

The fixed-point interval layer uses signed integer pairs at scale `10^30`.
Complex intervals are pairs of real intervals. Directed multiplication takes
all four endpoint products; division constructs an outward positive
reciprocal; the FFT divides every radix-two butterfly by two. A cached
canonical construction avoids inconsistent duplicate evaluations without
weakening replay.

The Pydantic payload reconstructs every per-profile induced bound, dependency
digest, convolution geometry identity, exact-tail digest, component sum,
strict cap, and outer payload digest. Runtime source bytes for B227, B234,
B239, and the sealed B241 report must match.

## Exact large-fraction packaging

The exact heat and cyclic-alias fractions exceed Python's default 4,300-digit
integer-to-decimal limit. Persisting their raw numerators produced an artifact
that could be written but not parsed by strict Pydantic JSON. The final schema
stores rational outward display bounds and hashes each exact fraction in a
length-delimited sign-and-magnitude binary encoding. Validators recompute the
exact fraction, verify its digest, and prove it lies below the stored bound.

## Test contract

- byte-for-byte persisted artifact replay;
- frozen profile, interval-array, payload, and report digests;
- independent constant-input normalized FFT sentinel;
- exact signed Nyquist representatives and convolution geometry;
- exact heat, alias, and diffusion recomputation below outward bounds;
- independent finite-geometric closed-form reconstruction;
- dependency and exact-bound co-tampering rejection;
- explicit truth-boundary exclusions for binary candidate action, full
  analytic residual, limit, kernel, PDE, and Clay claims.
