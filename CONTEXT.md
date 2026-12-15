# Change context

## 2026-11-03 — Research framing and literature review

- Reviewed the project and manuscript guidelines, current protocol/scaffolding, data registry and existing aggregate audit, empty results log, and all five original bibliography entries. Checked relevant claims against primary-source publication pages and paper passages; this was a targeted review, not an exhaustive novelty search or reproduction.
- Added the previously absent PLAN.md with proposed loss-by-context hypotheses, conditional contributions, a source/evidence table, staged empirical next steps, alternative directions, and current weak spots. Its proposals do not approve a run grid, GPU-hour allocation, or new scientific decisions; RESEARCH_DECISIONS.md and existing fixed constraints are unchanged.
- Identified that JPT already combines LoRA, duplication, weighted CE, and focal loss. The proposed distinguishing question is a fixed-classifier loss-by-context interaction study with diagnostic and resource evidence, not first use of that combination.
- Added four verified references in a separate versioned bibliography supplement and appended unchecked reading tasks to PERSONAL_TODO.md, plus a reminder to review the existing JPT appendix. Existing personal tasks and their status were preserved.
- Distinguished O/background imbalance, semantic-type imbalance, and lexical support. The current audit does not yet measure the final processed-token class distribution. No new corpus statistics or model measurements were generated.
- Validation: checked the new bibliography fields/keys and local references, preserved existing TODO/context content, and confirmed the original bibliography SHA-256 remained `2ae419125fda700a208aa6d3ec5fd509a58b17d8b44c4e26ab62b3aa04ba93db`. No training or code changes, data acquisition, manuscript results, corpus upload, or publication occurred.

## 2026-11-03 — Portable Docker and Charliecloud environments

Adapted the researcher-supplied `start-bioner-corpus/README.md`, `download_requirements.sh`, and `peft/` recipes into `ner-losses-clm/environments/`. Originals in Downloads were treated as reference inputs and were not modified. Their SHA-256 hashes and adaptation details are recorded in `environments/source-provenance.json`.

### Changes

- Added one Dockerfile for Docker and Charliecloud using the supplied PyTorch 2.5.1 / CUDA 12.4 / cuDNN 9 development image and verified published uv 0.13.7. Retained selected exact direct package versions from the supplied requirements export. Removed machine-specific Conda file URLs, redundant recipes, unrelated dependencies, personal server paths, and task-specific commands from the adapted setup.
- Added base package constraints, installed package/recipe inventories, a CPU synthetic LoRA token-classifier backward check, optional CUDA/bitsandbytes checks, and a constrained optional wheel-download helper. The backbone remains frozen; only LoRA adapters and the classification head are trainable. The check has no pretrained model, tokenizer, or corpus download.
- Rewrote the environment README with Docker and direct Charliecloud builds, Docker save/load, flattened Docker export for Charliecloud, clean image archives and hashes, host NVIDIA injection, external storage mounts, and a short Slurm GPU check. Explained that a clean archive is portable between compatible hosts, while a host-injected copy is target-specific.
- Updated both AGENTS.md files with the exportable-image convention, linked the environment guide from both project READMEs, added image/cache ignore rules, and recorded the environment decision in RESEARCH_DECISIONS.md.

### Validation and limitations

- Python syntax/CLI checks, JSON parsing, and Bash helper syntax passed using the available local tools.
- All 11 README Bash blocks and Dockerfile shell instructions passed syntax checks; Dockerfile COPY inputs exist. Inventory generation and refusal to overwrite existing evidence passed local checks. The wheel helper's argument validation and Linux recipe line endings were checked. These are local recipe checks, not a container build.
- Recomputed all five original input hashes: unchanged. Every retained direct package pin matches the researcher's supplied export.
- Existing offline data-tool checks passed: 6 tests. These are acquisition/audit checks, not training reproductions.
- Official dependency metadata was inspected for the supplied core training packages and uv. This does not establish installed compatibility or training readiness.
- Docker's client is installed, but the Linux engine was unavailable even when checked outside the restricted execution context. No full image build, container CPU model check, Charliecloud conversion, CUDA check, or A100 validation was executed here. The Dockerfile and README require those checks on a build host/target server; `environments/locks/` remains empty.
- No substantial training was launched, no scientific hypothesis or experiment condition changed, and no datasets, bibliography, manuscript results, or researcher-owned personal tasks were altered. No Git repository is initialized in this workspace, so no commit identifier or diff is available.
