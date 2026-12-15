# Research hypotheses and proposed next steps

Review date: 2026-11-03 (Europe/Zagreb).

Status: proposed framing from a repository and primary-source literature review. These hypotheses are not findings, approved run configurations, or authorization to launch substantial training. The fixed constraints in AGENTS.md and RESEARCH_DECISIONS.md remain authoritative. No training results exist.

## Central question

When do imbalance-aware losses improve exact-span NER with LoRA-adapted decoder-only language models, and how does access to right context change their benefit?

The repository already proposes crossing loss functions with causal single-input, partial-unmasking, and JPT-style duplicated-input conditions under one classifier. The useful scientific target is the interaction between objective and context, together with an explanation of which errors change. A ranking of standard losses alone provides weaker explanatory evidence.

## What imbalance means in this study

Distinguish three quantities, measured on training data after the task label map and alignment policy are fixed:

1. Background imbalance: supervised O tokens relative to entity tokens.
2. Entity-type imbalance: mention and token counts across semantic types, separate from BIO boundary labels.
3. Lexical support: frequencies of entity surface forms and their contexts, including surfaces unseen in fine-tuning training data.

These quantities are not interchangeable. An unseen fine-tuning surface may have occurred during model pretraining. A large O count does not by itself demonstrate that O gradients dominate throughout training.

Loss weighting changes contributions to the objective without changing corpus counts. Augmentation can change diversity without balancing label counts. JPT-style duplication here provides an additional contextual copy; because only the second copy is supervised, it does not balance the supervised label distribution.

The current NCBI Disease pilot can study background imbalance and lexical support. If its source annotation categories are mapped to Disease, it is a single semantic-type task, not a many-type long-tail benchmark. BC5CDR has Chemical and Disease source types; its current training audit reports 5,203 and 4,182 mentions respectively. Those counts are raw audit findings, not final processed-token ratios or evidence of severe entity-type imbalance. Preserve the original NCBI categories in provenance even when mapping them for evaluation.

## Testable hypotheses

### H1: the benefit of an imbalance-aware loss is conditional

Proposed prediction: relative to equally tuned CE, an imbalance-aware objective improves strict entity-span F1 in at least some prespecified low-support conditions, with gains visible in recall for low-frequency training surfaces. This is not a prediction that every alternative loss improves every dataset.

Measure precision, recall, and F1 together. A recall gain offset by false positives, an improvement confined to token scores, or an effect smaller than run uncertainty does not establish improved exact-span NER. Specify the primary loss contrast, dataset/stratum, and practically meaningful effect before confirmatory runs. Treat other comparisons as secondary.

### H2: context changes the marginal benefit of the loss

The directional working hypothesis is diminishing returns: access to right context reduces the incremental benefit of imbalance-aware loss if both interventions resolve overlapping difficult examples. Complementarity is a competing hypothesis: better context could make reweighted supervision more useful.

For each candidate loss L and context C, estimate:

    Delta(L, C) = F1(L, C) - F1(CE, C)
    Interaction(L, C) = Delta(L, C) - Delta(L, causal_single)

Use F1 percentage points consistently. Negative interaction supports substitution on this metric scale; positive interaction supports complementarity; an interval spanning effects in both directions is inconclusive. A tight interval near zero supports approximate additivity on this scale. This contrast does not by itself identify a gradient-level causal mechanism.

Select loss-specific settings using the same development-only tuning allowance in each context. This estimates the effect of an equally tuned training procedure. A separate sensitivity check with fixed loss hyperparameters can distinguish objective interactions from retuning effects. Do not select a winner from test results.

### H3: the interventions have distinguishable error profiles

Proposed prediction: losses primarily affect missed entities and false positives, while right-context methods more strongly affect boundary and type ambiguity. Test this rather than assuming it. Effects may vary by entity length, label consistency, and training surface frequency.

Use a fixed error taxonomy and matching procedure: exact matches, missed/spurious spans, boundary errors, and type errors. Define deterministic matching for overlapping predictions. Report disjoint primary error counts and disclose any secondary overlapping diagnostics. Frequency/length strata need a documented assignment for unmatched predictions before reporting stratum F1; otherwise report gold-conditioned recall and global precision rather than inventing bucket precision.

## Candidate contributions, conditional on completed evidence

1. A controlled factorial estimate of loss-by-context interactions with a frozen backbone, LoRA adapters, jointly trained fixed classifier, comparable original-text coverage, and equal tuning allowances.
2. An explanation of where gains and failures occur, separating background imbalance, semantic-type frequency, lexical support, boundary errors, and uncertainty. Diagnostic analysis should establish more than the top aggregate F1 score.
3. An accuracy/resource comparison identifying when an objective change, duplication, or explicitly configured partial unmasking is worthwhile. Measure GPU-hours, per-device peak memory, original-text throughput, processed tokens, and inference latency.

Traceable configurations, data processing, and artifacts support these contributions. Container packaging and standard loss implementations are infrastructure, not sufficient novelty by themselves. No priority or novelty claim has been established by this targeted review.

## Primary-source evidence and limits

The original export contains five entries. It includes imbalance-related losses and context methods but no dedicated data-augmentation study. New augmentation/sampling references below extend that evidence; they do not establish results for this project.

| Source | Verified location | Relevance and limit |
| --- | --- | --- |
| Li et al., Dice Loss for Data-imbalanced NLP Tasks (ACL 2020) | [Published paper](https://aclanthology.org/2020.acl-main.45.pdf), Sections 3.3-3.4 and 4.2, Table 5 | Defines Tversky and self-adjusting Dice and evaluates NER with a BERT-MRC backbone. This supports motivation, not guaranteed transfer to our classifier or decoder models. The published venue is available although the original export records an arXiv version. |
| Li et al., Label Supervised LLaMA Finetuning (2023 preprint) | [Original record](https://arxiv.org/abs/2310.01208), abstract | Already describes label-supervised LoRA adaptation. Its full-unmasking NER condition is outside this project's allowed grid. |
| Dukić and Šnajder, Looking Right is Sometimes Right (Findings ACL 2024) | [Published paper](https://aclanthology.org/2024.findings-acl.843.pdf), Section 4.2 and Appendix A.1 | Already studies layer-dependent unmasking with QLoRA and CE. Partial unmasking plus LoRA is not new by itself. |
| Ewais et al., Just Pass Twice (ACL 2026) | [Published paper](https://aclanthology.org/2026.acl-long.526.pdf), Section 3.5, Appendix A.2, Section 5.1 | Already combines LoRA, duplication, weighted CE, and focal loss, with definition-guided typing and a dual-head ensemble. We can isolate duplication under one shared classifier, but must not call this full JPT reproduction or the first imbalance-aware decoder NER system. |
| Zhan et al., Assessment of Generative NER (Findings EMNLP 2026) | [Published record](https://aclanthology.org/2026.findings-emnlp.1706/), abstract | Studies generative NER, formats, and PEFT. Relevant paradigm comparison, not direct evidence for our discriminative loss hypotheses. |
| Dai and Adel, An Analysis of Simple Data Augmentation for NER (COLING 2020) | [Published paper](https://aclanthology.org/2020.coling-main.343.pdf), Sections 3 and 4, Table 3 | Studies simple augmentation with particularly useful small-data results. Does not isolate balancing from diversity for our LoRA setting. |
| Wang and Wang, Sentence-Level Resampling for NER (NAACL 2022) | [Published paper](https://aclanthology.org/2022.naacl-main.156.pdf), Sections 4.1-4.5, Tables 2-5 | Directly compares resampling, augmentation, focal, and Dice. Its strict-span macro-F1 results and condition dependence motivate a sampling control. |
| Fu et al., Interpretable Multi-dataset Evaluation for NER (EMNLP 2020) | [Published paper](https://aclanthology.org/2020.emnlp-main.489.pdf), Section 3.1 and Sections 5.2-5.3 | Provides frequency, consistency, and length diagnostics. Our novelty cannot be simply reporting buckets. |
| Zhu and Li, Boundary Smoothing for NER (ACL 2022) | [Published paper](https://aclanthology.org/2022.acl-long.490.pdf), Sections 3.2 and 5.1 | Studies span-based boundary smoothing and calibration. Motivation for an optional extension, not a drop-in loss for the shared BIO classifier. |

The four new papers are in bibliography/review-supplement-2026-11-03-v1.bib and PERSONAL_TODO.md. Original bibliography bytes are preserved. This review checked the listed passages and metadata, not every experimental result or upstream implementation.

## Other potential research directions

Choose one extension after the core comparison; do not multiply all axes into one grid.

| Priority | Direction and testable question | Necessary control or limitation |
| --- | --- | --- |
| High | Diversity versus frequency: does augmentation help beyond seeing minority examples more often? | Compare CE, weighted CE, sentence resampling, and type-preserving mention augmentation with matched label exposure and measured token costs. Use only training-derived replacement pools, audit semantic plausibility and alignment, and retain natural development/test distributions. |
| High | Loss granularity: does sequence-, class-, or global-token reduction explain apparent Dice gains? | Fix the formula and independently vary reduction/batch composition. Gradient accumulation does not generally reproduce a larger-batch ratio loss; define absent-class and O handling. Do not relabel equivalent coefficients as new methods. |
| High | Generalization: do gains persist for low-frequency and unseen fine-tuning surfaces? | Define frequencies using training data, report stratum support and uncertainty, and distinguish unseen surfaces from unseen types or unknown pretraining exposure. Cross-corpus disease transfer requires compatible annotation policies and a separately fixed protocol. |
| Medium | Boundary versus type imbalance: would separate boundary and typing objectives help? | This changes the task head and belongs in a separate ablation, preserving the shared classifier in the core grid. Any span extension must explicitly handle nested/discontinuous annotations. |
| Medium | Annotation-noise robustness: do objectives that emphasize hard examples also emphasize incorrect labels? | Introduce versioned, controlled training-only perturbations of public data after source anomalies are resolved. Keep evaluation clean. Synthetic noise does not establish the actual noise rate of a corpus. |
| Medium | Reliability: do rare-entity gains trade off against false positives or confidence quality? | Define span confidence and measure entity-level reliability/precision-recall tradeoffs. All-token calibration can be dominated by O; tune any calibration/decision rule on development data only. |
| Later | Adaptation capacity: does the preferred loss depend on LoRA rank or target modules? | Hold the backbone and head fixed and report trainable parameters and costs. Treat rank as a separate budgeted axis, not evidence for full-parameter fine-tuning. |

## Empirical next steps

1. Fix the main contrast, directional hypothesis, primary strict-span metric, selection rule, and minimum meaningful effect. Treat strict span micro-F1 as the default primary metric; report entity-type macro-F1, per-type results, and precision/recall as secondary. With one entity type, type-macro adds no separate long-tail evidence.
2. Complete the current data preparation gates: explicit NCBI duplicate/offset handling, versioned span representation, label maps, nested/discontinuous annotation audit, token alignment, document/text leakage checks, and immutable split manifests. Preserve originals.
3. Validate exact-span evaluation and every loss's mathematics, gradients, ignored labels, reductions, smoothing, O treatment, class weighting, and absent-class behavior. Fit weights on training data only.
4. Choose a checkpoint and validate the portable environment on the target server. Train only LoRA adapters and the classification head and record all trainable parameters. Quantization, if selected, must be fixed and reported.
5. After the researcher establishes scope and compute budget, run a small training-only smoke check and development-selected CE pilot to measure costs. Local routine validation can proceed without substantial training.
6. Proposed core: CE, weighted CE, focal, and one exactly specified Dice variant crossed with causal single-input and causal duplicated-input under the same classifier. Keep the broader registered loss family as candidates. Add one explicitly selected partial-unmasking layer configuration as a staged third context when the budget supports it.
7. Use matched seed schedules and equal tuning allowances. As scope arithmetic only, four losses x two contexts x two datasets x three seeds is 48 final fits; adding one partial-unmasking condition makes 72. These numbers exclude tuning, pilots, controls, and retries and are not a compute allocation or GPU-hour estimate. Three seeds are a provisional floor, not a statistical power guarantee.
8. Keep equal original-text coverage and supervised examples in the main scientific comparison. Separately compare performance under a fixed GPU-hour allowance. These answer different questions. Measure duplication costs; do not assume that twice the input tokens implies twice the runtime or memory.
9. For duplication, supervise/evaluate the second copy only. Record separator, positions, masks, truncation, padding, and alignment. A mechanistic attribution to right context also needs a separately validated control for repetition/position changes, not only single versus duplicated input. A possible control keeps duplicated positions while restricting each second-copy query to first-copy positions no later than its corresponding source position; validate indirect information paths and backend cost before use.
10. Preserve final predictions and paired per-document outcomes. Report seed dispersion and a prespecified paired document-level uncertainty analysis; do not treat tokens within a document as independent or equate seed standard deviation with a confidence interval. Freeze the protocol before test evaluation and generate manuscript tables/figures from completed runs.

## Currently identified weak spots

- No measured loss-by-context results, trained baseline, completed preprocessing, validated training environment lock, selected model, or approved GPU-hour budget exists.
- Only two public biomedical datasets are acquired, both still marked not training-ready. They are useful pilots but insufficient for unrestricted claims about NER across languages, domains, or many rare semantic types.
- The current audit counts mentions and offsets, not the final O/entity token distribution. Claims about severe processed-label imbalance or gradient domination remain unmeasured here.
- Existing sources already cover Dice, LoRA labeling, partial unmasking, and JPT duplication with imbalance-aware losses. Priority claims require a broader systematic literature review.
- Token-level overlap losses are not exact entity-span F1 objectives. CE is a probabilistic log-loss; describing it as literally optimizing accuracy oversimplifies the comparison.
- Loss reduction, batch composition, hyperparameter-search allowance, BIO handling, and the decoding rule could explain a measured ranking unless fixed or explicitly studied.
- Duplication changes context, repetition, positions, sequence length, and resource use. Partial unmasking can change attention backends. A matched classifier alone does not isolate all these factors.
- A context-dependent gain on one F1 scale does not prove a shared or distinct causal learning mechanism. Diagnostics and targeted controls are required.
- bioCRONER remains private and manually supplied; its schema, statistics, and results are unknown. OntoNotes 5.0 and ACE2005 remain excluded from runnable grids pending authorized access. No new acquisition is authorized by this review.

## Review provenance

Inputs: root and nested AGENTS.md files; README.md; RESEARCH_DECISIONS.md; ner-losses-clm/docs/protocol.md; data/README.md and registry.csv; existing pilot audit v2; results/README.md and empty experiment log; original bibliography; primary-source pages and the passages listed above. No corpus text was uploaded and no experiments were launched.
