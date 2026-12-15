# NER losses with decoder-only language models

Code for a planned controlled study of loss functions and right-context access in NER using PyTorch, Transformers, and PEFT. Backbone adaptation must use LoRA; full-parameter backbone fine-tuning and full unmasking are excluded. Hardware available to the study: two A100 40 GB GPUs.

## Implemented

- `scripts/gather_dataset.py`: plan, download, or verify immutable public ZIP snapshots using Python's standard library.
- `configs/datasets/*.download.json`: source URLs, fixed BC5CDR revision, observed SHA-256 pins, and exact gold PubTator members.
- `scripts/audit_pubtator.py`: verify local archives and report original split IDs, source-label counts, and mention-offset agreement without altering raw inputs.
- `tests/test_data_tools.py`: offline checks for preservation, tampering, checksum mismatch, invalid responses, path components, and record-level offset handling.

Training and preprocessing are not implemented. Empty `src/` and experiment configuration directories reserve locations for future work. A portable environment recipe is available; no training dependency lock has been validated, and no model scores are available.

## Container environment

See [environments/README.md](environments/README.md) for Docker and Charliecloud image builds, export/copy/import steps, Slurm GPU checks, and external data/cache mounts. The adapted recipe uses the supplied PyTorch 2.5.1 / CUDA 12.4 base with `uv` and records installed versions. Build and A100 runtime validation are pending; the synthetic check is not a training result.

## Usage

Run from this directory on the cluster with Python 3.9+; on Windows use `py -3` instead of `python3`.

```bash
# Plan only; no network or writes.
python3 scripts/gather_dataset.py --config configs/datasets/ncbi-disease.download.json --data-root ../data

# Verify an acquired snapshot offline.
python3 scripts/gather_dataset.py --config configs/datasets/ncbi-disease.download.json --data-root ../data --verify

# Download a missing snapshot; refuses existing destinations.
python3 scripts/gather_dataset.py --config configs/datasets/ncbi-disease.download.json --data-root ../data --download

# Audit both pilot datasets; currently flags NCBI source anomalies with exit status 1.
python3 scripts/audit_pubtator.py --config configs/datasets/ncbi-disease.download.json configs/datasets/bc5cdr.download.json --data-root ../data

# Run offline tests.
python3 -m unittest discover -s tests -v
```

The data root is an explicit argument and may be any appropriate local/cluster storage directory. It contains `raw/` and `manifests/`; the tools do not depend on manuscript files or a particular parent-directory name. To verify an existing cluster copy, transfer its acquisition manifest along with the original archive files. A new `--download` creates a new acquisition manifest describing that retrieval.

## Layout

- `src/ner_losses_clm/`: future data, losses, models, training, evaluation, and provenance modules.
- `configs/`: dataset, model, loss, attention, and experiment configurations.
- `environments/upstream/`: future paper-specific requirement snapshots.
- `environments/Dockerfile`: shared Docker/Charliecloud environment recipe and smoke checks; see the environment README.
- `environments/locks/`: future tested shared-environment locks.
- `docs/protocol.md`: scientific design and implementation gates.
- `scripts/` and `tests/`: implemented data tooling and checks.

Keep corpora, checkpoints, credentials, and run predictions out of this intended public code repository. bioCRONER is private and manually supplied. OntoNotes 5.0 and ACE2005 require authorized access. No Git repository or remote has been initialized here, and a project code license has not been selected.
