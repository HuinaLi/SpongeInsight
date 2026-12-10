# SpongeInsight: Practical SFS Collision for 5-round Xoodyak-Hash

This package contains an independently verifiable **semi-free-start (SFS) collision pair** for the 5-round Xoodoo reduction of Xoodyak-Hash. The five Xoodoo round constants are:

```text
0058 0038 03c0 00d0 0120
```

The trail has active chi columns `(122,16,12,8,4)` and weight **324**. The winning trail is a torus translation `(x,z)=(3,18)` of the trail found by the initial pilot search.

A detailed English report is available in [report_xoodyak_5r_sfs_collision.md](report_xoodyak_5r_sfs_collision.md).

## Security and scope

This is a reduced-round SFS result under a publicly recorded common 48-byte initial state. It is **not** a collision for the full 12-round Xoodyak-Hash specification, and no optimality of the trail weight is claimed.

For the pair:

- the initial 48-byte state is common and nonzero;
- the two messages are distinct;
- the witness inputs differ only in the 128-bit rate portion;
- the 256-bit capacity differences are zero at the input and after the 5-round permutation;
- a later absorption step merges both full 384-bit states;
- the complete Cyclist hash-mode execution returns the same 256-bit digest.

Do not present this result as a collision in full Xoodyak-Hash or as a vulnerability in the standardized construction. Preserve the reduced-round and semi-free-start qualifiers whenever citing or redistributing the package.

## Main result: W324, translated by `(3,18)`

| Item | Value |
|---|---|
| Active chi columns | `(122,16,12,8,4)` |
| Trail weight | `2 × (122+16+12+8+4) = 324` |
| Torus translation | `(x,z) = (3,18)` |
| Fixed-trail SAT solving | SAT in about 10 s |
| Solver | CryptoMiniSat 5.14.4, default Gaussian elimination, 4 threads, seed 0 |
| XCNF variables | 4,226 |
| Ordinary clauses | 8,322 |
| Native XOR constraints | 2,406 |
| Verification | Complete Cyclist and full SAT assignment checks pass |

Common 48-byte initial state:

```text
00000000000000000000000000000000c2323aecb056f4803b763f111b414976d48b7b4a9bd42d781dbc260385c250f0
```

Left message:

```text
fe12295ef828aba10bb293984f4926b300000000000000000000000000000000
```

Right message:

```text
d9f85f76750dedf021bb7b0573fd821380000000800000008000000080000000
```

Common 256-bit digest under the complete Cyclist hash mode:

```text
931a9cc859393f488d33380b1839d94d5114e1e36076975bfd462aae0a4ec2b3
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

### 2. Recompute the collision

```bash
python verify/verify_cyclist.py \
  --witness results/w324_122-16-12-8-4_tx3-tz18/witness.json \
  --output results/w324_122-16-12-8-4_tx3-tz18/cyclist_verification.json
```

The output must contain `"all_checks_pass": true`. The checker verifies the common initial state, distinct messages, zero input-capacity difference, zero capacity difference after the first Up, full-state merging after the second absorption, and equality of both 256-bit digests.

### 3. Check the SAT evidence

```bash
python verify/check_sat_assignment.py \
  --model results/w324_122-16-12-8-4_tx3-tz18/model.xcnf \
  --assignment results/w324_122-16-12-8-4_tx3-tz18/sat_assignment.txt \
  --mapping results/w324_122-16-12-8-4_tx3-tz18/variable_mapping.json \
  --witness results/w324_122-16-12-8-4_tx3-tz18/witness.json \
  --output results/w324_122-16-12-8-4_tx3-tz18/sat_verification.json
```

The SAT checker requires a complete, non-contradictory assignment, checks every ordinary clause and native XOR constraint, decodes the left input from the recorded variable mapping, derives the right input from the fixed differential, and compares both with the witness.

### 4. Run negative controls

```bash
python verify/negative_controls.py \
  --output verify/negative_controls_verification.json
```

All seven tampered cases must be rejected: a flipped bit in either message, a modified capacity lane, a modified round constant, a modified active-column count, a replaced digest, and a flipped fixed SAT variable.

## Evidence layout

```text
.
├── README.md
├── report_xoodyak_5r_sfs_collision.md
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
    └── w324_122-16-12-8-4_tx3-tz18/
        ├── witness.json
        ├── trail.json
        ├── cyclist_verification.json
        ├── model.xcnf
        ├── model.cnf
        ├── variable_mapping.json
        ├── sat_assignment.txt
        ├── sat_verification.json
        ├── run.json
        ├── cnf_stats.json
        └── solver.log
```

`verify/LWC_HASH_KAT_256.txt` is generated locally by `verify/fetch_kat.py` and is not part of the release payload.

## LLM-assisted method and reproducibility

The three-stage workflow was organized with LLM-agent assistance:

1. Candidate differential-trail families and activity bounds were proposed and reviewed.
2. Xoodoo differential constraints were encoded in XCNF and solved as a trail pilot.
3. All pilot trails were instantiated in fixed-trail mode; an instant-UNSAT filter rejected value-infeasible trails.
4. A torus-translation scan over `(x,z) in Z4 x Z32` found four translations of the best trail that escaped the round-constant parity contradiction.
5. A surviving translation was instantiated by a multi-solver portfolio and independently recomputed in Python.
6. The final evidence was checked with complete Cyclist verification, raw SAT assignment checks, official KATs, and negative controls.

No solver output is treated as a final result without independent recomputation. Human review selected the research objective, search direction, result-retention policy, and publication scope.

## Contributors

| Contributor | Contribution |
|---|---|
| **Huina Li** | Defined the 5-round SFS collision objective and acceptance criteria; selected the dense-first / sparse-tail search direction; decided the torus-translation scan and sub-window localization strategy after the initial trails failed; approved solver budgets, evidence-retention policy, and public-release scope; reviewed the final collision pair and report. |
| **KIMI K3.1 PRO** | Implemented and debugged the Xoodoo differential/XCNF encoding and fixed-trail instantiation pipeline; ran the 28-worker trail pilot and batch instant-UNSAT filtering; implemented the `(x,z)` torus-translation generator and sub-window tests; extracted and decoded the SAT witness; implemented the independent Cyclist verifier and negative controls; organized the evidence, wrote the English documentation, and packaged the release. |

## License

- Verification code in `verify/` is released under the MIT license; see `LICENSE-CODE`.
- Reports, witness descriptions, and result documentation are released under CC BY 4.0; see `LICENSE-CONTENT`.
- The official Xoodyak KAT text is not redistributed. `verify/fetch_kat.py` downloads the pinned NIST submission archive and checks both archive and KAT SHA-256 values; see `verify/KAT_SOURCE.json`.
