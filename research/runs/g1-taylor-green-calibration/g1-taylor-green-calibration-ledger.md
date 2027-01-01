# G1 comparison ledger

`E0` is initial enstrophy. G1 has no optimizer, so optimizer and iterations are `n/a`.

| run_id | rung | E0 | T | nu | N | dt | dealias | optimizer | iters | wall | E(T)/E0^1.5 | status |
|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---|
| g1-tg-n128-h | G1 | 93.018830040899445 | 8 | 0.01 | 128 | 0.0025000000000000001 | strict_componentwise_one_third | n/a | n/a | 18029.986189416144 | 0.12038134841935359 | passed |
| g1-tg-n64-h | G1 | 93.018830040899445 | 8 | 0.01 | 64 | 0.0025000000000000001 | strict_componentwise_one_third | n/a | n/a | 3627.3254461642355 | 0.12037885641171241 | passed |
| g1-tg-n64-h2 | G1 | 93.018830040899445 | 8 | 0.01 | 64 | 0.00125 | strict_componentwise_one_third | n/a | n/a | 6259.5735209258273 | 0.12037885641170967 | passed |
| g1-tg-n64-h4 | G1 | 93.018830040899445 | 8 | 0.01 | 64 | 0.00062500000000000001 | strict_componentwise_one_third | n/a | n/a | 11533.006019070279 | 0.12037885641160266 | passed |
| g1-inviscid-h | G1 | 1.2506526538841636 | 0.20000000000000001 | 0 | 24 | 0.01 | strict_componentwise_one_third | n/a | n/a | 0.51612033694982529 | 0.89580382275393278 | passed |
| g1-inviscid-h2 | G1 | 1.2506526538841636 | 0.20000000000000001 | 0 | 24 | 0.0050000000000000001 | strict_componentwise_one_third | n/a | n/a | 0.9616035227663815 | 0.89580382275393344 | passed |
| g1-inviscid-h4 | G1 | 1.2506526538841636 | 0.20000000000000001 | 0 | 24 | 0.0025000000000000001 | strict_componentwise_one_third | n/a | n/a | 1.8723866040818393 | 0.89580382275393267 | passed |
