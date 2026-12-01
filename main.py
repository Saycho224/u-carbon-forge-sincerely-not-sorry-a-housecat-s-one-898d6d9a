#!/usr/bin/env python3
"""Copy entry.txt to the make.fun output directory, verified byte-for-byte.

Reads the entry line stored next to this script, writes it to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output), then verifies the copy
by size and SHA-256. Exits non-zero with a clear error on any mismatch.
Standard library only; no subprocess, no network, no dynamic imports.
"""

import hashlib
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_PATH = os.path.join(SCRIPT_DIR, "entry.txt")
DEFAULT_OUTPUT_DIR = "/output"


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def sha256_hex(data):
    """Return the SHA-256 hex digest of bytes."""
    digest = hashlib.sha256()
    digest.update(data)
    return digest.hexdigest()


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    dest_path = os.path.join(output_dir, "entry.txt")

    try:
        with open(SOURCE_PATH, "rb") as source_file:
            content = source_file.read()
    except OSError as error:
        fail("could not read " + SOURCE_PATH + ": " + str(error))

    if not content:
        fail("entry.txt is empty")

    text = content.decode("utf-8", errors="strict")
    if not text.strip():
        fail("entry.txt contains only whitespace")
    if not 1 <= len(text) <= 200:
        fail("entry.txt is %d characters, outside the 1-200 gate" % len(text))

    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as error:
        fail("could not create output directory " + output_dir + ": " + str(error))

    if os.path.abspath(dest_path) == os.path.abspath(SOURCE_PATH):
        fail("output path must differ from the source entry.txt")

    try:
        with open(dest_path, "wb") as dest_file:
            dest_file.write(content)
            dest_file.flush()
            os.fsync(dest_file.fileno())
    except OSError as error:
        fail("could not write " + dest_path + ": " + str(error))

    try:
        with open(dest_path, "rb") as check_file:
            copied = check_file.read()
    except OSError as error:
        fail("could not re-read " + dest_path + ": " + str(error))

    if len(copied) != len(content):
        fail(
            "size mismatch: expected %d bytes, got %d bytes"
            % (len(content), len(copied))
        )

    expected_hash = sha256_hex(content)
    actual_hash = sha256_hex(copied)
    if actual_hash != expected_hash:
        fail(
            "sha256 mismatch: expected %s, got %s" % (expected_hash, actual_hash)
        )

    print("OK: entry.txt copied to " + dest_path)
    print("size: %d bytes" % len(copied))
    print("sha256: " + actual_hash)


if __name__ == "__main__":
    main()
