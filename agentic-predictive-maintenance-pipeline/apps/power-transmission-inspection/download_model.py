#!/usr/bin/env python3
# SPDX-FileCopyrightText: (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Download the insulator defect detector and verify its size and SHA-256."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import tempfile
import urllib.request

REPOSITORY = "johyeongseob/apm-power-transmission-inspection"
REVISION = "bedc862198ced4806c6b116e4931bfedbf8fbe9c"
ARTIFACTS = {
    "model.xml": (656695, "0f6ba24e8c6e1d2b7b06e9cd9b2e389d2b32e7dda0b256a561c30c8741550a0b"),
    "model.bin": (108230334, "983db0f407323b521d6b5040fc761af2d9f6b98b2d312c7c2c3285492c869de3"),
}


def verify(path, size, checksum):
    """Reject a missing, truncated, or modified file."""
    if not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Missing file or unexpected size: {path.name}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"SHA-256 mismatch: {path.name}")


def fetch(name, target, source_dir=None):
    """Copy one artifact from a local directory or download it from Hugging Face."""
    if source_dir is not None:
        shutil.copyfile(Path(source_dir) / name, target)
        return
    url = f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/{name}"
    with urllib.request.urlopen(url, timeout=60) as response, target.open("wb") as stream:
        shutil.copyfileobj(response, stream)


def install_model(destination, source_dir=None):
    """Reuse a valid model, or install one only after every file is verified."""
    destination = Path(destination)
    if destination.exists():
        for name, expected in ARTIFACTS.items():
            verify(destination / name, *expected)
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".install-", dir=destination.parent) as temporary:
        staged = Path(temporary) / destination.name
        staged.mkdir(mode=0o755)
        for name, expected in ARTIFACTS.items():
            fetch(name, staged / name, source_dir)
            verify(staged / name, *expected)
            (staged / name).chmod(0o644)
        os.rename(staged, destination)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-dir", type=Path, help="Install from a local directory instead")
    args = parser.parse_args()
    try:
        installed = install_model(
            Path(__file__).resolve().parent / "models" / "detector", args.from_dir)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Detector preparation failed: {error}") from error
    print(f"Verified detector: {installed}")
