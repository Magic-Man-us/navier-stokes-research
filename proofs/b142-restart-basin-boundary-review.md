# B142 restart and basin boundary review

Date: 2026-08-29
Verdict: GO from exact-replay, functional, and hostile reviewers

## 1. Reviewed bytes

All three final reviewers examined identical files:

```text
66e227854ec9f1e68e723b7863c347f8863bd0cdcc327977a7bd46a4bc50726a  proof
9da5565075440bdffad6adea8b9a717d6889ee6a4a6bc9589b8509b480f62807  implementation
08e21f259ba6ae16e60f6006f8e3d325a2fa569672017cfa126e7fd2f9bb0aba  test
```

The 668-byte selected-mode oracle, including its final line feed, has digest

```text
eff6027e158a0b72dcab71a611c6ed43e4db8515dcd04552c4afef0b039f4b3f.
```

The 316,636-byte compact mathematical ledger has digest

```text
4866daf664d79976132b3fa0faae0318fab836711a5ed9cdfdd26d295ad90a01.
```

No reviewer edited the repository.

## 2. Review-driven theorem repairs

The first submitted proof treated every adaptive gain on B141's fixed `2M`
ball. Functional and hostile review identified arbitrary ball radii as a real
scope gap. The final proof now treats every scalar ball `aM`: with
`s=Aa^2M`, strict contraction and self-mapping require

```text
a>=1+s,                a>2s.
```

The hostile reviewer then caught the equality case in the first condition.
Because the datum cap is strict, `a=1+s` is admissible. Replacing `>` by
`>=` and the corresponding intermediate comparison by `<=` repairs the
quantifier without weakening the final strict `e/16` estimate.

Functional review also requested an explicit justification for strictness
after the infinite sum. The final proof records that the first positive step
already contributes a fixed positive deficit from `e/16`; all remaining
steps may be bounded non-strictly and cannot erase it.

## 3. Independent exact replay

Without importing B142, exact replay reconstructed the complete selected-mode
payload and the enlarged nested JSON ledger. It matched both byte lengths and
digests. The decisive selected-mode arithmetic was

```text
|k|^2                                      48268090
B140 heat exponent                        53094899/1000000000000
B140 higher-tree upper                    88646
B140 selected lower                       55739687232997627/165000000000
B141 heat exponent                        142805/235720765728
B141 nonlinear increment upper            130275/88
B141 selected lower                       13081415315929362377020803721
                                             /38893926345120000000000
```

The B140 and B141 lower bounds exceed `337000` and `335000`, respectively.
Both therefore exceed B95's necessary `R<23` condition by more than four
orders of magnitude.

The two telescoping instances also matched exactly:

```text
fixed 2M total upper
 =29/1274777901057024,

arbitrary-ball total upper
 =29/849851934038016,

arbitrary-ball horizon upper
 =4706235973837/4149667646670000000000000.
```

## 4. Functional review

The functional reviewer checked the full arbitrary-radius derivation. For a
ball `aM`, the scalar estimates give self-map cap `(1+s)M`, contraction
`2s/a`, and step `(e/2)(s^2/a^4)M^-2`. The inverse-square cap drop is correct,
and the regimes `0<s<=1` and `s>=1` are exhaustive. Ball invariance controls
the first regime by `e/16`; contraction controls the second more sharply by
`e/24`. Telescoping and `e<87/32` give the certified rational total.

The reviewer independently confirmed the B95 necessary condition, B140
coefficient extraction, B141 heat transport, complete nonlinear Duhamel
upper, selected-mode membership in `R`, proof/code agreement, and the stated
truth boundary.

## 5. Hostile review

After producing the equality repair, the hostile reviewer found no remaining
severity-ranked defect. It attempted to improve the universal constant to
`e/24` and supplied the counterexample `s=1/2,a=3/2`, whose normalized ratio
is `2/45>1/24`; the retained `e/16` constant is safely outward.

Seventeen mutation families were rejected. They covered the mode, frequency,
heat factor, tree and correction budgets, restart duration, nonlinear
increment, B95 threshold, fixed-ball ratio, arbitrary-ball coefficient, both
total-time bounds, and the nested certificate payload.

## 6. Verification and truth boundary

Root verification established:

```text
B142 focused tests:                              5 passed
B125/B133/B134/B137/B138/B139/B140/B141/B142: 66 passed
Adjacent wall time:                              41.59 seconds
Adjacent maximum RSS:                            370012 KiB
Adjacent swap:                                   0
Repository-wide Ruff:                            passed
Ruff formatting on owned Python paths:           passed
Strict mypy:                                     passed on 191 source files
Python scanner:                                  191/191 parsed, 415 baseline review sites
Pydantic scanner:                                191/191 parsed, 159 baseline review sites
Owned scanner findings:                          0
```

B142 rules out every adaptive restart that propagates only the current scalar
weighted-Wiener self-map cap, including arbitrary ball radii. It proves that
the B140 and B141 endpoints are outside B95. It does not rule out sharper
endpoint estimates, mode-resolved or dissipative restarts, stronger
function-space estimates, later B95 entry, finite-time blowup, or global
regularity. It does not solve the Clay Millennium problem.
