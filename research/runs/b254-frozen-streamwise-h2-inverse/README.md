# B254 frozen streamwise H2 inverse run

## Result

The exact production report certifies

```text
||D_Q^-1/2 K_bin|| <= 0.00015430355511051753...
c_+                    <= 0.00015430355861949097... < 1/4000
q_+                    <= 0.0395414020622155...     < 1/25
||P_beta^-1||_(L2->H2)<= 9.483868568882066e24...   < 1e25
```

Here `||u||_H2 := ||(I-Delta)u||_2`. All acceptance comparisons are exact
rational inequalities; the displayed decimals are diagnostics.

The weighted retained Gram is accumulated with B242 cyclic vertical wrap and
the retained output spectral gap. It reconstructs B253a's unweighted Gram
before inserting `D_Q^-1`. Its canonical SHA-256 is
`1e16927be360c84b4a5eabc38587331ee65aba8411f17f9d9ffade24c5348a96`.

The vector-field bound uses the square-root-free dyadic head through vertical
frequency 768 plus B252's separately persisted sample, heat, alias, and true
tail moments. Its exact rational SHA-256 is
`69e9e0771d6e5cb55488a86558ef896add80a94e006abf68ee644fa7dcba319d`.

## Replay

From the repository root:

```bash
uv run python -m ns_persistence.certification.b254_frozen_streamwise_h2_inverse
/usr/bin/time -v uv run pytest -q tests/test_b254_frozen_streamwise_h2_inverse.py
uv run ruff check src/ns_persistence/certification/b254_frozen_streamwise_h2_inverse.py tests/test_b254_frozen_streamwise_h2_inverse.py
uv run mypy --strict src/ns_persistence/certification/b254_frozen_streamwise_h2_inverse.py
```

The final focused mutation suite passed 16 tests in 34.87 seconds (`35.34`
seconds wall under `/usr/bin/time`), with 248,204 KiB peak RSS and zero swaps.

## Frozen identities

```text
plan     39c739e029639dfb4cf4b9fc61930fa353542487f309fa579a5ddc4148c92bcb
proof    900781739778af98566fce08ccd8c0c813e220d0b84b448eb35fea9b5e3889c8
source   c6fc91a1adf3719f08425f22569fcd2667afa308b8b568b0564cead071c81994
test     14bf8025541140aaa16b58a7c160d0e4319193ef5e40fc5b9a9365897ca03f39
Gram     1e16927be360c84b4a5eabc38587331ee65aba8411f17f9d9ffade24c5348a96
payload  771048e00482886226ccc538d2157f568fb2a526fe8b623ed7f9378a48956a46
report   89e8921227ee3ed64e9ddf4a4a882b2f038e2eda5de684e5917f8bebbbf5f48e
```

The first hostile proof review rejected an adjoint-sign typo: the draft wrote
`-i` for the coefficient of `K=Q A_q P`, while the implementation correctly
used `+i`. The global sign cancels from the weighted Gram, so no numeric bound
changed. The proof and its full hash chain above were regenerated before the
checkpoint was accepted.

Two independent final rereviews returned GO on the corrected proof-bound
bytes. One independently reconstructed the weighted Gram geometry; the other
reconstructed the coefficient bridge and every `C2` component from report
primitives.

## Scope

B254 proves a universal `L2 -> H2` inverse estimate for the single frozen
streamwise scalar operator. It does not freeze a source, compute or enclose a
particular response, solve the other stationary equations, construct a
stationary root, control a Navier--Stokes trajectory, prove global regularity,
solve the Clay problem, or assert literature novelty. The next falsifiable
gate is a source-bound dyadic response enclosure with a complete residual.
