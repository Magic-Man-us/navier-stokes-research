# Publication notes

This edition presents the research at original commit `71223c715b9db5322e8f2073b478c07e2514a961`. Its original tree ID was `d0027b0f6cc7dd7b8527284ee7670936950e4c56`. The original main branch ended earlier at `88521fbb9750b5e88734ab46cd15c4ce8b2545ff`.

## Reading the inventory

[commits.csv](commits.csv) records all 619 commits in the original archive, including work on parallel branches. The first row of data dates to August 24, 2026, and the checkpoint records September 7, 2026, in Eastern time. Both date columns preserve the UTC offset. Each parent field lists space-separated Git object IDs. The last field hashes the original commit contents as returned by `git cat-file commit`, without the Git object header.

[original-bundle.sha256](original-bundle.sha256) identifies the private archive containing the 67 original branches, one recovery branch and 170 tags. To compare a separately obtained original archive with this fingerprint, place the matching bundle beside the checksum file and run `sha256sum -c original-bundle.sha256`.

The public repository starts with an independent snapshot. Its Git history begins at publication. The dates in the inventory are unsigned local records. [Git allows authors to specify both timestamps](https://git-scm.com/docs/git-commit-tree). These records alone cannot establish priority or independent verification of when a result was obtained.

## Replay limits

- The [source inventory](source-files.csv) lists the SHA-256 digests of eight research inputs from [five papers](../REFERENCES.md). The public edition links to those works. It excludes the full texts and TeX files.
- Private planning documents and original authorization tags remain in the private archive. References to private plan paths, local tools and home directories have been made generic. Some tests now resolve paths relative to this checkout.
- The two G2 adjoint result files below contained identical data. The original 245,419,778-byte dataset is excluded here. Its SHA-256 digest is `6005463620285dd9e52be657ecb4a3ee3d388fc9467cd7ce6f6c6d933fcab7a1`.
  - `research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-results.npz`
  - `research/runs/g2-adjoint-manifold-v2/g2-adjoint-manifold-v2-results.npz`
- Historical reports preserve their original internal digests. Redacted paths change file bytes. Replays that require exact original files, environment paths, Git tags, or the omitted inputs, including the full G2 authorization and production checks, require the private archive. Start with the [focused tests](../README.md#run-two-focused-checks).

## B132 replay

The [B132 certificate](../tests/test_b132_b125_c2_aposteriori_no_go.py) includes seven paths that were absolute in the original calculation. Replacing the repository prefix with `./` changes the canonical payload digest. The mathematical fields, file checksums and two external reference paths are identical. Restoring only the original path strings in a local comparison reproduced the original digest.

| Payload | SHA-256 |
|---|---|
| Original record | `8a3248591b956ca0f426fa50911cfc35606d3fd80231e766696ddc59b52929ed` |
| Public replay | `8a904c6f77575a54fc971bcf6ce8ee30e093abd3d4f7beaa496fc409224c8751` |

The public test validates the relative-path payload and retains the original digest in its provenance record. Historical tests that pin the original test files byte for byte, including B146, still require those files.
