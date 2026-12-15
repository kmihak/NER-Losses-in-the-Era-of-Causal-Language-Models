# NER Losses in the Era of Causal Language Models

This project investigates how loss functions and access to right context affect named entity recognition (NER) with decoder-only language models. The planned training stack is PyTorch, Hugging Face Transformers, and PEFT. Backbone adaptation always uses LoRA, with the task head trained alongside the adapters.

The available cluster allocation is **two NVIDIA A100 GPUs with 40 GB memory each**. Full-parameter backbone fine-tuning and full causal-mask removal are excluded. Candidate attention conditions are causal single-input, partial unmasking, and JPT-style input duplication under a shared classifier.

## Current state

Dataset acquisition and initial raw-data checks are implemented. Training, preprocessing, loss implementations, dependency locks, and manuscript results are not implemented yet. There are no measured model results or supported conclusions about which loss is best.

- NCBI Disease: original train/development/test ZIPs acquired with SHA-256 hashes. Training input has a duplicate document ID and one span-surface mismatch requiring an explicit preprocessing policy.
- BC5CDR: original archive acquired at a fixed repository commit. Gold PubTator splits pass the current document-ID and mention-offset checks; this does not establish training readiness.
- DisTEMIST: versioned source and CC BY 4.0 notice identified; download and annotation handling remain pending.
- bioCRONER: private, unpublished researcher corpus; the researcher will add it manually.
- OntoNotes 5.0 and ACE2005: awaiting authorized access.
- CoNLL03 and GENIA: release/access verification pending.

See the [dataset registry](data/registry.csv), [data workflow](data/README.md), and [current audit](data/manifests/pilot-audit-2026-11-02-v2.json). All original archives and the existing bibliography are preserved.

## Existing directory structure

The following layout exists after the initial setup. Empty implementation directories are scaffolding, not completed features.

```text
NER-Losses-in-the-Era-of-Causal-Language-Models/
├── .gitignore
├── AGENTS.md
├── README.md
├── PERSONAL_TODO.md
├── RESEARCH_DECISIONS.md
├── bibliography/
│   └── Exported Items 1 .bib
├── manuscript/
│   ├── sections/
│   ├── figures/                 # publication figures as PDF
│   └── tables/                  # generated LaTeX tables
├── ner-losses-clm/              # intended standalone GitHub code repository
│   ├── .gitignore
│   ├── AGENTS.md
│   ├── README.md
│   ├── configs/
│   │   ├── datasets/            # pinned acquisition configurations
│   │   ├── models/
│   │   ├── losses/
│   │   ├── attention/
│   │   └── experiments/
│   ├── environments/
│   │   ├── README.md
│   │   ├── Dockerfile          # shared Docker / Charliecloud image recipe
│   │   ├── requirements.txt    # selected direct training dependencies
│   │   ├── smoke_test.py       # synthetic environment check, not an experiment
│   │   ├── upstream/
│   │   └── locks/
│   ├── src/ner_losses_clm/
│   │   ├── data/
│   │   ├── losses/
│   │   ├── models/
│   │   ├── training/
│   │   ├── evaluation/
│   │   └── provenance/
│   ├── scripts/                # gather_dataset.py and audit_pubtator.py
│   ├── tests/                  # offline data-tool checks
│   └── docs/
│       └── protocol.md
├── data/
│   ├── README.md
│   ├── registry.csv
│   ├── raw/                    # ignored by Git; unchanged source archives
│   │   ├── ncbi-disease/source-reviewed-2026-11-02/
│   │   └── bc5cdr/jh-corpus-dd0b3165/
│   ├── manifests/              # provenance and aggregate audit reports
│   ├── splits/                 # future versioned split-ID records
│   └── processed/              # future derived data; ignored by Git
├── results/
│   ├── README.md
│   ├── experiment-log.jsonl    # empty until real experiments begin
│   ├── runs/                   # local run outputs; ignored by Git
│   └── summaries/
├── images/                     # working graphics
└── presentations/
```

Manuscript LaTeX sources belong in `manuscript/`; no draft manuscript has been created. The code directory has not been initialized or published as a Git repository. A `pyproject.toml` and environment locks will be added after dependency compatibility is tested.

## Portable container environment

Research environments are packaged as exportable Linux images. The [environment README](ner-losses-clm/environments/README.md) explains how to build with Docker or directly with Charliecloud on the server, export and copy clean images, add the target node's NVIDIA libraries, and run a short GPU check. The recipe adapts the supplied PyTorch 2.5.1 / CUDA 12.4 environment using `uv`; image-build and A100 validation are pending. Data, model caches, credentials, checkpoints, and results remain in external mounted storage.

## Start with dataset verification

The data tools need Python 3.9+ and no third-party packages. From the workspace root on Windows:

```powershell
py -3 ner-losses-clm/scripts/gather_dataset.py --config ner-losses-clm/configs/datasets/ncbi-disease.download.json --data-root data --verify
py -3 ner-losses-clm/scripts/gather_dataset.py --config ner-losses-clm/configs/datasets/bc5cdr.download.json --data-root data --verify
```

On the cluster, use `python3` instead of `py -3`. To acquire a missing snapshot, use `--download` instead of `--verify`. Omitting both flags only shows the plan and makes no changes. Downloads refuse to overwrite existing snapshots and check the recorded SHA-256 pins.

Run the audit without changing source files:

```powershell
py -3 ner-losses-clm/scripts/audit_pubtator.py --config ner-losses-clm/configs/datasets/ncbi-disease.download.json ner-losses-clm/configs/datasets/bc5cdr.download.json --data-root data
py -3 -m unittest discover -s ner-losses-clm/tests -v
```

The combined audit currently exits with status 1 because it flags the NCBI training inputs. This is a data finding, not a failed download. Optional `--output <new-file.json>` saves a fresh report without replacing existing evidence. An audit compares declared PubTator files only; it does not convert them to BIO labels or certify all annotation structures.

## Recommended order of work

1. Review the existing raw-data findings. Define NCBI duplicate/offset handling and BC5CDR gold-file selection before preprocessing.
2. Create a versioned span-preserving intermediate representation, split-ID manifests, and conversion reports. Preserve source annotation types even when mapping them to a shared task label.
3. Verify token/subword alignment and entity-span evaluation, then create a small smoke-test subset from training data only.
4. Select a model and validate one PyTorch/Transformers/PEFT environment on the cluster. Keep historical paper environments separate.
5. Run a LoRA + cross-entropy baseline; then compare losses and right-context methods with equal development-set tuning budgets.
6. Add other datasets after their provenance, access, and annotation handling are resolved.

The candidate losses are cross-entropy, weighted cross-entropy, focal, soft Dice, a separately defined Li-style Dice variant, and Tversky. Exact equations and reductions must be fixed before running comparisons. A Dice coefficient and its complementary loss are not independent experimental methods without a distinct definition.

## Reproducibility and writing

Every run must have a unique ID, resolved settings, code state, dependency environment, dataset/split hashes, model/tokenizer revisions, seeds, predictions, metrics, checkpoint selection rule, and resource measurements. Keep training-derived class weights and tuning decisions separate from the test set.

Each manuscript claim must point to verified source evidence or completed run artifacts. Generate PDF figures and LaTeX tables from recorded results. Do not turn hypotheses or literature findings into claims about this project's results.

Use [AGENTS.md](AGENTS.md) for durable research rules, [RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md) for scientific decisions, and [PERSONAL_TODO.md](PERSONAL_TODO.md) for researcher-owned tasks. When working inside the standalone code directory, also follow its local instructions. New Codex tasks should name the relevant dataset snapshot/configuration and expected validation outcome.

## Source starting points

- [Original NCBI Disease corpus and downloads](https://www.ncbi.nlm.nih.gov/CBBresearch/Dogan/DISEASE/) and [public-domain notice](https://www.ncbi.nlm.nih.gov/CBBresearch/Dogan/DISEASE/disclaimer.html).
- [BC5CDR repository](https://github.com/JHnlp/BioCreative-V-CDR-Corpus); revision `dd0b3165a94338874979a2a8aaedf74b67466b9c`. Its downloaded archive contains the public-domain notice at `CDR_Data/README.txt`.
- [DisTEMIST source record](https://zenodo.org/records/7614764), reached from the [task website](https://temu.bsc.es/distemist/).
- [OntoNotes 5.0 catalog](https://catalog.ldc.upenn.edu/LDC2013T19) and [ACE2005 catalog](https://catalog.ldc.upenn.edu/LDC2006T06).
- The research bibliography is the original export in `bibliography/`. Additional references require verification before being added.
