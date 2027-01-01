# B141 endpoint restart review

Date: 2026-08-29
Verdict: GO from exact-replay, functional, and hostile reviewers

## 1. Reviewed bytes

All three reviewers examined identical files:

```text
937c46d1e142e40dff37fe42ee61ea86e6f72c9b2fb088335aa9a6a75a216f46  proof
10d2c52e3276713f30daceed0848bf38cb66f56c24758b6e5c6fe47dedd8cd13  implementation
9c0c111781915aa5929641b5aa21217a306af922923cce9bace717ad9f807420  test
```

The exact restart scalar digest is

```text
39cc8fd8eccde9109d2f455e7ff0e2f127a465ea078b91e1400cefcfcb532c24,
```

and the 314,829-byte mathematical ledger has digest

```text
d4f98925278e8559764a4cc59b7032894dc3c51aa3485f52c635a323ff9979b0.
```

No reviewer edited the repository.

## 2. Independent exact replay

Without importing B141, the exact reviewer reconstructed the nested B140
endpoint upper and all 12 restart scalars. It matched

```text
M=2231502,
delta=1/79673618816064,
T+delta
 =13850153234011/12449002940010000000000000,
smoothing square upper=1/108128482678944,
nonlinear gain square upper=14/19,
gain square ceiling=49/64,
gain ceiling=7/8,
ball radius=4463004,
self-map upper=16736265/4.
```

The exact gain-square, self-map, and contraction margins are respectively
`35/1216`, `1115751/4`, and `1/8`. Independent canonical serialization matched
both frozen digests and the 314,829-byte length.

Hostile scalar mutations changed the digest or failed validation when they
omitted the endpoint correction radius, doubled the duration, omitted the
horizon extension, halved the smoothing bound, lost the `4M` Lipschitz factor,
confused gain with gain square, halved the ball, or halved the self-map.

## 3. Functional review

The functional reviewer found no theorem-level gap or proof/code mismatch. It
confirmed:

- `C([0,delta];W)` is complete, heat evolution is strongly continuous in the
  weighted `l1` norm, `Q:W x W->W_-1` is continuously bilinear, and the B138
  heat-Duhamel operator maps `C W_-1` continuously into zero-trace `C W`;
- the full difference coefficient is `4M`, and
  `L^2=2/e<14/19<49/64` strictly proves `L<7/8`;
- the strict endpoint premise yields the strict `15M/8` self-map and the
  `7/8` contraction;
- heat, Leray-projected bilinearity, iteration, and limits preserve mean zero,
  Hermitian reality, and transversality;
- short weakly singular Volterra subintervals give uniqueness among every
  finite-norm `C_delta W` mild solution, not only inside the fixed-point ball;
- semigroup splitting transports the old Duhamel history and glues it to the
  restarted integral as one original-data mild solution; and
- smaller exponential weights give the analytic-semigroup bootstrap, while
  the two one-sided equations match at the smooth join.

The executable certifies the B140 instance; the arbitrary-`M` restart theorem
is proved analytically. The reviewer found that separation appropriate.

## 4. Hostile review

The hostile reviewer reported no high-, medium-, or low-severity finding. It
rejected:

- an insufficient endpoint ceiling;
- a wrong factor `16` in the duration;
- replacing the required `4M` by `2M`;
- reversing the lower bound on `e`;
- weakening the strict gain-square comparison;
- omitting the heat-evolved datum from the self-map;
- forging the contraction or joined duration; and
- tampering with the nested B140 payload.

It separately confirmed that arbitrary `v in W` has all spatial Sobolev
regularity through smaller weights, so the general theorem's analyticity and
smoothness language is valid.

## 5. Verification and truth boundary

Root and reviewer verification established:

```text
B141 focused tests:                              4 passed
B125/B133/B134/B137/B138/B139/B140/B141 chain: 61 passed
Ruff:                                            passed
Ruff formatting on owned Python paths:          passed
strict mypy on owned Python paths:               passed
```

The adjacent root run completed in 32.82 seconds with 368,204 KiB maximum RSS
and zero swap. B141 is a valid reusable endpoint restart theorem and extends
the exact B56 solution to the displayed new endpoint. The safe doubling
recurrence gives a finite geometric sum of guaranteed steps, so B141 does not
certify its limiting endpoint, global continuation, arbitrary-data
regularity, singularity exclusion, or the Clay Millennium solution.
