#!/usr/bin/env python3
"""Independently check a DIMACS CNF/XCNF assignment against its witness.

Only Python's standard library is required. Ordinary clauses are interpreted
as disjunctions. An XCNF line such as ``x-2 3 4 0`` is satisfied when an odd
number of its signed literals are true. The checker also requires a complete,
non-contradictory assignment for every variable declared by the model.
"""

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_assignment(path):
    values = {}
    saw_sat = False
    saw_terminator = False
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("c"):
            continue
        if line == "s SATISFIABLE":
            saw_sat = True
            continue
        if not line.startswith("v "):
            raise ValueError(f"Unexpected assignment line {line_number}: {line!r}")
        for token in line[2:].split():
            literal = int(token)
            if literal == 0:
                if saw_terminator:
                    raise ValueError("Assignment has data after multiple terminators")
                saw_terminator = True
                continue
            if saw_terminator:
                raise ValueError(f"Assignment has a literal after 0 on line {line_number}")
            variable = abs(literal)
            value = literal > 0
            if variable in values and values[variable] != value:
                raise ValueError(f"Contradictory assignment for variable {variable}")
            values[variable] = value
    if not saw_sat or not saw_terminator or not values:
        raise ValueError("Assignment lacks SAT status, values, or a terminating zero")
    return values


def parse_and_check_model(path, values):
    header = None
    ordinary_clauses = 0
    xor_constraints = 0
    failed_ordinary = []
    failed_xor = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("c"):
            continue
        if line.startswith("p "):
            if header is not None:
                raise ValueError("Duplicate DIMACS header")
            fields = line.split()
            if len(fields) != 4 or fields[1] != "cnf":
                raise ValueError(f"Invalid DIMACS header on line {line_number}")
            header = (int(fields[2]), int(fields[3]))
            continue
        if header is None:
            raise ValueError("DIMACS constraint appears before its header")
        is_xor = line.startswith("x")
        body = line[1:] if is_xor else line
        try:
            literals = [int(token) for token in body.split()]
        except ValueError as error:
            raise ValueError(f"Invalid constraint on line {line_number}") from error
        if not literals or literals[-1] != 0 or 0 in literals[:-1]:
            raise ValueError(f"Invalid zero termination on line {line_number}")
        literals = literals[:-1]
        if not literals:
            raise ValueError(f"Empty constraint on line {line_number}")
        if any(abs(lit) > header[0] for lit in literals):
            raise ValueError(f"Undeclared variable on line {line_number}")
        if is_xor:
            xor_constraints += 1
            # Negated DIMACS literals contribute the negation of the variable.
            satisfied = sum(values.get(abs(lit), False) != (lit < 0) for lit in literals) % 2 == 1
            if not satisfied:
                failed_xor.append(line_number)
        else:
            ordinary_clauses += 1
            if not any(values.get(abs(lit), False) == (lit > 0) for lit in literals):
                failed_ordinary.append(line_number)
    if header is None:
        raise ValueError("Missing DIMACS header")
    variable_count, declared_constraints = header
    expected_variables = set(range(1, variable_count + 1))
    if set(values) != expected_variables:
        missing = sorted(expected_variables - set(values))
        extra = sorted(set(values) - expected_variables)
        raise ValueError(f"Assignment/model variable mismatch: missing={missing[:10]}, extra={extra[:10]}")
    actual_constraints = ordinary_clauses + xor_constraints
    if actual_constraints != declared_constraints:
        raise ValueError(
            f"Constraint count mismatch: header={declared_constraints}, actual={actual_constraints}"
        )
    if failed_ordinary or failed_xor:
        raise ValueError(
            f"Unsatisfied constraints: ordinary={failed_ordinary[:10]}, xor={failed_xor[:10]}"
        )
    return {
        "format": "XCNF" if xor_constraints else "CNF",
        "variables": variable_count,
        "declared_constraints": declared_constraints,
        "ordinary_clauses": ordinary_clauses,
        "native_xor_constraints": xor_constraints,
        "all_ordinary_clauses_satisfied": not failed_ordinary,
        "all_native_xor_constraints_satisfied": not failed_xor,
        "complete_noncontradictory_assignment": True,
    }


def decode_left_input(values, mapping):
    variables = mapping["left_input"]
    if len(variables) != 384:
        raise ValueError("left_input mapping must contain exactly 384 variables")
    lanes = []
    for lane_index in range(12):
        lane = 0
        for bit_index in range(32):
            if values[variables[32 * lane_index + bit_index]]:
                lane |= 1 << bit_index
        lanes.append(f"{lane:08x}")
    return lanes


def check_witness(values, mapping, witness):
    left = decode_left_input(values, mapping)
    difference = witness["fixed_trail"]["left_input"]
    right = [f"{int(a, 16) ^ int(b, 16):08x}" for a, b in zip(left, difference)]
    constant = mapping.get("constant_variable")
    constant_ok = constant is not None and values[constant["variable"]] is constant["value"]
    checks = {
        "constant_variable_matches": constant_ok,
        "decoded_left_input_matches_witness": left == witness["left_input"],
        "derived_right_input_matches_witness": right == witness["right_input"],
        "fixed_trail_input_matches_a0": difference == witness["fixed_trail"]["a"][0],
        "trail_weight_matches_active_sboxes": (
            witness["fixed_trail"]["weight"]
            == 2 * sum(witness["fixed_trail"]["active_sboxes"])
        ),
    }
    if not all(checks.values()):
        raise ValueError(f"Witness mapping check failed: {[k for k, v in checks.items() if not v]}")
    return {
        "decoded_left_input": left,
        "derived_right_input": right,
        "checks": checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--assignment", type=Path, required=True)
    parser.add_argument("--mapping", type=Path, required=True)
    parser.add_argument("--witness", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    values = parse_assignment(args.assignment)
    mapping = json.loads(args.mapping.read_text(encoding="utf-8"))
    witness = json.loads(args.witness.read_text(encoding="utf-8"))
    result = {
        "model": args.model.name,
        "assignment": args.assignment.name,
        "mapping": args.mapping.name,
        "witness": args.witness.name,
        "model_sha256": sha256(args.model),
        "assignment_sha256": sha256(args.assignment),
        "model_check": parse_and_check_model(args.model, values),
        "witness_check": check_witness(values, mapping, witness),
    }
    result["all_checks_pass"] = True
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
