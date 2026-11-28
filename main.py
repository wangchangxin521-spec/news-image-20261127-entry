#!/usr/bin/env python3
"""Entry point for news-image-20261127.

Copies the pre-built front-page image (entry.png, in this repository)
to $MAKEFUN_OUTPUT_DIR/entry.png and verifies the copy byte for byte.
Standard library only; no network.
"""

import hashlib
import os
import shutil
import sys

MAX_BYTES = 1_048_576  # competition cap: entry.png must be at most 1 MiB


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        sys.exit("entry.png missing from repository")
    if os.path.getsize(source) > MAX_BYTES:
        sys.exit("entry.png exceeds the 1 MiB limit")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        sys.exit("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    if sha256_of(source) != sha256_of(target):
        sys.exit("copy verification failed: sha256 mismatch")
    print("wrote", target, os.path.getsize(target), "bytes",
          sha256_of(target))


if __name__ == "__main__":
    main()
