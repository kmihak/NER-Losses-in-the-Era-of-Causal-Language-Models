#!/usr/bin/env bash
# Run INSIDE the project image with /wheels bound to external storage.
# Optional extras only; copying the image needs no wheel download.
set -euo pipefail

if [[ $# -ne 2 ]]; then
    printf 'Usage (inside image): bash download_requirements.sh REQUIREMENTS NEW_WHEEL_DIRECTORY\n' >&2
    exit 2
fi

requirements=$1
wheel_dir=$2
constraints=/opt/ner-losses-clm-env/installed-constraints.txt
[[ -f "$requirements" ]] || { printf 'Missing requirements: %s\n' "$requirements" >&2; exit 2; }
[[ -f "$constraints" ]] || { printf 'Run this helper inside the project image.\n' >&2; exit 2; }
[[ ! -e "$wheel_dir" ]] || { printf 'Refusing an existing destination: %s\n' "$wheel_dir" >&2; exit 2; }
mkdir -p -- "$wheel_dir"

# pip supplies download; uv supplies installation in the Dockerfile.
# Fail on source-only extras rather than leave hidden offline build dependencies.
/opt/conda/bin/python -m pip download \
    --only-binary=:all: --constraint "$constraints" \
    --requirement "$requirements" --dest "$wheel_dir"
cp -- "$requirements" "$wheel_dir/requirements-requested.txt"
cp -- "$constraints" "$wheel_dir/image-constraints.txt"
(
    cd -- "$wheel_dir"
    sha256sum -- *.whl requirements-requested.txt image-constraints.txt > SHA256SUMS
)
printf 'Downloaded wheels to %s; rebuild and validate a new image before study use.\n' "$wheel_dir"
