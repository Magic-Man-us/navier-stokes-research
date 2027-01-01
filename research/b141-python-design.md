# B141 endpoint restart certificate design

Date: 2026-08-29
Status: implementation contract before frozen output

## 1. Dependency boundary

The B141 instance nests the strict B140 certificate and freezes its
mathematical digest. Tests lock the B140 proof, three-review record,
implementation, and focused test bytes.

## 2. Exact restart ledger

The ledger reconstructs:

- B140 endpoint `T` and exact norm upper `center_upper+radius`;
- integer cap `M=2231502`;
- `delta=1/(16M^2)` and exact extended endpoint;
- the heat-Duhamel squared upper `14 delta/19`;
- nonlinear gain squared `14/19` and strict gain ceiling `7/8`;
- ball radius `2M`, self-map cap `15M/8`, and contraction cap `7/8`; and
- a canonical digest over the new exact restart fields.

Every quantity is rebuilt in a strict frozen Pydantic model. The certificate
does not serialize an approximate square root.

## 3. Proof obligations

The written theorem must prove the general fixed-point statement before the
B140 instance. It must also prove strong heat continuity, structural closure,
all-`C_delta W` uniqueness, Duhamel gluing across the endpoint, and classical
smoothness through the join.

## 4. Fail-closed tests

Tests first fail because the production module is absent. After implementation
they must cover exact endpoint and duration arithmetic, every gain and radius
gate, strict JSON round-trip, B140 source locks, and rejection of forged B140
digest, endpoint, norm cap, duration, gain, ball, or extended horizon.

Three independent exact-byte GO reviews are required before B141 is called a
certified restart theorem.
