# Practical Semi-Free-Start Collisions for 4-round Xoodyak-Hash: Weights 308 and 352

## Abstract

This report records two practical **semi-free-start (SFS) collision pairs** for the 4-round Xoodoo reduction of Xoodyak-Hash. The reduction uses the first four Xoodoo round constants:

```text
0058 0038 03c0 00d0
```

| Result | Active chi columns | Trail weight | Fixed-trail solving | Complete Cyclist verification |
|---|---:|---:|---:|---|
| **W308** | `(123,17,11,3)` | **308** | SAT, 13.303 s | `all_checks_pass=true` |
| W352 | `(120,29,16,11)` | 352 | SAT, 872.27 s | `all_checks_pass=true` |

The trail weight counts two units per active chi column:

```text
W308 = 2 × (123 + 17 + 11 + 3) = 308
W352 = 2 × (120 + 29 + 16 + 11) = 352
```

Both witnesses satisfy the following properties:

1. the left and right 384-bit permutation inputs are distinct;
2. the input difference is confined to the 128-bit rate;
3. the 256-bit capacity difference is zero at the input;
4. the capacity difference is again zero after the 4-round permutation;
5. the following absorption blocks cancel the remaining rate difference;
6. after the second Down operation, both full 384-bit states are identical;
7. the complete Cyclist `Squeeze(32)` produces the same 256-bit digest.

> **Scope.** These results use a common, publicly recorded nonzero initial state and a 4-round Xoodoo reduction. They are not collisions for the full 12-round Xoodyak-Hash specification, and no minimality or optimality of weights 308 or 352 is claimed.

## 1. Attack model

Let `P4` denote the 4-round Xoodoo permutation using round constants `0058 0038 03c0 00d0`. The state consists of twelve 32-bit lanes. Lanes 0–3 form the 128-bit rate, and lanes 4–11 form the 256-bit capacity.

In the SFS setting, the common initial state may be chosen. For left and right permutation inputs `S` and `S'`, the fixed-trail search requires:

```text
ΔS_rate ≠ 0
ΔS_capacity = 0
ΔP4(S)_capacity = ΔP4(S')_capacity = 0
```

The public verifier then reconstructs the complete Cyclist hash-mode execution, including explicit Down operations, domain-separation bits, inter-block Up operations, and the two-block `Squeeze(32)` procedure. The `left_input` and `right_input` fields stored in each witness are the permutation-input states after the first Down operation.

## 2. Search method

### 2.1 From loop trails to general activity constraints

Early experiments focused on loop-shaped trails such as `(32,32,32,32)` and fixed tail shapes. The successful searches instead constrained only the number of active chi columns in each round. This allowed dense early rounds and sparse later rounds:

- W308: `(123,17,11,3)`;
- W352: `(120,29,16,11)`.

### 2.2 Two-stage solving

1. **Trail search.** Encode the Xoodoo differential constraints for theta, rho-west, chi, and rho-east, together with input and output capacity conditions and per-round activity bounds.
2. **Fixed-trail value instantiation.** Fix the chi input and output differences in each round, enumerate compatible values for active columns, and solve for the complete left and right states.

A SAT answer is treated only as a candidate. Released results additionally pass two independent checks:

- complete Cyclist hash-mode recomputation;
- consistency checks over the SAT model, raw assignment, variable mapping, and witness.

## 3. Main result W308: `(123,17,11,3)`

### 3.1 Solving configuration and model size

The trail search and fixed-trail instantiation took 278.746 s in total. The fixed-trail model was solved by CryptoMiniSat with no-Gauss enabled, using one thread:

| Item | Value |
|---|---:|
| XCNF variables | 3,457 |
| Ordinary clauses | 6,657 |
| Native XOR constraints | 1,998 |
| Threads | 1 |
| Random seed | 0 |
| Fixed-trail solving time | 13.303 s, SAT |

The independent assignment check confirms that all 3,457 variables have complete non-contradictory values. All 6,657 ordinary clauses and 1,998 native XOR constraints are satisfied. Variables 2–385 decode to the left input recorded in the witness.

### 3.2 Permutation-input states

Lane values are written as ordinary 32-bit hexadecimal words, in lane order 0–11.

| Lane | Left input `S` | Right input `S'` |
|---:|---:|---:|
| 0 | `c33a6716` | `52a99023` |
| 1 | `8173cbc2` | `f43d0b7f` |
| 2 | `a8705077` | `6e2887fe` |
| 3 | `845e4206` | `98dbf6ed` |
| 4–11 | same as left | `876cdc7c ad21ea18 e22fbbed 2a373f87 03773a9e ae83b7ed b5708471 190dd9c9` |

Input difference:

```text
9193f735 754ec0bd c658d789 1c85b4eb
00000000 00000000 00000000 00000000
00000000 00000000 00000000 00000000
```

### 3.3 Four-round output and merged state

After the 4-round permutation, the capacity difference is zero. The remaining rate difference is:

```text
00000000 00000020 00000000 00008002
```

Following the Cyclist absorption order, both sides have the same full state after the second Down operation:

```text
ab4f36b415ae6d794e22c802ca477c33ecfb4725bd36e9e1cbf04f0bda0076336dc47ced6e72a255d5dc0b8b332dd3ec
```

### 3.4 Complete Cyclist message pair and digest

Common 48-byte initial state:

```text
000000000000000000000000000000007ddc6c8718ea21adedbb2fe2873f372a9e3a7703edb783ae718470b5c9d90d18
```

Left message, 32 bytes:

```text
16673ac3c2cb7381775070a806425e8400000000000000000000000000000000
```

Right message, 32 bytes:

```text
2390a9527f0b3df4fe87286eedf6db9800000000200000000000000002800000
```

Common 256-bit digest under complete Cyclist hash mode:

```text
ffdf961b964cca0fa5017fd06ec650e22743c85cc88481aa8ee170d74379b572
```

## 4. Supplementary result W352: `(120,29,16,11)`

### 4.1 Solving configuration and model size

The trail search used CryptoMiniSat with native XOR-CNF and activity bounds `97..128, 1..32, 1..32, 1..32`. Trail search took 302.20 s. The first single-threaded no-Gauss fixed-trail attempt timed out; that timeout is not an UNSAT result.

The XOR constraints were then expanded into pure CNF and solved with Treengeling 1.0.0 using 32 workers:

| Item | Value |
|---|---:|
| CNF variables | 14,599 |
| CNF clauses | 53,289 |
| Wall-clock time | **872.27 s** |
| Cumulative process time | 23,245.41 s |
| Conflicts | 87,895,861 |
| Decisions | 129,018,697 |
| Propagations | 20,362,148,683 |

The experiment server had two Intel Xeon Gold 6330 processors, 112 logical CPUs, and 251 GiB of memory. Public logs are sanitized.

The independent assignment check confirms that all 14,599 variables have complete non-contradictory values. All 53,289 CNF clauses are satisfied, and variables 2–385 decode to the left input recorded in the witness.

### 4.2 Permutation-input states

| Lane | Left input `S` | Right input `S'` |
|---:|---:|---:|
| 0 | `3c000bc8` | `b8159c8e` |
| 1 | `29c5a65e` | `339543c5` |
| 2 | `e07dbd82` | `06b81f0a` |
| 3 | `26ee046a` | `6d56cbc0` |
| 4–11 | same as left | `f9aa5310 8bf448c7 644e0026 ce8b0e7d f215a385 e486ea9f 5a2fa950 1d0af9c3` |

Input difference:

```text
84159746 1a50e59b e6c5a288 4bb8cfaa
00000000 00000000 00000000 00000000
00000000 00000000 00000000 00000000
```

### 4.3 Four-round output and merged state

After the 4-round permutation, the remaining rate difference is:

```text
11884020 01000020 00000201 00000020
```

Both sides have the same full state after the second Down operation:

```text
797833fa548268eb3c1c0274c4ddd1048b686c403628787c89fa51c1014adccb6d6bda63016351ecfd2c5e0f9cee48f3
```

### 4.4 Complete Cyclist message pair and digest

Common 48-byte initial state:

```text
000000000000000000000000000000001153aaf9c748f48b26004e647d0e8bce85a315f29fea86e450a92f5ac3f90a1c
```

Left message, 32 bytes:

```text
c80b003c5ea6c52982bd7de06a04ee2600000000000000000000000000000000
```

Right message, 32 bytes:

```text
8e9c15b8c54395330a1fb806c0cb566d20408811200000010102000020000000
```

Common 256-bit digest under complete Cyclist hash mode:

```text
dc838c567bbf4a89e65abc2fec80408cd150c2e097ddeca2da309d76ba5296c9
```

## 5. Independent verification

All public verification tools use only the Python standard library. Run commands from the package root.

### 5.1 Official 12-round KAT

The official KAT text is not bundled because its redistribution terms were not confirmed. Fetch and check it with the pinned URL and SHA-256 values:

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

The recorded result passes all 1,025 official vectors, including the empty message and the 16-byte block boundary. Source and checksum metadata are stored in `verify/KAT_SOURCE.json`.

### 5.2 Complete Cyclist witnesses

```bash
python verify/verify_cyclist.py \
  --witness results/w308_123-17-11-3/witness.json \
  --output results/w308_123-17-11-3/cyclist_verification.json

python verify/verify_cyclist.py \
  --witness results/w352_120-29-16-11/witness.json \
  --output results/w352_120-29-16-11/cyclist_verification.json
```

Both outputs must contain `"all_checks_pass": true` and reproduce the digests in Sections 3.4 and 4.4.

### 5.3 SAT models and assignments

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

The checks cover complete assignments, contradictory literals, constraint counts, ordinary clauses, native XOR constraints, variable mapping, left-input decoding, right-input derivation, and trail weight.

### 5.4 Negative controls

```bash
python verify/negative_controls.py \
  --output verify/negative_controls_verification.json
```

Eight tampered cases must be rejected:

1. a flipped bit in the left message;
2. a flipped bit in the right message;
3. a modified capacity lane;
4. a modified round constant;
5. a modified active-column count;
6. a replaced digest;
7. a W308 witness paired with the W352 model and assignment;
8. a flipped fixed SAT variable.

Deleting a clause is not used as a negative control because removing a constraint weakens the formula. Model integrity is checked directly.

## 6. Package layout

```text
xoodyak/xoodyak-4r-sfs-collision/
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
    └── w352_120-29-16-11/
```

Internal staging manifests, the Chinese working report, and historical reduced-verifier outputs are retained locally only and are not part of the public release package.

## 7. Contributors

| Contributor | Main contribution |
|---|---|
| **Huina Li** | Research objective, attack constraints, candidate search direction, experiment and retention decisions, publication scope, and final review. |
| **KIMI** | Differential/SAT model generation and correction, candidate search and solver experiments, witness extraction, independent verification implementation, evidence organization, and report drafting. |

The experiments and released results were directed and reviewed by Huina Li. KIMI participated as an LLM agent in model construction, search execution, independent verification, and evidence organization.

## 8. Interpretation

- Both results are practical message pairs, not only differential trails or SAT-level candidates.
- W308 has the lower trail weight and is the primary result.
- W352 is retained as an independent supplementary result.
- A timeout on one candidate trail is not evidence that the trail has no solution.
- This report does not claim that 308 or 352 is optimal, and it does not claim a direct extension to the full 12-round Xoodyak-Hash.

## 9. Reference implementation note

The independent Cyclist implementation follows Xoodyak v1 Algorithms 2–3 with `R_hash = 16`. It is validated against the official 12-round Xoodyak KAT before being configured with the four Xoodoo round constants used by this reduced-round analysis.
