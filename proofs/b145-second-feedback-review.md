# B145 corrected exact second-feedback review

Date: 2026-08-30
Verdict: GO for the finite depth-two signed certificate; NO-GO for any full-response, endpoint, global-regularity, or Clay promotion

## Review result

The corrected B145 packet proves the exact finite statement it claims. For
the frozen B96/B116 center and defect, the independently reconstructed signed
targets give

```text
|y2_k0(T4)|
 in [1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827349424,
     1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827382084],

|(y0+y1+y2)_k0(T4)|
 in [1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085761667,
     1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085794327].
```

The mathematical payload digest is
`00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1`.
The immutable exact suite passed all 7 tests in 381.42 seconds with
1,618,136 KiB maximum resident set size and zero swap.

## Defects found and disposition

The first apparent B145 seal is withdrawn. Hostile replay found that the
positive and normalized-negative signed component intervals were disjoint.
The cause was ordinary unary negation on a `Decimal`: it applied the ambient
28-digit context to a 90-digit endpoint. Replacing it with `copy_negate()`
restored exact digit preservation.

That investigation found a second inherited defect. B121 and B144 used
`abs(Decimal)` before directed squaring, again reducing 90-digit endpoints to
the ambient context. Their corrected paths use `copy_abs()`, and exponential
arguments in the affected path are formed by an explicit 90-digit context.
The repairs changed magnitude intervals and mathematical digests but not
exact symbolic ledgers, component-interval digests, or the scientific
conclusions. The original B121 and B144 reviews now carry superseded-byte
banners.

The correction chain was stabilized in dependency order:

```text
B121 digest e8aeef5d025a9ab98b964f8e47fcfd0c0ea4a6e47e42b86de7e6de1805797a70
B144 digest 51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8
B145 digest 00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1
```

## Mathematical review

Direct substitution gives

```text
w=y0+Lw+N(w),
y0=Kg,
y1=Ly0,
y2=Ly1.
```

Two finite substitutions give, without assuming convergence of a Neumann
series,

```text
w-y0-y1-y2=L^3w+(I+L+L^2)N(w).
```

The signs, factor-of-two normalization, Duhamel recurrence, and cap
subtraction are consistent with the repository's rotational convention. If
the B106 endpoint gate held, the reverse triangle inequality would require
the omitted aggregate response to cancel more than
`1145512.18971040524395068684682528631767339233044199579546057011033376901638283775085761667`
at the selected coefficient. This is conditional and is not asserted as an
actual remainder lower bound.

## Independent replay and completeness

The implementation derives separate positive and negative target ancestry.
It retains all 658 intermediate work ledgers per sign, requires their
normalized canonical payloads to be byte-identical, and reconstructs exact
Hermitian conjugacy for the source core, free core, outer source, second
response, combined forcing, and combined response. Signed component overlap
and magnitude overlap are hard validators. On the corrected path, the
positive and normalized-negative magnitude intervals are exactly equal.

The certificate also requires exact dictionary equality between Duhamel of
the combined forcing and `y0+y1+y2`, transversality of every retained field,
and separate 150-digit direct-kernel inclusion for each sign. Worker count is
strict execution configuration and is absent from the mathematical payload.

## Verification and stable bytes

The corrected B121 suite passed 22 tests, B144 passed 5 tests, and the
B95/B106/B116/B121/B122/B125/B143/B144 adjacent chain passed 120 tests in
236.46 seconds. Repository-wide Ruff lint and strict mypy passed. The owned
five-file format check passed; the repository-wide format check retains an
unrelated 40-file baseline. Both deterministic scanners parsed all 197 Python
files without error and retained the existing 415 general and 159 Pydantic
review sites.

```text
b1afbc073e8fe18189598fc83cd158ad089dde7d6a594852a6dcfea49b70b3ff  proof
ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3  implementation
2cbb84b9df47a28384ea460ee64bd91075988b56ce2f34722e23af9ea13707f5  test
53b38890ae24f75998a8a52077bb320c6e0b35b50387aabff68ee59f9ff39087  Python findings
f56386a84afbb6fd810eabfb3633593992c786ced3bdafb6787b3cd603f69ad3  Python design
82ef6e288e9ffd153ddfc041db1e48506dd16d6534113156b05bfa40e1807715  project manifest
```

The replay recipe is fail-closed but not hermetic. The manifest pins direct
dependencies and the audited Python/package versions are documented, while
the workspace's `uv.lock` is pre-existing and untracked. A hermetic release
would need to track and source-lock that lockfile and use `uv run --locked`.

## Truth boundary

B145 proves no bound for `L^3w`, no bound for `(I+L+L^2)N(w)`, no complete
B106 endpoint box, no existence through `T4`, no B95 entry, no continuation
theorem, no arbitrary-data theorem, no global regularity, and no solution of
the Navier--Stokes Millennium problem. The next theorem obligation is a
rigorous finite allowance for every omitted linear and nonlinear response.
