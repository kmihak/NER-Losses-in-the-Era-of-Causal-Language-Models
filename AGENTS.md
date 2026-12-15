# Research project instructions

## Scope and current constraints
- Study loss functions for NER with pretrained decoder-only language models using PyTorch, Transformers, and PEFT.
- Always use LoRA for backbone adaptation. Do not perform full-parameter backbone fine-tuning. Train the task classification head alongside the adapters and record all trainable parameters.
- Exclude full causal-mask removal (full unmasking) from the experiment plan, following the user's explicit instruction. Partial unmasking may be studied with LoRA; keep its layer selection explicit.
- Compare causal single-input and JPT-style duplicated-input conditions under the same classifier. Distinguish this controlled duplication condition from full JPT reproduction.
- Available cluster hardware: two NVIDIA A100 GPUs with 40 GB memory each. Treat this as separate device memory, not one 80 GB device. Total GPU-hour budget and cluster execution details are not yet specified.
- Do not launch substantial training until the run scope and compute budget are established. Routine local checks may proceed.

## Preserve inputs and access boundaries
- Never overwrite original bibliography exports or raw datasets. Write transformations as versioned derived artifacts.
- Record dataset source, release, license, hashes, preprocessing version, and document-level split provenance.
- bioCRONER is the user's private corpus for an unpublished paper. The user will add it manually. Do not download, publish, upload, redistribute, or invent its contents, statistics, license, or results.
- OntoNotes 5.0 and ACE2005 are unavailable pending access. Exclude them from runnable experiment grids until authorized copies are supplied. Never substitute an unofficial mirror.
- Keep raw corpora, private text, credentials, caches, and large checkpoints out of the public code repository. Check whether predictions or derived artifacts contain restricted text before publication.

## Scientific integrity
- Verify citations against primary sources. Never invent references, measured values, conclusions, or claims of novelty.
- Distinguish published findings, reproduced findings, new results, and hypotheses.
- Link manuscript claims to verified source passages or completed run artifacts and exact metrics/splits.
- Generate manuscript tables in LaTeX and publication figures in PDF from recorded results. Keep manuscript LaTeX sources under manuscript/.
- Record failed runs, retries, and material deviations. Never replace missing results with estimates presented as measurements.
- Add added bibliography to PERSONAL_TODO.md for me to read.

### Latex manuscript .tex
- You need to write as a scientists based on facts and write as for A* conference work in machine learning (NeruIPS, ECAI, ICLR, ICML, EMNLP, AAAI, or IJCAI). 
- Research structure should be Abstract, Background/Introduction, Methods, Results, Discussion and Conclusion.


## Experiment traceability
- Save a unique run ID, fully resolved configuration, execution command, timestamps, and status.
- Record code commit and any uncommitted changes, dependency lock/environment, upstream revisions, hardware, input hashes, model/tokenizer revisions, label map, and seeds.
- Specify the loss equation, reduction, smoothing, class weights, treatment of O and ignored labels, and absent-class handling. Do not count a Dice coefficient and its complementary loss as independent methods without distinct definitions.
- Fit class weights and preprocessing statistics using training data only. Tune and select checkpoints on development data; never use test results for selection.
- Keep original text coverage, label alignment, classifier, PEFT settings, evaluation, and tuning budget comparable across conditions.
- For input duplication, supervise and evaluate the second copy only; record formatting, positions, truncation, and processed-token costs.
- Record optimizer, schedule, batch size, accumulation, precision, LoRA rank/alpha/dropout/target modules, attention layers/backend, and checkpoint selection rule.
- Keep completed run artifacts immutable. Use new run IDs for changed settings or retries.

## Implementation and working conventions
- Package research environments as exportable Linux container images using the recipes in ner-losses-clm/environments/. Document Docker build/save/load and Charliecloud build/convert/run commands so a clean image archive can be copied to another compatible server. Keep data, credentials, caches, model checkpoints, and generated image archives outside the public repository. Preserve clean images before host-specific NVIDIA injection; validate drivers and runtime on each target server and record the image/archive hash and installed environment with each run.
- Keep paper-specific reproduction environments separate from the shared study environment. Verify dependency compatibility before declaring a lock reproducible.
- Validate loss mathematics and gradients, ignored-label behavior, attention masking, duplication alignment, padding/truncation, and exact span evaluation before large runs.
- Handle nested and discontinuous annotations explicitly; do not silently flatten them.
- Code belongs in ner-losses-clm/, datasets in data/, run artifacts in results/, and manuscript sources/figures/tables in manuscript/.
- Inspect existing files before editing and give a short plan for substantial changes. Preserve unrelated work.
- Record changes to scientific decisions in RESEARCH_DECISIONS.md.
- PERSONAL_TODO.md is owned by the user. Do not mark personal tasks complete without confirmation or direct evidence, or carry them out externally without authorization.

## Revisions
- After editing files add a CONTEXT.md where you specify what you did
- Check that the scripts, code, files you produces follow the project guidelines and instructions.

## The PLAN.md file
- contains the hypothesis we are experimenting with. 
- next steps in our empiraical hypothesis testing goals.
- currently identified weak spots.

## Handling input promts 
- Before acting from my input prompt summarize in 2-4 sentences how you understand what to do next.

