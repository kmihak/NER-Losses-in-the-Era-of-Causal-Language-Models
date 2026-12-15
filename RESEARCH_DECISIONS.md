# Research decisions

## 2026-11-02 — Hardware, adaptation, and dataset availability

Source: direct researcher answers in the project chat.

| Item | Recorded decision | Consequence |
| --- | --- | --- |
| Hardware | Cluster allocation includes two NVIDIA A100 GPUs with 40 GB memory each. | Plan memory per device; measure actual runtime and memory before scaling. |
| Adaptation | Always use LoRA. | Freeze backbone parameters and train adapters plus the task head; no full-parameter backbone fine-tuning. |
| Attention | The researcher explicitly excludes full unmasking. | Remove full causal-mask removal from the candidate grid. Partial unmasking remains a candidate alongside causal attention and JPT-style duplication. |
| bioCRONER | Private researcher-owned corpus; its publication is in preparation. The researcher will add it manually. | No automatic acquisition or public release. Schema, version, split details, and sharing terms remain pending. |
| OntoNotes 5.0 | No current access. | Personal access task; exclude from runnable grids until supplied. |
| ACE2005 | No current access. | Personal access task; exclude from runnable grids until supplied. |

LoRA controls which parameters are trained; unmasking controls attention visibility. These are separate choices. Full unmasking is excluded here because the researcher requested it, without asserting that its resource cost has been measured or that it implies full-parameter training.

The earlier chat proposal included full unmasking; this decision supersedes that condition. No training results or dependency compatibility have been established.

## Pending implementation choices

- Initial GPU-hour budget, scheduler, job limits, storage, and environment.
- Exact pretrained checkpoints and pinned model/tokenizer revisions.
- Pilot datasets, verified data releases, and preprocessing/split definitions.
- Exact loss variants, partial-unmasking layer configurations, and equal tuning budgets.
- Validated PyTorch/Transformers/PEFT environment and upstream dependency snapshots.

Researcher-owned follow-up tasks are tracked in PERSONAL_TODO.md.

## 2026-11-02 — Begin dataset acquisition and document the actual layout

- Gather NCBI Disease and BC5CDR first, preserving original archives and splits. Their download configurations pin observed SHA-256 hashes; BC5CDR is also pinned to repository commit `dd0b3165a94338874979a2a8aaedf74b67466b9c`.
- Raw acquisition does not imply training readiness. NCBI training repeats PMID `8528200` and the current audit finds one span-surface mismatch. Define explicit derived-data handling before preprocessing; leave originals untouched.
- BC5CDR's archive README supplies an explicit public-domain notice. Only the three declared gold PubTator files are audit inputs; DNorm/tmChem outputs are not gold labels.
- Use `data/manifests/pilot-audit-2026-11-02-v2.json` as the current basic audit. The first report is superseded because its parser merged repeated document text by ID; version 2 checks occurrences independently.
- DisTEMIST source record `10.5281/zenodo.7614764` and its CC BY 4.0 statement were verified, but its data has not been acquired. CoNLL03 and GENIA need further source/access/release verification.
- Create the README and directory scaffold without claiming that training code, environment locks, processed data, or manuscript results exist. Keep the original bibliography export unchanged.

## 2026-11-03 — Exportable container environments

Source: direct researcher request and supplied local `start-bioner-corpus` environment files.

- Package the shared study environment as a Linux image that can be exported and copied to compatible servers, with Docker and Charliecloud build/run instructions in `ner-losses-clm/environments/`.
- Retain the supplied PyTorch 2.5.1 / CUDA 12.4 base and selected direct training-package versions as a candidate. Use `uv` for installation, protect inherited PyTorch/CUDA package versions, and record the actual installed environment. This is not a claim of reproduced training or a validated lock.
- Export clean images before Charliecloud host NVIDIA injection. Validate each target runtime and preserve image/archive hashes and validation evidence. Keep private data, credentials, caches, large models, and container archives external to the public code repository.
- Remove unrelated application dependencies and server-specific paths; keep paper-specific reproduction environments separate. No experiment conditions, training budget, or scientific hypotheses changed, and no training was launched.
