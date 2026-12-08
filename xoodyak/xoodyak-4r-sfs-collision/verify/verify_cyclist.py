#!/usr/bin/env python3
"""Verify Xoodyak/Cyclist hash KATs and 4-round SFS collision witnesses.

Standard library only. The implementation follows Algorithms 2-3 of the
Xoodyak v1 specification (May 2021). In hash mode, R_hash = 16 bytes.
"""

import argparse
import copy
import json
from pathlib import Path

MASK32 = (1 << 32) - 1
ROUND_CONSTANTS = [
    0x058, 0x038, 0x3C0, 0x0D0, 0x120, 0x014,
    0x060, 0x02C, 0x380, 0x0F0, 0x1A0, 0x012,
]
STATE_BYTES = 48
RATE_BYTES = 16


def rol32(value, count):
    count %= 32
    return ((value << count) | (value >> ((32 - count) % 32))) & MASK32


def xoodoo_round(state, rc):
    a = [list(state[4 * y:4 * y + 4]) for y in range(3)]
    parity = [a[0][x] ^ a[1][x] ^ a[2][x] for x in range(4)]
    e = [rol32(parity[(x - 1) % 4], 5) ^ rol32(parity[(x - 1) % 4], 14)
         for x in range(4)]
    for y in range(3):
        for x in range(4):
            a[y][x] ^= e[x]
    a[0][0] ^= rc
    a[1] = [a[1][(x - 1) % 4] for x in range(4)]
    a[2] = [rol32(a[2][x], 11) for x in range(4)]
    columns = [[a[y][x] for y in range(3)] for x in range(4)]
    for x in range(4):
        p, q, r = columns[x]
        columns[x] = [p ^ ((~q) & r), q ^ ((~r) & p), r ^ ((~p) & q)]
    for x in range(4):
        for y in range(3):
            a[y][x] = columns[x][y] & MASK32
    a[1] = [rol32(a[1][x], 1) for x in range(4)]
    a[2] = [rol32(a[2][(x - 2) % 4], 8) for x in range(4)]
    return [a[y][x] for y in range(3) for x in range(4)]


def xoodoo_permute(state_bytes, rounds=12, start_round=0):
    if len(state_bytes) != STATE_BYTES:
        raise ValueError("Xoodoo state must contain exactly 48 bytes")
    lanes = [int.from_bytes(state_bytes[4 * i:4 * i + 4], "little") for i in range(12)]
    for index in range(start_round, start_round + rounds):
        lanes = xoodoo_round(lanes, ROUND_CONSTANTS[index])
    return b"".join(lane.to_bytes(4, "little") for lane in lanes)


class CyclistHash:
    """Cyclist in hash mode, with selectable Xoodoo prefix rounds."""

    def __init__(self, rounds=12, start_round=0, initial_state=None):
        self.rounds = rounds
        self.start_round = start_round
        self.state = bytes(STATE_BYTES) if initial_state is None else bytes(initial_state)
        if len(self.state) != STATE_BYTES:
            raise ValueError("Initial state must contain exactly 48 bytes")
        self.phase = "up"

    def clone(self):
        return copy.deepcopy(self)

    def down(self, block, color=0):
        if len(block) > RATE_BYTES:
            raise ValueError("Down block exceeds the hash rate")
        mutable = bytearray(self.state)
        for index, value in enumerate(block):
            mutable[index] ^= value
        mutable[len(block)] ^= 0x01
        mutable[-1] ^= color & 0x01
        self.state = bytes(mutable)
        self.phase = "down"

    def up(self, length, color=0):
        # In hash mode Cyclist ignores Cu; it is used only in keyed mode.
        del color
        self.state = xoodoo_permute(self.state, self.rounds, self.start_round)
        self.phase = "up"
        return self.state[:length]

    def absorb(self, message):
        offset = 0
        first = True
        # do-while is intentional: Split(empty, 16) returns one empty block.
        while first or offset < len(message):
            if self.phase != "up":
                self.up(0, 0)
            block = message[offset:offset + RATE_BYTES]
            self.down(block, 0x01 if first else 0x00)
            first = False
            offset += len(block)
        return self

    def squeeze(self, length):
        output = bytearray()
        output.extend(self.up(min(length, RATE_BYTES), 0x40))
        while len(output) < length:
            self.down(b"", 0)
            output.extend(self.up(min(length - len(output), RATE_BYTES), 0))
        return bytes(output)


def xoodyak_hash(message, rounds=12, start_round=0):
    cyclist = CyclistHash(rounds=rounds, start_round=start_round)
    cyclist.absorb(message)
    return cyclist.squeeze(32)


def parse_kat(path):
    entries = []
    current = {}
    for raw_line in path.read_text(encoding="ascii").splitlines():
        line = raw_line.strip()
        if not line:
            if current:
                entries.append(current)
                current = {}
            continue
        key, separator, value = raw_line.partition("=")
        key = key.strip()
        value = value.strip()
        if not separator or key not in {"Count", "Msg", "MD"}:
            raise ValueError(f"Unsupported KAT line: {raw_line!r}")
        current[key] = value
    if current:
        entries.append(current)
    if not entries:
        raise ValueError("KAT file contains no vectors")
    return entries


def run_kat(path):
    failures = []
    entries = parse_kat(path)
    for entry in entries:
        message = bytes.fromhex(entry["Msg"])
        expected = bytes.fromhex(entry["MD"])
        actual = xoodyak_hash(message)
        if actual != expected:
            failures.append({
                "count": int(entry["Count"]),
                "message_length": len(message),
                "expected": expected.hex(),
                "actual": actual.hex(),
            })
    boundary = {}
    for entry in entries:
        length = len(bytes.fromhex(entry["Msg"]))
        if length in {0, 15, 16, 17, 31, 32, 33}:
            boundary[str(length)] = {
                "count": int(entry["Count"]),
                "digest": entry["MD"].lower(),
            }
    result = {
        "kat_file": path.name,
        "kat_source": "NIST finalist-round updated Xoodyak submission, xoodyakround3/LWC_HASH_KAT_256.txt",
        "permutation_rounds": 12,
        "start_round": 0,
        "digest_bytes": 32,
        "vectors_tested": len(entries),
        "failures": failures,
        "all_kat_pass": not failures,
        "empty_and_block_boundary_vectors": boundary,
    }
    if failures:
        raise ValueError(f"KAT failed for {len(failures)} vectors; first failure: {failures[0]}")
    return result


def lanes_to_bytes(lanes):
    if len(lanes) != 12:
        raise ValueError("Witness state must contain exactly 12 lanes")
    return b"".join(int(lane, 16).to_bytes(4, "little") for lane in lanes)


def verify_witness(witness_path):
    witness = json.loads(witness_path.read_text(encoding="utf-8"))
    if witness.get("mode") != "fixed" or witness.get("rounds") != 4:
        raise ValueError("Expected a fixed-trail four-round witness")
    left_state = lanes_to_bytes(witness["left_input"])
    right_state = lanes_to_bytes(witness["right_input"])
    if left_state[RATE_BYTES:] != right_state[RATE_BYTES:]:
        raise ValueError("Witness input capacity differs")
    if left_state[:RATE_BYTES] == right_state[:RATE_BYTES]:
        raise ValueError("Witness input rate difference is zero")

    # Choose a common 48-byte initial state so that Down(M0, 1) reconstructs
    # the witness state exactly. A full first block also XORs 0x01 into byte 16
    # and the hash-domain bit into byte 47, so cancel both bits in the IV.
    common_initial = bytearray(left_state)
    common_initial[:RATE_BYTES] = bytes(RATE_BYTES)
    common_initial[RATE_BYTES] ^= 0x01
    common_initial[-1] ^= 0x01
    common_initial = bytes(common_initial)
    left_after_first_up = xoodoo_permute(left_state, rounds=4, start_round=0)
    right_after_first_up = xoodoo_permute(right_state, rounds=4, start_round=0)
    if left_after_first_up[RATE_BYTES:] != right_after_first_up[RATE_BYTES:]:
        raise ValueError("Capacity difference after the first Up is nonzero")
    left_second = bytes(RATE_BYTES)
    right_second = bytes(a ^ b for a, b in zip(
        left_after_first_up[:RATE_BYTES], right_after_first_up[:RATE_BYTES]))
    left_message = left_state[:RATE_BYTES] + left_second
    right_message = right_state[:RATE_BYTES] + right_second

    left = CyclistHash(rounds=4, start_round=0, initial_state=common_initial)
    right = CyclistHash(rounds=4, start_round=0, initial_state=common_initial)
    left.absorb(left_message)
    right.absorb(right_message)
    left_merged = left.state
    right_merged = right.state
    left_digest = left.squeeze(32)
    right_digest = right.squeeze(32)

    checks = {
        "common_initial_state": left_state[RATE_BYTES:] == right_state[RATE_BYTES:],
        "distinct_messages": left_message != right_message,
        "input_capacity_difference_zero": left_state[RATE_BYTES:] == right_state[RATE_BYTES:],
        "first_up_capacity_difference_zero": left_after_first_up[RATE_BYTES:] == right_after_first_up[RATE_BYTES:],
        "second_absorption_merges_full_state": left_merged == right_merged,
        "same_256_bit_cyclist_digest": left_digest == right_digest,
    }
    simplified_path = witness_path.parent / "verification.json"
    simplified_match = None
    if simplified_path.is_file():
        simplified = json.loads(simplified_path.read_text(encoding="utf-8"))
        simplified_match = simplified.get("common_32_byte_output_hex", "").lower() == left_digest.hex()
    result = {
        "mode": "Cyclist hash mode",
        "specification": "Xoodyak v1, Algorithms 2-3; R_hash=16 bytes",
        "permutation_rounds": 4,
        "start_round": 0,
        "round_constants_hex": [f"{value:04x}" for value in ROUND_CONSTANTS[:4]],
        "state_encoding": "12 uint32 lanes, little-endian lane serialization, lanes 0..11",
        "absorb_calls": "one Absorb(message) per side, followed by one Squeeze(32)",
        "common_initial_state_hex": common_initial.hex(),
        "left_message_hex": left_message.hex(),
        "right_message_hex": right_message.hex(),
        "left_first_block_hex": left_state[:RATE_BYTES].hex(),
        "right_first_block_hex": right_state[:RATE_BYTES].hex(),
        "left_second_block_hex": left_second.hex(),
        "right_second_block_hex": right_second.hex(),
        "left_after_first_up_hex": left_after_first_up.hex(),
        "right_after_first_up_hex": right_after_first_up.hex(),
        "left_state_after_second_down_hex": left_merged.hex(),
        "right_state_after_second_down_hex": right_merged.hex(),
        "left_digest_hex": left_digest.hex(),
        "right_digest_hex": right_digest.hex(),
        "common_digest_hex": left_digest.hex() if left_digest == right_digest else None,
        "matches_existing_reduced_output": simplified_match,
        "active_sboxes_per_round": witness["fixed_trail"]["active_sboxes"],
        "trail_weight_two_per_active_sbox": witness["fixed_trail"]["weight"],
        "checks": checks,
        "all_checks_pass": all(checks.values()),
    }
    if not result["all_checks_pass"]:
        raise ValueError(f"Cyclist verification failed: {[k for k, v in checks.items() if not v]}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kat", type=Path, help="Official LWC_HASH_KAT_256.txt")
    parser.add_argument("--kat-output", type=Path)
    parser.add_argument("--witness", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.kat and not args.witness:
        parser.error("Provide --kat and/or --witness")
    summary = {}
    if args.kat:
        summary["kat"] = run_kat(args.kat)
        if args.kat_output:
            args.kat_output.write_text(json.dumps(summary["kat"], indent=2) + "\n", encoding="utf-8")
    if args.witness:
        summary["witness"] = verify_witness(args.witness)
        if args.output:
            args.output.write_text(json.dumps(summary["witness"], indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
