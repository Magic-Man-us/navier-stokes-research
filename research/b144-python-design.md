# B144 exact signed first-feedback certificate design

Date: 2026-08-30
Status: implementation contract before frozen output

## 1. Boundary and inputs

The production builder accepts two exact exponential-polynomial Fourier
fields:

```text
a(t)=sum A_(k,r,d) t^d exp(-rt),
g(t)=sum G_(k,r,d) t^d exp(-rt).
```

Tests independently reconstruct `a=H+D1` and its complete residual from the
locked B96/B116/B121 sources. The production module does not import a test
module, temporary script, sampled trajectory, or floating Fourier state.

## 2. Exact Duhamel normal form

For one row `gamma t^d exp(-rt)` at output heat rate `mu`, the builder uses
the exact primitive

```text
K_mu[gamma t^d exp(-rt)]
 =gamma exp(-rt) sum_(j=0)^d
    [(-1)^j d!/(d-j)!/(mu-r)^(j+1)] t^(d-j)
  -gamma exp(-mu t) [(-1)^d d!/(mu-r)^(d+1)]
```

when `mu!=r`, and the confluent branch

```text
gamma t^(d+1) exp(-mu t)/(d+1)
```

when `mu=r`. Equal `(mode,rate,degree)` rows are aggregated as exact Gaussian
rationals after every transformation.

## 3. Target-derived interaction closure

The reverse ancestry is frozen before evaluating coefficients. For every
center mode `p`, the only possible free-response mode is `q=k0-p`. The
builder retains that mode exactly when it occurs in the complete residual.
It evaluates the two unsymmetrized rotational rows
`C(a,y0)=P[a cross curl(y0)]` and `C(y0,a)`. Because B96 defines
`Q(x,y)=[C(x,y)+C(y,x)]/2`, their sum is exactly
`Q(a,y0)+Q(y0,a)` with no missing or duplicated factor. Raw nonzero ordered
rows are hashed before they are aggregated into the target forcing.

The certificate freezes input, ancestry, active-row, raw-interaction,
aggregated-forcing, and first-feedback row counts and digests. It also
requires the source core, its Duhamel image, the target forcing, and its
Duhamel image to be transverse. A companion replay at `-k0` must be the exact
Hermitian conjugate.

## 4. Directed endpoint enclosure

Once a Duhamel response is in exact exponential-polynomial normal form,
endpoint evaluation needs only directed enclosures of `exp(-rT)`. Every exact
rational coefficient and time power is converted outward. Six real component
intervals are aggregated before the Euclidean magnitude interval is formed.

The certificate also evaluates the original forcing rows through the B121
divided-difference formulas and requires those independent values to lie in
the transformed-response component intervals. This catches sign, confluent,
and endpoint-normal-form errors.

## 5. Strict models and fail-closed claims

All public certificate structures are frozen strict Pydantic-v2 models with
unknown fields forbidden and instance revalidation enabled. Model validators
reconstruct fixed target geometry, exact counts, hashes, endpoint ordering,
the Hermitian-pair cap, and the necessary cancellation inequalities.

The truth boundary stores false values for:

- higher linear chains enclosed;
- omitted linear tail bounded;
- nonlinear remainder bounded;
- complete B106 endpoint box proved;
- trajectory through `T4` proved;
- B95 entry proved;
- global regularity proved; and
- a Clay solution proved.

Any attempted promotion is rejected during validation.

## 6. TDD and verification

The focused test is created before the production module and must first fail
at import. It then checks the exact replay, both endpoint evaluation paths,
every fixed count and digest, interval comparisons, strict JSON round-trip,
unknown-field rejection, frozen mutation rejection, and material-ledger
forgeries. The final packet must pass focused and adjacent proof tests, Ruff,
strict mypy, both scanner deltas, and independent exact review before freeze.
