# Code repository instructions

## Stack
Use PyTorch, Transformers, bitsandbytes, accelerate and PEFT. 

For NER experiments. Always adapt the frozen backbone using LoRA and train the task head; no full-parameter backbone fine-tuning or full causal-mask removal. Compare causal attention, explicitly configured partial unmasking, and JPT-style duplication with the same classifier.

Keep raw data and run outputs outside this code repository, using explicit paths. Never upload the researcher's private bioCRONER corpus. OntoNotes 5.0 and ACE2005 require researcher-supplied authorized access. Do not acquire unofficial copies.

Environments are exportable Linux container images, built from environments/. Maintain Docker and Charliecloud instructions there. Copy clean archives between compatible servers and inject NVIDIA libraries only into a separate target-specific run copy. Keep image archives, caches, data, credentials, and checkpoints outside the public checkout; record image hashes and installed inventories, and validate each target runtime before training.

Preserve downloaded bytes, record source/revision and SHA-256, and never overwrite an existing dataset snapshot. Keep upstream reproduction environments separate from the shared experimental stack. Never invent dependency pins, citations, or results.

The acquisition tooling uses only Python's standard library (Python 3.9+). From this directory, run `python -m unittest discover -s tests -v` for its checks. Training is not implemented yet; do not describe an acquisition check as a training reproduction.

Add caching to compute, long computations us redis lr_cache DB caching as a decorator.

Checkpointing to training, so there is a checkpoint each 4 hours at least

Directory creation , code generation, and script add a results date, run command, timings, statistics summary and/or image with results and store it properly,