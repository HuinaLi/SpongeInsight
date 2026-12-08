#!/usr/bin/env python3
"""Fetch and checksum the official Xoodyak LWC hash KAT file.

The KAT text is not bundled with this release package because its
redistribution terms were not confirmed from the official submission archive.
This script downloads the NIST-hosted Xoodyak submission ZIP, verifies the
archive SHA-256, extracts the exact KAT member, and verifies the KAT SHA-256.

Standard library only.
"""

import argparse
import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

OFFICIAL_ZIP_URL = (
    "https://csrc.nist.gov/CSRC/media/Projects/lightweight-cryptography/"
    "documents/finalist-round/updated-submissions/xoodyak.zip"
)
OFFICIAL_ZIP_SHA256 = "3d10b23295eeec3b13fff2051f4a4540a922e8313d3a22df3dd8c56b3d84907a"
KAT_MEMBER = "xoodyak/Implementations/crypto_hash/xoodyakround3/LWC_HASH_KAT_256.txt"
KAT_SHA256 = "dc12875027d8d2145a6b58c2ffe78a9ff395e8953d6259328d6e66da8ccd44fb"
KAT_SIZE_BYTES = 1_141_768
USER_AGENT = "SpongeInsight-KAT-verification/1.0"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_dir() -> Path:
    return Path(__file__).resolve().parent


def check_existing(path: Path) -> bool:
    if not path.exists():
        print(f"KAT file is missing: {path}", file=sys.stderr)
        return False
    data = path.read_bytes()
    digest = sha256(data)
    if len(data) != KAT_SIZE_BYTES or digest != KAT_SHA256:
        print(
            "KAT checksum mismatch:\n"
            f"  path: {path}\n"
            f"  size: {len(data)} (expected {KAT_SIZE_BYTES})\n"
            f"  sha256: {digest}\n"
            f"  expected: {KAT_SHA256}",
            file=sys.stderr,
        )
        return False
    print(f"KAT checksum OK: {path}")
    print(f"sha256: {digest}")
    return True


def download_zip() -> bytes:
    request = urllib.request.Request(
        OFFICIAL_ZIP_URL,
        headers={"User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        data = response.read()
    digest = sha256(data)
    if digest != OFFICIAL_ZIP_SHA256:
        raise RuntimeError(
            "Official Xoodyak ZIP checksum mismatch:\n"
            f"  downloaded sha256: {digest}\n"
            f"  expected sha256:   {OFFICIAL_ZIP_SHA256}"
        )
    return data


def extract_kat(zip_bytes: bytes) -> bytes:
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        try:
            data = archive.read(KAT_MEMBER)
        except KeyError as exc:
            raise RuntimeError(f"KAT member not found in official ZIP: {KAT_MEMBER}") from exc
    digest = sha256(data)
    if len(data) != KAT_SIZE_BYTES or digest != KAT_SHA256:
        raise RuntimeError(
            "Extracted KAT checksum mismatch:\n"
            f"  size: {len(data)} (expected {KAT_SIZE_BYTES})\n"
            f"  sha256: {digest}\n"
            f"  expected: {KAT_SHA256}"
        )
    return data


def write_atomically(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_bytes(data)
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch the official Xoodyak LWC hash KAT with SHA-256 checks."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=verify_dir() / "LWC_HASH_KAT_256.txt",
        help="output path for the extracted KAT file",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="only verify an existing output file; do not access the network",
    )
    args = parser.parse_args()

    output = args.output
    if args.check_only:
        return 0 if check_existing(output) else 1

    if output.exists() and check_existing(output):
        return 0

    print(f"Downloading official Xoodyak submission ZIP:")
    print(OFFICIAL_ZIP_URL)
    zip_bytes = download_zip()
    print(f"Official ZIP sha256 OK: {OFFICIAL_ZIP_SHA256}")
    kat = extract_kat(zip_bytes)
    write_atomically(output, kat)
    print(f"Extracted KAT member: {KAT_MEMBER}")
    print(f"KAT sha256 OK: {KAT_SHA256}")
    print(f"Wrote: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
