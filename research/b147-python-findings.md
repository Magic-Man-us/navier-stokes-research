# B147 Python findings

Date: 2026-08-30
Status: implementation evidence for the restricted-witness obstruction

## Repository inventory

The implementation reuses the exact Fourier convention from
`certification/first_feedback.py`:

- `_bilinear_value` for one ordered cross-curl interaction;
- `_project_mode` for `P_k`;
- `_vector_add` for the two ordered target interactions;
- `_mode_squared` and `_add_modes` for integer-lattice reconstruction; and
- `_canonical_digest` for the mathematical payload.

It consumes `B146TailAllowanceCertificate` at the public boundary and performs
a strict JSON round-trip revalidation. The B147 ledger derives the launch
energy bracket, dynamic coefficient cap, and rational transverse cap from the
validated predecessor rather than accepting copied call-site values.

## Red test

The first focused test run failed during collection with

```text
ModuleNotFoundError:
No module named 'ns_persistence.certification.signed_energy_adjoint'
```

This established the TDD boundary before the implementation existed.

## Exact arithmetic found during implementation

The selected physical quartet is a full-state Rayleigh witness; no
reachability of that quartet from the frozen datum is asserted. It is

```text
p=(0,0,1),
r=(-338,1690,-1),
a=(-338,1690,0),
b=(1690,338,0).
```

Direct replay returns

```text
Q_k0=((0,-5019881360),(0,-1003976272),(0,0)).
```

The terminal covector pairing is `5019881360`. The full Hermitian field gives

```text
E=11881376,
D=17645898838048,
Lambda_*>=(845/2)q-2970346 beta.
```

The exact comparison ledger reconstructs

```text
delta=1/5940692,
q0=742587/1485173,
beta(T4)>77660404629864384627
         /3275903770113872717000000,
beta(T4)S>3659276781833916369347178351147
           /204743985632117044812500.
```

The last quantity exceeds the B146 threshold by the exact positive fraction

```text
14144389976624173662926931633565867
/818975942528468179250000000.
```

## Review-driven changes

The initial scaffold validated only the selected vector and imported B146
constants. Before promotion it was strengthened to

- attach and strictly revalidate the full B146 certificate;
- execute the terminal Riesz identity on four real-linear transverse probes;
- reconstruct the projected `e_x` vector;
- prove the rational cap's predecessor-grid bracket;
- enumerate all 32 modes with `0<|p|^2<=4` and their `6,12,8,6` shell counts;
- identify the selected physical witness inside that set;
- expose the discriminated `restricted_witness_obstruction` outcome; and
- keep richer duals and every regularity promotion false.

The first proposed complexified block was explicitly rejected as a lower
witness. Independent complex variables are outward for an upper envelope, but
a lower obstruction must use a genuine Hermitian field. The final code owns
the correct factor by reconstructing all four physical coefficients' energy
and enstrophy.

## Verification boundary

The focused B147 test is intentionally predecessor-heavy because its public
builder consumes B146. The permanent gate also includes Ruff formatting and
lint, strict mypy, mutation rejection, source hashes, and a strict JSON
round-trip. Repository-wide gates are recorded separately from the focused
certificate gate.

The final predecessor-backed mathematical and mutation gate passed five tests
with the source-lock test deselected in `437.96` seconds. Repository Ruff
passed, strict mypy passed on 201 Python files, and owned formatting passed.
The deterministic scanners parsed all 201 files without errors, retained the
existing 415 general and 159 Pydantic review sites, and reported zero findings
on the B147-owned paths. The source-lock gate is run separately after all
documentation hashes are frozen.
