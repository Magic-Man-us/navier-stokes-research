# B212 run artifacts

These JSON files are deterministic numerical-reconnaissance artifacts. They
do not certify an infinite-dimensional inequality.

| artifact | content | SHA-256 |
|---|---|---|
| `b212-pilot.json` | `H1`, 105-block rectangular scan through `N=128` | `5e7d5de2154a386bd6c037efba39cb74f5400d4d359af6b012a6902d6a09359f` |
| `b212-h2-pilot.json` | `H2`, same 105-block rectangular scan | `57bbe670ce789ea14690136a663c1e8388a1c28e918a1791744c0db96fc85485` |
| `b212-h1-targeted.json` | `H1`, `(xi,eta)=(1,0)` through `N=512`, physical replay and scaling fits | `7140602042fd613458396369d1bfe98dcc1895401f2878cb4dd5202d335a29a9` |
| `b212-h2-targeted.json` | `H2`, `(xi,eta)=(1,0)` through `N=512`, physical replay and scaling fits | `1f2a718bece909b7477dc459e1d9524ec229d92e4fc8a20f32b3c550356c2b02` |

The hashes describe the artifacts before this README was written. Re-run the
commands in `research/b212-compensated-stress-inequality-scout.md`, then use
`sha256sum` to audit exact regeneration.

## Observed generation times

On the 32-core audit host, with no competing dense solver:

| command group | thread configuration | observed wall time |
|---|---|---:|
| `b212-pilot.json` plus `b212-h2-pilot.json` | BLAS 1, Python workers 16 | 34.8 s |
| `b212-h1-targeted.json` | BLAS 16, sequential block ladder | 49.7 s |
| `b212-h2-targeted.json` | BLAS 16, sequential block ladder | 50.2 s |
| focused pytest after artifact-replay restructuring | BLAS capped to 1 in test module | 0.31 s |

The exact commands are in the research record. Running the 16-worker
rectangular replay without capping BLAS oversubscribes the host and is not a
valid runtime comparison.
