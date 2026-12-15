# Initial experiment protocol

Status: design in progress; data acquisition and basic audits exist, but no training runs have been executed.

## Fixed research constraints

- PyTorch, Transformers, and PEFT; frozen pretrained backbone with LoRA adapters and a trained NER head.
- Two A100 GPUs with 40 GB memory per device. A GPU-hour budget and scheduler details remain pending.
- No full causal-mask removal and no full-parameter backbone fine-tuning.
- Candidate context methods: causal single-input, selected partial unmasking, and JPT-style duplication with the same classifier. Full JPT is a separate reproduction question.
- Candidate losses: CE, weighted CE, focal, soft Dice, a distinctly specified Li-style Dice variant, and Tversky. Equations and aggregation must be fixed before implementation.

## Data preparation gate

Use pinned raw snapshots and original gold splits. Resolve the NCBI duplicate-ID and mention-offset flags through documented derived-data policies. Preserve BC5CDR source gold files separately from supplied system predictions. Do not mark data training-ready until alignment, annotation structure, label mapping, and evaluation are validated.

Maintain source IDs and offsets in a span-based intermediate representation. A later token/BIO conversion must report excluded, conflicting, nested, or discontinuous annotations explicitly. Fix document coverage, segmentation, tokenizer revision, subword supervision, and window/truncation rules across conditions.

## Pilot sequence

1. Complete data validation and strict entity-span evaluation checks.
2. Select an accessible model checkpoint and validate a pinned training environment.
3. Smoke-test LoRA + CE on a deterministic training-only subset.
4. Establish the full pilot CE baseline with development-based checkpoint selection.
5. Compare losses and context methods under a recorded equal tuning budget and seed schedule.

Do not use test data for hyperparameter selection, class weights, early stopping, or preprocessing statistics. Record effective batch size and actual processed-token cost, since duplication changes sequence length. Determine substantial-run scope and compute budget before launching cluster jobs.

## Evidence

Each run requires resolved settings, dataset/split hashes, code state, model/tokenizer revisions, environment, seeds, predictions, metrics, checkpoint-selection rule, runtime, and peak memory. Keep manuscript claims tied to source passages or completed run IDs. A data audit is not a model result.

When this code directory is used within the research workspace, project-level decisions and researcher-owned tasks are maintained in the root RESEARCH_DECISIONS.md and PERSONAL_TODO.md. Keep this protocol sufficient to explain scientific constraints when the code is published separately.
