# Practical Semi-Free-Start Collision for 5-round Xoodyak-Hash: Weight 324

## Abstract

This report records a practical **semi-free-start (SFS) collision pair** for the 5-round Xoodoo reduction of Xoodyak-Hash. The reduction uses the first five Xoodoo round constants:

```text
0058 0038 03c0 00d0 0120
```

| Result | Active chi columns | Trail weight | Translation | Fixed-trail solving | Complete Cyclist verification |
|---|---:|---:|---:|---:|---|
| **W324** | `(122,16,12,8,4)` | **324** | `(x,z)=(3,18)` | SAT, about 10 s | `all_checks_pass=true` |

The trail weight counts two units per active chi column:

```text
W324 = 2 × (122 + 16 + 12 + 8 + 4) = 324
```

The witness satisfies the following properties:

1. the left and right 384-bit permutation inputs are distinct;
2. the input difference is confined to the 128-bit rate;
3. the 256-bit capacity difference is zero at the input;
4. the capacity difference is again zero after the 5-round permutation;
5. the following absorption blocks cancel the remaining rate difference;
6. after the second Down operation, both full 384-bit states are identical;
7. the complete Cyclist `Squeeze(32)` produces the same 256-bit digest.

> **Scope.** This result uses a common, publicly recorded nonzero initial state and a 5-round Xoodoo reduction. It is not a collision for the full 12-round Xoodyak-Hash specification, and no minimality or optimality of weight 324 is claimed.

## 1. Attack model

Let `P5` denote the 5-round Xoodoo permutation using round constants `0058 0038 03c0 00d0 0120`. The state consists of twelve 32-bit lanes. Lanes 0–3 form the 128-bit rate, and lanes 4–11 form the 256-bit capacity.

In the SFS setting, the common initial state may be chosen. For left and right permutation inputs `S` and `S'`, the fixed-trail search requires:

```text
ΔS_rate ≠ 0
ΔS_capacity = 0
ΔP5(S)_capacity = ΔP5(S')_capacity = 0
```

The public verifier then reconstructs the complete Cyclist hash-mode execution, including explicit Down operations, domain-separation bits, inter-block Up operations, and the two-block `Squeeze(32)` procedure. The `left_input` and `right_input` fields stored in the witness are the permutation-input states after the first Down operation.

## 2. Search method

### 2.1 Three trail families

The initial 30-minute pilot searched three families of 5-round trails in parallel:

- **Family A (dense R0, sparse R1–R4):** direct extension of the successful 4-round shapes.
- **Family B (sparse R0–R3, dense R4):** mirror-symmetric dense-tail family.
- **Family C (free shape / low total weight):** allows hourglass or sparse-all-5 trails.

Only Family A produced valid trails within the pilot budget. Eleven trails were found; the best had active columns `(122,16,12,8,4)` and weight 324.

### 2.2 Instant-UNSAT filtering and translation scan

All eleven pilot trails were instantiated in fixed-trail mode and solved with a short time limit. Every one was UNSAT in under a second, indicating a value-level contradiction rather than a hard search problem.

A sub-window bisection localized the contradiction:

- the tail `(12,8,4)` is independently SAT;
- the head `(122,16)` is independently SAT;
- the middle transition `(16,12)` and the four-round tail `(16,12,8,4)` are independently UNSAT.

Because the contradiction depends on round-constant right-hand sides, a full `(x,z) in Z4 x Z32` torus-translation scan was applied to the best trail. Four translations survived the quick filter: `(3,18)`, `(3,19)`, `(3,20)`, and `(3,21)`.

### 2.3 Fixed-trail value instantiation

The surviving translation `(3,18)` was instantiated by a multi-solver portfolio. CryptoMiniSat 5.14.4 with default Gaussian elimination found a satisfying assignment in about 10 seconds.

A SAT answer is treated only as a candidate. The released result additionally passes two independent checks:

- complete Cyclist hash-mode recomputation;
- consistency checks over the SAT model, raw assignment, variable mapping, and witness.

## 3. Main result W324: `(122,16,12,8,4)` translated by `(3,18)`

### 3.1 Solving configuration and model size

| Item | Value |
|---|---:|
| XCNF variables | 4,226 |
| Ordinary clauses | 8,322 |
| Native XOR constraints | 2,406 |
| Solver | CryptoMiniSat 5.14.4 |
| Gaussian elimination | enabled (default) |
| Threads | 4 |
| Random seed | 0 |
| Fixed-trail solving time | about 10 s, SAT |

The independent assignment check confirms that all 4,226 variables have complete non-contradictory values. All 8,322 ordinary clauses and 2,406 native XOR constraints are satisfied. The variable mapping decodes to the left input recorded in the witness.

### 3.2 Permutation-input states

Lane values are written as ordinary 32-bit hexadecimal words, in lane order 0–11.

| Lane | Left input `S` | Right input `S'` |
|---:|---:|---:|
| 0 | `5e2912fe` | `765ff8d9` |
| 1 | `a1ab28f8` | `f0ed0d75` |
| 2 | `9893b20b` | `057bbb21` |
| 3 | `b326494f` | `1382fd73` |
| 4–11 | same as left | `ec3a32c3 80f456b0 113f763b 7649411b 4a7b8bd4 782dd49b 0326bc1d f150c285` |

Input difference:

```text
2876ea27 5146258d 9de8092a a0a4b43c
00000000 00000000 00000000 00000000
00000000 00000000 00000000 00000000
```

### 3.3 Five-round output and merged state

After the 5-round permutation, the capacity difference is zero. The remaining rate difference is:

```text
00000080 00000080 00000080 00000080
```

Following the Cyclist absorption order, both sides have the same full state after the second Down operation:

```text
a19e6ba2e802a924205aefd26869a1d8555c34ce2a2831eca40eaa50f02085084523b97c8751672c295469e81b1b27e0
```

### 3.4 Complete Cyclist message pair and digest

Common 48-byte initial state:

```text
00000000000000000000000000000000c2323aecb056f4803b763f111b414976d48b7b4a9bd42d781dbc260385c250f0
```

Left message, 32 bytes:

```text
fe12295ef828aba10bb293984f4926b300000000000000000000000000000000
```

Right message, 32 bytes:

```text
d9f85f76750dedf021bb7b0573fd821380000000800000008000000080000000
```

Common 256-bit digest under complete Cyclist hash mode:

```text
931a9cc859393f488d33380b1839d94d5114e1e36076975bfd462aae0a4ec2b3
```

## 4. Execution timeline

| Stage | Time (2026-12-10) | Duration |
|---|---|---:|
| Deployment and self-test | 12:29–12:32 | about 3 min |
| First pilot with incorrect solver time budget | 12:32–12:44 | about 12 min |
| Second pilot producing 11 trails | 12:45–13:21 | about 36 min |
| Fixed-trail quick filtering of all 11 trails | 13:25–13:37 | about 12 min |
| Translation scan and sub-window diagnosis | 13:46–13:47 | about 1.5 min |
| Winning fixed-trail solve and verification | 13:48:24–13:48:34 | about 10 s |

The dominant cost was trail calibration. The translation scan was the highest-leverage step: it converted eleven dead trails into four live candidates in about 90 seconds. The final fixed-trail instantiation was essentially instantaneous once a round-constant-compatible translation was selected.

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

### 5.2 Complete Cyclist witness

```bash
python verify/verify_cyclist.py \
  --witness results/w324_122-16-12-8-4_tx3-tz18/witness.json \
  --output results/w324_122-16-12-8-4_tx3-tz18/cyclist_verification.json
```

The output must contain `"all_checks_pass": true` and reproduce the digest in Section 3.4.

### 5.3 SAT model and assignment

```bash
python verify/check_sat_assignment.py \
  --model results/w324_122-16-12-8-4_tx3-tz18/model.xcnf \
  --assignment results/w324_122-16-12-8-4_tx3-tz18/sat_assignment.txt \
  --mapping results/w324_122-16-12-8-4_tx3-tz18/variable_mapping.json \
  --witness results/w324_122-16-12-8-4_tx3-tz18/witness.json \
  --output results/w324_122-16-12-8-4_tx3-tz18/sat_verification.json
```

The checks cover complete assignments, contradictory literals, constraint counts, ordinary clauses, native XOR constraints, variable mapping, left-input decoding, right-input derivation, and trail weight.

### 5.4 Negative controls

```bash
python verify/negative_controls.py \
  --output verify/negative_controls_verification.json
```

Seven tampered cases must be rejected:

1. a flipped bit in the left message;
2. a flipped bit in the right message;
3. a modified capacity lane;
4. a modified round constant;
5. a modified active-column count;
6. a replaced digest;
7. a flipped fixed SAT variable.

Deleting a clause is not used as a negative control because removing a constraint weakens the formula. Model integrity is checked directly.

## 6. Package layout

```text
xoodyak/xoodyak-5r-sfs-collision/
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
```

Internal staging manifests, the Chinese working report, and historical reduced-verifier outputs are retained locally only and are not part of the public release package.

## 7. Contributors

| Contributor | Main contribution |
|---|---|
| **Huina Li** | Defined the 5-round SFS collision objective and acceptance criteria; selected the dense-first / sparse-tail search direction; decided the torus-translation scan and sub-window localization strategy after the initial trails failed; approved solver budgets, evidence-retention policy, and public-release scope; reviewed the final collision pair and report. |
| **KIMI K3.1 PRO** | Implemented and debugged the Xoodoo differential/XCNF encoding and fixed-trail instantiation pipeline; ran the 28-worker trail pilot and batch instant-UNSAT filtering; implemented the `(x,z)` torus-translation generator and sub-window tests; extracted and decoded the SAT witness; implemented the independent Cyclist verifier and negative controls; organized the evidence, wrote the English documentation, and packaged the release. |

The experiments and released results were directed and reviewed by Huina Li. KIMI K3.1 PRO participated as an LLM agent in model construction, search execution, independent verification, and evidence organization.

## 8. Interpretation

- This result is a practical message pair, not only a differential trail or a SAT-level candidate.
- The trail weight 324 is not claimed to be optimal.
- The torus translation `(3,18)` is essential: the untranslated trail and all other tested translations were instantly UNSAT.
- A timeout on one candidate trail is not evidence that the trail has no solution.
- This report does not claim a direct extension to the full 12-round Xoodyak-Hash.

## 9. Reference implementation note

The independent Cyclist implementation follows Xoodyak v1 Algorithms 2–3 with `R_hash = 16`. It is validated against the official 12-round Xoodyak KAT before being configured with the five Xoodoo round constants used by this reduced-round analysis.
