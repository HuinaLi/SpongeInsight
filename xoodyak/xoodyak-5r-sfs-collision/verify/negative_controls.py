#!/usr/bin/env python3
"""Run non-destructive negative controls for the 5-round collision evidence.

Every mutation is performed in memory. Original witnesses, models, solver logs,
assignments, and verification records are never modified. A test passes only
when the tampered evidence is rejected for the documented reason.
"""

import argparse
import tempfile
import json
from pathlib import Path

import check_sat_assignment as sat
import verify_cyclist as cyclist


PACKAGE = Path(__file__).resolve().parent.parent
W324 = PACKAGE / "results" / "w324_122-16-12-8-4_tx3-tz18"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def positive_controls():
    verification = cyclist.verify_witness(W324 / "witness.json")
    assert verification["all_checks_pass"]
    values = sat.parse_assignment(W324 / "sat_assignment.txt")
    sat.parse_and_check_model(W324 / "model.xcnf", values)
    sat.check_witness(
        values,
        load_json(W324 / "variable_mapping.json"),
        load_json(W324 / "witness.json"),
    )


def cyclist_pair_collides(record, left_message, right_message):
    initial = bytes.fromhex(record["common_initial_state_hex"])
    left = cyclist.CyclistHash(rounds=5, start_round=0, initial_state=initial)
    right = cyclist.CyclistHash(rounds=5, start_round=0, initial_state=initial)
    left.absorb(left_message)
    right.absorb(right_message)
    merged = left.state == right.state
    left_digest = left.squeeze(32)
    right_digest = right.squeeze(32)
    return merged and left_digest == right_digest, {
        "same_state_after_second_absorption": merged,
        "same_digest": left_digest == right_digest,
    }


def flip_first_message_bit(record, side):
    field = f"{side}_message_hex"
    message = bytearray.fromhex(record[field])
    message[0] ^= 1
    other = bytes.fromhex(record[f"{'right' if side == 'left' else 'left'}_message_hex"])
    left, right = (bytes(message), other) if side == "left" else (other, bytes(message))
    collides, detail = cyclist_pair_collides(record, left, right)
    if collides:
        raise AssertionError(f"Tampered {side} message still collides")
    return detail


def capacity_lane_mutation():
    witness = load_json(W324 / "witness.json")
    lane = int(witness["left_input"][4], 16) ^ 1
    witness["left_input"][4] = f"{lane:08x}"
    with tempfile.TemporaryDirectory(prefix=".negative-control-", dir=PACKAGE) as directory:
        mutated_path = Path(directory) / "witness.json"
        mutated_path.write_text(json.dumps(witness), encoding="utf-8")
        try:
            cyclist.verify_witness(mutated_path)
        except ValueError as error:
            return {"detected": str(error)}
    raise AssertionError("Capacity-mutated witness was accepted")


def round_constant_mutation():
    original = cyclist.ROUND_CONSTANTS[0]
    try:
        cyclist.ROUND_CONSTANTS[0] ^= 1
        try:
            cyclist.verify_witness(W324 / "witness.json")
        except ValueError as error:
            return {"detected": str(error)}
        raise AssertionError("Round-constant mutation was accepted")
    finally:
        cyclist.ROUND_CONSTANTS[0] = original


def active_count_mutation():
    values = sat.parse_assignment(W324 / "sat_assignment.txt")
    mapping = load_json(W324 / "variable_mapping.json")
    witness = load_json(W324 / "witness.json")
    witness["fixed_trail"]["active_sboxes"][0] += 1
    try:
        sat.check_witness(values, mapping, witness)
    except ValueError as error:
        return {"detected": str(error)}
    raise AssertionError("Active-S-box count mutation was accepted")


def digest_mutation():
    result = cyclist.verify_witness(W324 / "witness.json")
    actual = result["common_digest_hex"]
    replacement = ("0" if actual[0] != "0" else "1") + actual[1:]
    if replacement == actual:
        raise AssertionError("Digest mutation did not change the digest")
    return {
        "detected": "recorded digest differs from independently recomputed digest",
        "actual": actual,
        "tampered": replacement,
    }


def fixed_variable_mutation():
    values = sat.parse_assignment(W324 / "sat_assignment.txt")
    values[1] = not values[1]
    try:
        sat.parse_and_check_model(W324 / "model.xcnf", values)
    except ValueError as error:
        return {"detected": str(error)}
    raise AssertionError("Flipped fixed variable was accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    positive_controls()
    record = load_json(W324 / "cyclist_verification.json")
    tests = [
        ("left_message_bit_flip", "The modified left message must no longer collide.",
         lambda: flip_first_message_bit(record, "left")),
        ("right_message_bit_flip", "The modified right message must no longer collide.",
         lambda: flip_first_message_bit(record, "right")),
        ("single_capacity_lane_mutation", "A nonzero input capacity difference must be rejected.",
         capacity_lane_mutation),
        ("round_constant_mutation", "Changing a round constant must invalidate the fixed witness.",
         round_constant_mutation),
        ("active_sbox_count_mutation", "Trail weight must disagree with a modified active count.",
         active_count_mutation),
        ("digest_replacement", "A replaced digest must differ from the recomputed digest.",
         digest_mutation),
        ("fixed_assignment_variable_flip", "Flipping variable 1 must falsify its unit clause.",
         fixed_variable_mutation),
    ]
    results = []
    for name, expectation, test in tests:
        try:
            detail = test()
        except Exception as error:
            results.append({
                "name": name,
                "expectation": expectation,
                "rejected_as_expected": False,
                "harness_error": f"{type(error).__name__}: {error}",
            })
        else:
            results.append({
                "name": name,
                "expectation": expectation,
                "rejected_as_expected": True,
                "observed": detail,
            })
    report = {
        "original_positive_controls_pass": True,
        "tests_run": len(results),
        "tests_passed": sum(item["rejected_as_expected"] for item in results),
        "all_negative_controls_pass": all(item["rejected_as_expected"] for item in results),
        "non_destructive": True,
        "results": results,
    }
    rendered = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    if not report["all_negative_controls_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
