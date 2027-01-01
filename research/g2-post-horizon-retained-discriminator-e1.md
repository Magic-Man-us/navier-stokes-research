# G2 post-horizon retained-state discriminator

Status: E1 exploratory ledger postprocessing. No retained-state recomputation,
reintegration, parameter selection, or continuum inference is included. It is
a preliminary reduction, not completion of the working record's stronger
direct-state discriminator.

Input: the accepted-role `N=96/h2` native ledger from the original campaign.
Its SHA-256 is
`8d5e4576b6afc945c7656b452e9fb3027d8bef875c90bfc2709e241e59b903f7`.
The corresponding exact public-replay ledger has the same SHA-256.

The preregistered working-record discriminator defines

```text
x(t) = P(t)/(2 E(t)),
```

where `P` is palinstrophy and `E` is enstrophy, and asks whether
`x(t)>=4x(0)` on the retained interval.

Direct JSON-ledger reduction gave:

```text
x(0) = 87.899595546215
max_[0,0.12] x(t)/x(0) = 1.8923161825206036
x(0.12)/x(0) = 1.8923161825206036
first factor-four crossing = none
```

The reduction used `jq -s` to take the first row as `x(0)`, evaluate
`(.palinstrophy/(2*.enstrophy))/x(0)` for every ordered row, and select the
maximum, terminal value, and first value at least four. No stored `x` field was
trusted.

The maximum occurs at the terminal row, so the global-centroid scale-doubling
signature is not observed by `T=0.12`. This rejects only that signature on the
frozen finite interval. It does not reject a localized child, a later crossing,
the cumulative nested-window criterion, or any regularity/blowup statement.
Clay door: none.

The next proposed numerical step is a separately reviewed accepted-field
peak-location design through `T=0.20`. It is not executable or frozen until its
implementation, tests, command, commit, and hashes exist. Any confirmation
requires a new spatial/timestep-refined protocol written after that
reconnaissance result.
