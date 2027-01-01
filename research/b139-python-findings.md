# B139 Python findings

Date: 2026-08-29
Status: pre-implementation inventory

## Owned boundary

B139 owns a time-rescaling certificate only. It must not change the sealed
B137 tree theorem or B138 correction theorem. The new production path is
`src/ns_persistence/certification/extended_correction_horizon.py`; the focused
test is `tests/test_b139_extended_correction_horizon.py`.

## Exact reusable structure

Every B137 resolved `n`-leaf coefficient is homogeneous of time degree `n-1`.
For

```text
tau0=10^-12,        T=27/(25*10^12),        s=T/tau0=27/25,
```

both the total and grade-resolved coefficients rescale exactly by `s^(n-1)`.
The unresolved term cannot be scaled as a completed sum: B139 must recompute
the term-21 Cayley bound with `x_T=s x_0` and the new ratio
`q_T=(87/32)x_T`, then divide by `1-q_T`.

The complete recomputed remainder is again charged independently to every
retained grade. Exterior source pairs remain the six ordered B138 pairs.

## Preliminary exact caps

A read-only exact prototype gives

```text
q_T=0.44573726837034...<1,
R_21(T)=0.004144322727...,
||c2||_(C_TW)=2229492.630943...<2230000,
||g2||_(C_TW_-1)=7.495728775266...<15/2.
```

With `Cbar=2230000`,

```text
(44/19)Cbar^2 T=14769513/1187500<25/2.
```

The corresponding rational Volterra cap is below `61/500`; radius `5/4`
has a preliminary positive self-map, contraction, and discriminant margin.

## Horizon comparison

The proposed endpoint is strictly later than the sealed B92--B93 horizon:

```text
27/(25*10^12)-2003/1920000000000000
 =353/9600000000000000 >0.
```

Unlike B138, a successful B139 certificate would therefore be a genuine
certified-horizon extension for the exact B56 datum.

## Baseline verification

B138 is sealed at commit `59b54f8`. Its adjacent B125/B133/B134/B137/B138
selection passed 49 tests. Repository-wide Ruff and strict mypy passed on 183
source files. Owned paths pass Ruff formatting. The general and Pydantic
scanners parsed 183 files without errors and retained their previous 415 and
159 review findings respectively.
