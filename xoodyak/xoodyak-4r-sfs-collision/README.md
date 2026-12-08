# SpongeInsight: Practical SFS Collisions for 4-round Xoodyak-Hash

This package contains two independently verifiable **semi-free-start (SFS) collision pairs** for the 4-round Xoodoo reduction of Xoodyak-Hash. The four Xoodoo round constants are:

```text
0058 0038 03c0 00d0
```

The primary result has trail weight **308** and active chi columns `(123,17,11,3)`. An independent supplementary result has trail weight **352** and active columns `(120,29,16,11)`.

A detailed English report is available in [report_xoodyak_4r_sfs_collision.md](report_xoodyak_4r_sfs_collision.md).

## Security and scope

These are reduced-round SFS results under publicly recorded common 48-byte initial states. They are **not** collisions for the full 12-round Xoodyak-Hash specification, and no optimality of the trail weights is claimed.

For each pair:

- the initial 48-byte state is common and nonzero;
- the two messages are distinct;
- the witness inputs differ only in the 128-bit rate portion;
- the 256-bit capacity differences are zero at the input and after the 4-round permutation;
- a later absorption step merges both full 384-bit states;
- the complete Cyclist hash-mode execution returns the same 256-bit digest.

Do not present these results as collisions in full Xoodyak-Hash or as a vulnerability in the standardized construction. Preserve the reduced-round and semi-free-start qualifiers whenever citing or redistributing the package.

## Main result: W308

| Item | Value |
|---|---|
| Active chi columns | `(123,17,11,3)` |
| Trail weight | `2 × (123+17+11+3) = 308` |
| Fixed-trail SAT solving | 13.303 s |
| XCNF variables | 3,457 |
| Ordinary clauses | 6,657 |
| Native XOR constraints | 1,998 |
| Verification | Complete Cyclist and full SAT assignment checks pass |

Common 48-byte initial state:

```text
000000000000000000000000000000007ddc6c8718ea21adedbb2fe2873f372a9e3a7703edb783ae718470b5c9d90d18
```

Left message:

```text
16673ac3c2cb7381775070a806425e8400000000000000000000000000000000
```

Right message:

```text
2390a9527f0b3df4fe87286eedf6db9800000000200000000000000002800000
```

Common 256-bit digest under the complete Cyclist hash mode:

```text
ffdf961b964cca0fa5017fd06ec650e22743c85cc88481aa8ee170d74379b572
```

## Supplementary result: W352

| Item | Value |
|---|---|
| Active chi columns | `(120,29,16,11)` |
| Trail weight | `2 × (120+29+16+11) = 352` |
| Fixed-trail SAT solving | 872.27 s, Treengeling 1.0.0 with 32 workers |
| CNF variables | 14,599 |
| CNF clauses | 53,289 |
| Verification | Complete Cyclist and full SAT assignment checks pass |

Common 48-byte initial state:

```text
000000000000000000000000000000001153aaf9c748f48b26004e647d0e8bce85a315f29fea86e450a92f5ac3f90a1c
```

Left message:

```text
c80b003c5ea6c52982bd7de06a04ee2600000000000000000000000000000000
```

Right message:

```text
8e9c15b8c54395330a1fb806c0cb566d20408811200000010102000020000000
```

Common 256-bit digest under the complete Cyclist hash mode:

```text
dc838c567bbf4a89e65abc2fec80408cd150c2e097ddeca2da309d76ba5296c9
```

## Quick verification

All verification tools require only the Python standard library. Run commands from this package directory.

### 1. Fetch and validate the official KAT

The official 12-round Xoodyak KAT text is **not bundled** because its redistribution terms were not confirmed from the official submission archive. Fetch the pinned NIST submission ZIP and validate both archive and KAT SHA-256 checksums:

```bash
python verify/fetch_kat.py
python verify/fetch_kat.py --check-only
```

Then validate the independent Cyclist implementation:

```bash
python verify/verify_cyclist.py \
  --kat verify/LWC_HASH_KAT_256.txt \
  --kat-output verify/kat_verification.json
```

The recorded result passes all 1,025 official vectors, including the empty message and the 16-byte block boundary. Source and checksum metadata are recorded in `verify/KAT_SOURCE.json`.

### 2. Recompute both collisions

```bash
python verify/verify_cyclist.py \
  --witness results/w308_123-17-11-3/witness.json \
  --output results/w308_123-17-11-3/cyclist_verification.json

python verify/verify_cyclist.py \
  --witness results/w352_120-29-16-11/witness.json \
  --output results/w352_120-29-16-11/cyclist_verification.json
```

Each output must contain `"all_checks_pass": true`. The checker verifies the common initial state, distinct messages, zero input-capacity difference, zero capacity difference after the first Up, full-state merging after the second absorption, and equality of both 256-bit digests.

### 3. Check the SAT evidence

```bash
python verify/check_sat_assignment.py \
  --model results/w308_123-17-11-3/model.xcnf \
  --assignment results/w308_123-17-11-3/sat_assignment.txt \
  --mapping results/w308_123-17-11-3/variable_mapping.json \
  --witness results/w308_123-17-11-3/witness.json \
  --output results/w308_123-17-11-3/sat_verification.json

python verify/check_sat_assignment.py \
  --model results/w352_120-29-16-11/model.cnf \
  --assignment results/w352_120-29-16-11/sat_assignment.txt \
  --mapping results/w352_120-29-16-11/variable_mapping.json \
  --witness results/w352_120-29-16-11/witness.json \
  --output results/w352_120-29-16-11/sat_verification.json
```

The SAT checker requires a complete, non-contradictory assignment, checks every ordinary clause and native XOR constraint, decodes the left input from variables 2–385, derives the right input from the fixed differential, and compares both with the witness.

### 4. Run negative controls

```bash
python verify/negative_controls.py \
  --output verify/negative_controls_verification.json
```

All eight tampered cases must be rejected: a flipped bit in either message, a modified capacity lane, a modified round constant, a modified active-column count, a replaced digest, a cross-model witness/assignment mismatch, and a flipped fixed SAT variable.

## Evidence layout

```text
.
├── README.md
├── report_xoodyak_4r_sfs_collision.md
├── CITATION.cff
├── LICENSE-CODE
├── LICENSE-CONTENT
├── SHA256SUMS.txt
├── verify/
│   ├── fetch_kat.py
│   ├── verify_cyclist.py
│   ├── check_sat_assignment.py
│   ├── negative_controls.py
│   ├── KAT_SOURCE.json
│   ├── kat_verification.json
│   └── negative_controls_verification.json
└── results/
    ├── w308_123-17-11-3/
    │   ├── witness.json
    │   ├── cyclist_verification.json
    │   ├── model.xcnf
    │   ├── variable_mapping.json
    │   ├── sat_assignment.txt
    │   ├── sat_verification.json
    │   ├── run.json
    │   └── solver.log
    └── w352_120-29-16-11/
        ├── witness.json
        ├── cyclist_verification.json
        ├── model.cnf
        ├── variable_mapping.json
        ├── sat_assignment.txt
        ├── sat_verification.json
        └── treengeling_solver.log
```

`verify/LWC_HASH_KAT_256.txt` is generated locally by `verify/fetch_kat.py` and is not part of the release payload.

## LLM-assisted method and reproducibility

The two-stage workflow was organized with LLM-agent assistance:

1. Candidate differential-trail shapes and activity bounds were proposed and reviewed.
2. Xoodoo differential constraints were encoded in CNF or XCNF.
3. Fixed trails were instantiated with concrete values by SAT solvers.
4. Candidate witnesses were independently recomputed in Python.
5. The final evidence was checked with complete Cyclist verification, raw SAT assignment checks, official KATs, and negative controls.

No solver output is treated as a final result without independent recomputation. Human review selected the research objective, search direction, result-retention policy, and publication scope.

## Contributors

| Contributor | Contribution |
|---|---|
| **Huina Li** | Research objective, attack constraints, candidate search direction, experiment and retention decisions, publication scope, and final review. |
| **KIMI** | Differential/SAT model generation and correction, candidate search and solver experiments, witness extraction, independent verification implementation, evidence organization, and report drafting. |

## License

- Verification code in `verify/` is released under the MIT license; see `LICENSE-CODE`.
- Reports, witness descriptions, and result documentation are released under CC BY 4.0; see `LICENSE-CONTENT`.
- The official Xoodyak KAT text is not redistributed. `verify/fetch_kat.py` downloads the pinned NIST submission archive and checks both archive and KAT SHA-256 values; see `verify/KAT_SOURCE.json`.
