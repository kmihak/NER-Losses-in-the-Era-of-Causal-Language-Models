#!/usr/bin/env python3
"""Record a container's package inventory without collecting tokens or user text."""

import argparse
from datetime import datetime, timezone
import hashlib
from importlib import metadata
import json
from pathlib import Path
import platform
import re
import sys


def normalized(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--constraints", type=Path, required=True)
    parser.add_argument("--protect-base", action="store_true")
    parser.add_argument("--base-image", required=True)
    args = parser.parse_args()
    packages = dict(sorted(
        (normalized(dist.metadata["Name"]), dist.version)
        for dist in metadata.distributions() if dist.metadata["Name"]
    ))
    protected = {"torch", "torchvision", "torchaudio", "triton"}
    selected = {
        name: version for name, version in packages.items()
        if not args.protect_base or name in protected or name.startswith("nvidia-")
    }
    if args.protect_base and "torch" not in selected:
        raise RuntimeError("Expected PyTorch in the supplied base image")
    recipe_dir = Path(__file__).resolve().parent
    hashes = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(recipe_dir.iterdir())
        if path.is_file() and (path.name == "Dockerfile" or path.suffix in {".py", ".sh", ".txt"})
        and path.name not in {"base-constraints.txt", "installed-constraints.txt"}
    }
    report = {
        "schema_version": 1,
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "base_image_reference": args.base_image,
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "packages": packages,
        "recipe_sha256": hashes,
        "status": "inventory_only_not_a_validated_training_lock",
    }
    # A new image/run should use fresh output paths, rather than replace evidence.
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2, sort_keys=True)
        output.write("\n")
    with args.constraints.open("x", encoding="utf-8") as output:
        output.write("# Installed versions; base Conda/OS packages still require the image.\n")
        for name, version in selected.items():
            output.write(f"{name}=={version}\n")


if __name__ == "__main__":
    main()
