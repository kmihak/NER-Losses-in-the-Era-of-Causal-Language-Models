# Portable research environment

Build the environment as a Linux image, export it, and copy it to the server. Use **Docker** where a Docker daemon is available, or **Charliecloud** (`ch-image`, `ch-convert`, `ch-run`) on the cluster. The recipe retains the researcher's working `pytorch/pytorch:2.5.1-cuda12.4-cudnn9-devel` base and selected direct package versions from the supplied PEFT export. `uv` installs packages into `/opt/conda`; no host Python environment is needed.

**Status:** this is an adapted build recipe, not a validated training environment. A successful build must pass dependency and offline CPU checks; CUDA must then pass on the target server. No image has been built or A100 check run in this workspace. Dataset acquisition remains standard-library-only (Python 3.9+).

## Files

- `Dockerfile`: one recipe for Docker and `ch-image`, including build checks and an environment inventory.
- `requirements.txt`: retained direct training dependencies. PyTorch/CUDA come from the base image; build constraints protect their installed versions.
- `smoke_test.py`: tiny random causal Llama token classifier; checks LoRA plus head gradients, frozen backbone, ignored labels, causal visibility, and the seqeval API. With `--require-cuda`, also checks visible GPUs and bitsandbytes NF4. No model or data downloads.
- `capture_environment.py`: records Python, installed package versions, recipe hashes, base reference, and UTC time inside the image.
- `download_requirements.sh`: optional extra-package wheel download inside the image, replacing the old server-specific Singularity script.
- `upstream/`: preserve each paper's original dependency specification with URL, commit, license, and file hash; record adaptations separately.
- `locks/`: only for environments actually validated on the target hardware, with their evidence. Currently empty.

Unrelated retrieval, audio, spaCy, TRL/SFT, tuning, and analysis dependencies were removed from the supplied export. `pathlib` is part of Python; Conda's local `file://` build paths cannot be reused on another server. See [adaptation provenance](source-provenance.json).

## 1. Set paths and choose a new environment ID

All commands below use **Bash on Linux** (or WSL with Docker's Linux engine). Start in the code repository, `ner-losses-clm/`. Change storage paths to match your server; keep images, caches, data, and results outside the public code checkout. Use a new ID for every changed recipe or retry.

```bash
set -euo pipefail
export REPO_ROOT="$(pwd -P)"
export ENV_ID=2026-11-03-v1
export TAG="ner-losses-clm:torch2.5.1-cu124-${ENV_ID}"
export ARTIFACTS="$HOME/container-artifacts/$ENV_ID"
test ! -e "$ARTIFACTS"
mkdir -p "$ARTIFACTS"
cp environments/{Dockerfile,requirements.txt,capture_environment.py,smoke_test.py,download_requirements.sh} "$ARTIFACTS/"
sha256sum environments/{Dockerfile,requirements.txt,capture_environment.py,smoke_test.py,download_requirements.sh} > "$ARTIFACTS/recipe.sha256"
```

Builds need network access and substantial disk space, but no GPU. Images target `linux/amd64`; a compatible Linux host, container runtime, and NVIDIA driver are still required. The two available A100s have **40 GB each**, not one shared 80 GB device. Copying a built image preserves its environment; rebuilding a tag may resolve different transitive packages or OS updates. Preserve the archive and its SHA-256. For later rebuilds, record/pin the resolved base digest where the installed builder supports it.

## 2A. Build with Docker

```bash
docker version > "$ARTIFACTS/docker-version.txt"
docker build --platform linux/amd64 \
  --tag "$TAG" --file environments/Dockerfile environments \
  2>&1 | tee "$ARTIFACTS/build.log"
docker image inspect "$TAG" > "$ARTIFACTS/docker-image-inspect.json"
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$ARTIFACTS,dst=/results" \
  "$TAG" \
  /opt/conda/bin/python /opt/ner-losses-clm-env/smoke_test.py \
  --output /results/cpu-smoke.json
```

The build runs `uv pip check` and the CPU smoke check, and saves `build-environment.json`, `installed-constraints.txt`, `base-environment.json`, `base-constraints.txt`, and `build-smoke.json` under `/opt/ner-losses-clm-env/`. The installed constraints are an inventory, **not** a standalone hash-locked replacement for the Conda/OS image. Capture build commands and code commit/dirty state with your validation record. A failed build log is evidence; retry with a new ID.

### Export for another Docker server

```bash
docker image save --output "$ARTIFACTS/${ENV_ID}.docker.tar" "$TAG"
(cd "$ARTIFACTS" && sha256sum "${ENV_ID}.docker.tar" > docker.sha256)
# Copy the archive and docker.sha256 to the destination server, then there:
# cd /path/to/copied/artifacts
# sha256sum --check docker.sha256
# docker image load --input "${ENV_ID}.docker.tar"
```

### Export from Docker for a Charliecloud server

This path does not require Docker on the destination. Export a **fresh, never-run container with no data/cache mounts**. `docker save` above produces a layered archive for `docker load`; `ch-convert -i tar` needs the flattened filesystem from `docker export`.

```bash
container_id="$(docker create "$TAG" bash)"
docker container export --output "$ARTIFACTS/${ENV_ID}.rootfs.tar" "$container_id"
docker container rm "$container_id"
gzip "$ARTIFACTS/${ENV_ID}.rootfs.tar"
(cd "$ARTIFACTS" && sha256sum "${ENV_ID}.rootfs.tar.gz" > rootfs.sha256)
# Copy the archive, rootfs.sha256, and recipe/validation records to the server.
```

On the Charliecloud server, set `ENV_ID` and `ARTIFACTS` to the copied ID/directory, then:

```bash
(cd "$ARTIFACTS" && sha256sum --check rootfs.sha256)
export CH_IMAGE_STORAGE="$HOME/ch-images"
mkdir -p "$CH_IMAGE_STORAGE" "$HOME/ch-run-images"
export RUN_IMAGE="$HOME/ch-run-images/${ENV_ID}-$(hostname -s)"
test ! -e "$RUN_IMAGE"
ch-convert -i tar -o dir "$ARTIFACTS/${ENV_ID}.rootfs.tar.gz" "$RUN_IMAGE"
```

The flattened Docker export loses Docker environment metadata. The Charliecloud run example below therefore supplies Python/cache settings explicitly. Continue at step 3.

## 2B. Build directly on the server with Charliecloud (no Docker)

Load the site's Charliecloud module if required, then run from `ner-losses-clm/` using the settings in step 1. Keep builder storage separate from runnable image directories.

```bash
export CH_IMAGE_STORAGE="$HOME/ch-images"
mkdir -p "$CH_IMAGE_STORAGE" "$HOME/ch-run-images"
ch-image --version > "$ARTIFACTS/charliecloud-version.txt"
ch-image build --tag "$TAG" --file environments/Dockerfile environments \
  2>&1 | tee "$ARTIFACTS/build.log"
ch-image list "$TAG" > "$ARTIFACTS/ch-image-details.txt"

# Export a clean, portable archive BEFORE adding host NVIDIA files.
ch-convert -i ch-image -o tar "$TAG" "$ARTIFACTS/${ENV_ID}.ch.tar.gz"
(cd "$ARTIFACTS" && sha256sum "${ENV_ID}.ch.tar.gz" > charliecloud.sha256)

# Unpack a separate server/node-specific copy for execution.
export RUN_IMAGE="$HOME/ch-run-images/${ENV_ID}-$(hostname -s)"
test ! -e "$RUN_IMAGE"
ch-convert -i ch-image -o dir "$TAG" "$RUN_IMAGE"
```

To copy this environment to another server, transfer `${ENV_ID}.ch.tar.gz` and `charliecloud.sha256`. Verify with `sha256sum --check charliecloud.sha256` from the archive directory, then unpack with `ch-convert -i tar -o dir ARCHIVE NEW_RUN_IMAGE`. Do NVIDIA injection on the destination, not before export. If a site version cannot build the recipe, use the Docker-export route rather than modifying Python on the host.

## 3. Verify on a GPU node

Use a short allocation on your Slurm server; change partition/account flags if your site requires them. This example requests **one** GPU, only for environment checks:

```bash
srun --job-name=ner-env-check --nodes=1 --ntasks=1 \
  --cpus-per-task=4 --mem=8G --gres=gpu:1 --time=00:10:00 --pty bash
```

In the allocated shell, set external storage paths for either runtime:

```bash
set -euo pipefail
export DATA_ROOT="$HOME/ner-study/data"
export RESULTS_ROOT="$HOME/ner-study/results"
export CACHE_ROOT="$HOME/ner-study/cache"
mkdir -p "$DATA_ROOT" "$RESULTS_ROOT" "$CACHE_ROOT"
nvidia-smi > "$ARTIFACTS/nvidia-smi.txt"
```

### Charliecloud

Use the clean run copy prepared above. If a copy has already received another host's NVIDIA files, unpack a fresh one instead. Run `ch-fromhost` on the allocated GPU node where `nvidia-container-cli` is available. It injects host NVIDIA libraries and makes that unpacked copy host-specific; retain the original archive unchanged.

```bash
ch-fromhost --nvidia "$RUN_IMAGE" 2>&1 | tee "$ARTIFACTS/nvidia-injection.log"

ch-run \
  --bind "$REPO_ROOT:/workspace" --bind "$DATA_ROOT:/data" \
  --bind "$RESULTS_ROOT:/results" --bind "$CACHE_ROOT:/cache" \
  --set-env='PATH=/opt/conda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin' \
  --set-env='HF_HOME=/cache/huggingface' --set-env='PYTHONNOUSERSITE=1' \
  --set-env='TOKENIZERS_PARALLELISM=false' \
  --cd /workspace "$RUN_IMAGE" -- \
  /opt/conda/bin/python /opt/ner-losses-clm-env/smoke_test.py \
  --require-cuda --expected-gpus 1 \
  --output "/results/environment-${ENV_ID}-${SLURM_JOB_ID}.json"
```

To run another project command, replace the final Python command, for example with `/opt/conda/bin/python -m unittest discover -s tests -v`. The same mounts expose data at `/data` and output storage at `/results`; acquisition commands must use an explicit `--data-root /data`. No training entry point exists yet. Keep Hugging Face caches/tokens on external private storage; do not put them into images or command-line token values.

### Docker with NVIDIA Container Toolkit

On a GPU host with Docker GPU access, using the same external paths:

```bash
docker run --rm --gpus 'device=0' \
  --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$REPO_ROOT,dst=/workspace" \
  --mount "type=bind,src=$DATA_ROOT,dst=/data" \
  --mount "type=bind,src=$RESULTS_ROOT,dst=/results" \
  --mount "type=bind,src=$CACHE_ROOT,dst=/cache" \
  "$TAG" /opt/conda/bin/python /opt/ner-losses-clm-env/smoke_test.py \
  --require-cuda --expected-gpus 1 \
  --output "/results/environment-${ENV_ID}-docker.json"
```

Replace `device=0` with your allocated GPU ID; do not assume Docker follows Slurm's device visibility. For an authorized two-GPU check, expose the two assigned devices and use `--expected-gpus 2`; memory remains separate per GPU.

Before marking an environment validated, preserve its archive hash, build log/command, image metadata, inventories, server/driver details, GPU smoke output, and code state with the validation record in `locks/`. The synthetic check does not establish pretrained-checkpoint loading, tokenizer compatibility, duplication alignment, partial unmasking, or study span evaluation. Those gates remain mandatory before training, and substantial training still needs an agreed scope and compute budget.

## Optional extra packages

Prefer editing `requirements.txt` and rebuilding under a new environment ID. If testing an extra package first, mount a wheel directory and run the helper **inside** the current image, e.g. with Docker:

```bash
export WHEEL_ROOT="$HOME/ner-study/wheels"
mkdir -p "$WHEEL_ROOT"
docker run --rm --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$REPO_ROOT,dst=/workspace" \
  --mount "type=bind,src=$WHEEL_ROOT,dst=/wheels" \
  "$TAG" bash /opt/ner-losses-clm-env/download_requirements.sh \
  /workspace/environments/requirements-extra.txt /wheels/extra-v1
```

Create `requirements-extra.txt` yourself with the explicit extra dependencies you want to test. The helper requires a new output directory, constrains existing image versions, downloads binary wheels for the container's Python/Linux platform, and records hashes. Source-only packages fail explicitly. Charliecloud can run the same helper with a `/wheels` bind. This downloads files only; it does not change the image. Install extras in a separately built derivative image, run its checks, and record its new inventory/archive. Do not patch completed experiment environments in place.

## Troubleshooting

- **Builder permission denied:** set `CH_IMAGE_STORAGE` to writable site-approved storage. Never use that same directory as the `ch-convert` output; use a new child of `ch-run-images/`.
- **CUDA unavailable / NVML driver mismatch:** compare host `nvidia-smi` and the container smoke output. Re-unpack the clean archive and inject the allocated node's libraries. If injection fails, discard that incomplete run copy and unpack a new one. Do not copy host-injected images between different driver stacks or apply the old blanket `rm libcuda.so*` workaround.
- **Read-only image/cache:** bind writable external `/cache`, `/results`, and `/data` paths. Rebuild for dependency changes.
- **Dependency or smoke failure:** keep the failure log and retry with a new ID. Do not silently upgrade PyTorch or bypass the checks to produce an image labelled validated.

## Command references

Checked against official [uv container guidance](https://docs.astral.sh/uv/guides/integration/docker/), [uv interpreter selection](https://docs.astral.sh/uv/pip/environments/), [Docker save](https://docs.docker.com/reference/cli/docker/image/save/), [Docker export](https://docs.docker.com/reference/cli/docker/container/export/), and Charliecloud's [build](https://charliecloud.io/v0.45.2/ch-image.html), [conversion](https://charliecloud.io/v0.45.2/ch-convert.html), [host injection](https://charliecloud.io/v0.45.2/ch-fromhost.html), and [execution](https://charliecloud.io/v0.45.2/ch-run.html) documentation. Check your server's installed version and site policy; no fixed server driver version is assumed.
