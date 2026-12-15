# Personal research TODO

These tasks are for the researcher. An unchecked box means pending, not an instruction for Codex to act on the researcher's behalf.

## Dataset access
- [ ] Obtain authorized access to OntoNotes 5.0; record the provider, applicable terms, release, and permitted use.
- [ ] Obtain authorized access to ACE2005; record the provider, applicable terms, language/release, and permitted use.
- [ ] After access is granted, supply the authorized local paths and document the intended NER annotation and split settings.

## Private bioCRONER corpus
- [ ] Add bioCRONER manually to the private data area when ready.
- [ ] Supply its annotation guidelines, label schema, language(s), version identifier, and document IDs for train/development/test splits.
- [ ] Decide which corpus metadata and aggregate results may be included in this study before the corpus paper is published.
- [ ] Record the corpus paper's verified citation when available; keep unpublished citation details explicitly provisional until then.
- [ ] Decide release timing and sharing/license terms before any public upload.

## Cluster and experiment scope
- [ ] Set an initial GPU-hour or wall-time budget for pilot runs and a separate limit for the larger study.
- [ ] Provide cluster scheduler, job limits, supported software/container environment, and storage locations.
- [ ] Choose the first pretrained checkpoint(s) and confirm model access and usage terms.
- [ ] Review the pilot dataset choices and final loss definitions before launching the experiment grid.

## Recorded preferences
- Hardware: two A100 GPUs, each with 40 GB memory.
- Always use LoRA for backbone adaptation.
- Exclude full unmasking; retain causal attention, partial unmasking, and JPT-style duplication as candidate conditions.
- OntoNotes 5.0 and ACE2005 are pending access and must not block pilots on accessible datasets.

## Reading added by the 2026-11-03 research review

These are proposed reading tasks, not completed work or changes to the approved experiment scope. New references are recorded separately in `bibliography/review-supplement-2026-11-03-v1.bib`.

- [ ] Read Dai and Adel (COLING 2020), [An Analysis of Simple Data Augmentation for Named Entity Recognition](https://aclanthology.org/2020.coling-main.343/). Focus on small-data effects, mention replacement, and separating diversity from label balancing.
- [ ] Read Wang and Wang (NAACL 2022), [Sentence-Level Resampling for Named Entity Recognition](https://aclanthology.org/2022.naacl-main.156/). Focus on strict-span macro-F1, comparisons with augmentation/focal/Dice, and model/corpus dependence.
- [ ] Read Fu, Liu, and Neubig (EMNLP 2020), [Interpretable Multi-dataset Evaluation for Named Entity Recognition](https://aclanthology.org/2020.emnlp-main.489/). Focus on entity frequency, length, label consistency, and interpretable error analysis.
- [ ] Read Zhu and Li (ACL 2022), [Boundary Smoothing for Named Entity Recognition](https://aclanthology.org/2022.acl-long.490/). Focus on span-boundary objectives and entity-level calibration; it is not a drop-in BIO loss.
- [ ] Revisit the existing JPT reference, [Ewais et al. (ACL 2026)](https://aclanthology.org/2026.acl-long.526/), especially Section 3.5 and Appendix A.2: it already uses LoRA, duplication, weighted CE, focal loss, and a dual-head ensemble. Review the proposed contribution boundaries in PLAN.md.
