# B251 fixed-response completion and exact source cross

B251 removes the 153 by 153 inverse from the current promotion gate.  For any
frozen response `X`, completing the positive normal-energy square gives the
rigorous 8 by 8 lower matrix

```text
L_X = beta[D_P+C^*X+X^*C
           -beta^2 Y^*D_QY
           -(A_qY)^*D_Q^-1(A_qY)],
Y=UX,
L_X <= Herm(F).
```

`b251-response.npy` is the frozen 153 by 8 exact Gaussian-dyadic response.
`b251-report.json` binds it to the complete exact binary-head source cross,
the completion theorem, the corrected B249 first moment, all direct source
dependencies, the explicitly nondirected action pilot, and the negative truth
boundary.

Rebuild the report:

```bash
.venv/bin/python -m \
  ns_persistence.certification.b251_fixed_response_completion \
  research/runs/b251-fixed-response-completion/b251-report.json
```

Run the focused gates:

```bash
.venv/bin/pytest -q tests/test_b251_fixed_response_completion.py
.venv/bin/ruff check \
  src/ns_persistence/certification/b251_fixed_response_completion.py \
  tests/test_b251_fixed_response_completion.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/b251_fixed_response_completion.py \
  tests/test_b251_fixed_response_completion.py
.venv/bin/mypy --strict \
  src/ns_persistence/certification/b251_fixed_response_completion.py \
  tests/test_b251_fixed_response_completion.py
```

Canonical identities:

```text
proof
6b257ac55cc25a626180d19f60f520dd5e1fb1d38ca8378e24439380aa1e36e7

source
2a8342fc1dc7ba4cdf98c3655d6562544c9b4a5bc2aa8b70f47aaa74b601d9b1

test
a087b6a1c87ea7ad0c1798cd1f3efe9f759da06f31821331554aa66292cd87ea

response file
0896af337bd5b1251b9f9f6b7394673414a95fccf21a097f7237345dd5d82118

response raw C-order bytes
af7efa26648f357edce8ccbac96d2962fd9ef971d1807b1d0b9322b1eff20abc

fixed profile integers
b5a21311355095064261d7d7d7beb61870456d25d7c7c45d89efb25d931f08bd

exact source cross
398c6229079a697809788985421c78d79bc97dde33185499b0c4264fb2723fe1

exact linear completion
05c9eb00c4c3fced73dd603e0a70783e3edad194e711a48eb9e6343d8c9bb048

payload
1c3aecd5b47a03a5f490e04541bde862040ba0304bb6712841b4e7546ce9bbac

report
3472e1fb96c11cd29d38da61df35cedefd66d9e408d209e9eddf7bba78c98150
```

The focused gate passes 15 tests in 22.96 seconds (`23.18` wall), with 518,852
KiB peak RSS and zero swaps.  The adjacent B249--B251 gate passes all 35 tests
in 58.47 seconds (`58.70` wall), with 8,948,920 KiB peak RSS and zero swaps.
The full B233--B251 chain passes all 184 tests in 269.00 seconds (`4:29.56`
wall), averages 1,420% CPU, reaches 19,548,612 KiB peak RSS, and uses zero
swaps.  Ruff and formatting pass, strict mypy reports no issues in 365 source
files, report replay is byte-identical, and `git diff --check` is clean.  Two
independent hostile reviews returned GO; one independently rebuilt the full
source cross by archive rows and reproduced every census and canonical hash.

The 80-bit action calculation is a pilot, not proof evidence.  B251 does not
direct the finite action Gram or analytic-profile bridge, prove the final lower
matrix positive, decide the adjoint kernel, construct a stationary root,
control a trajectory, prove Navier--Stokes regularity, or solve the Clay
problem.  B252 must prove the quantitative preconditioned endpoint condition
`lambda_min(L_X)>=g_B/u_P>=1e-10` with explicit interval arithmetic.
