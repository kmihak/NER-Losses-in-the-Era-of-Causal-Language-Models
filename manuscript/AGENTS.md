# LaTeX manuscript writing instructions

## Scope
- Apply these instructions to all work under `manuscript/`, together with the root `AGENTS.md`. Preserve the research constraints and access boundaries defined there.
- Write a rigorous machine-learning research paper suitable for review at a leading ML or NLP conference. Favor precise, supported arguments over promotional language or claims about venue quality.
- Before acting on a user request, summarize your understanding in 2–4 sentences. Inspect existing sources before editing; give a short plan for substantial revisions and preserve unrelated work.
- This file governs writing; it does not authorize new experiments, corpus disclosure, submission, or publication.

## Scientific prose
- Write clear, concise scientific English. Organize paragraphs around a specific claim, its evidence or reasoning, and its relevance to the research question.
- Use consistent terminology and notation. Define abbreviations on first use and mathematical symbols before or when they first appear.
- Distinguish published findings, reproduced findings, this project's measured results, and hypotheses. Use explicit language for each and keep planned work separate from completed work.
- Avoid unsupported novelty, priority, superiority, causal explanations, and generalization claims. A measured association alone does not establish its mechanism.
- State contributions concretely and only to the extent supported by implemented methods and evidence. Include limitations, contrary evidence, and negative or inconclusive findings.
- Do not invent citations, results, dataset statistics, experimental details, or significance claims. Mark unresolved content with explicit LaTeX comments or a clearly visible draft TODO; never insert plausible-looking measurements.

## Required paper structure
Use the following main structure, adapting headings to a selected venue's official template without losing the content:

1. **Abstract:** research problem, approach, evaluated scope, supported main findings, and implications. Do not claim results before runs exist.
2. **Background / Introduction:** motivation, precise research questions, relevant literature, the gap supported by that literature, and evidence-backed contributions. Related work may be a subsection or a separate section when useful.
3. **Methods:** task formulation, data and splits, model and classifier, LoRA adaptation, attention/input conditions, exact losses, training and selection protocol, evaluation, and reproducibility details.
4. **Results:** comparisons tied to research questions and completed run artifacts, with exact metrics and uncertainty where available. Clearly distinguish controlled comparisons, ablations, and external published numbers.
5. **Discussion:** interpretation, alternative explanations, limits of comparability, threats to validity, compute tradeoffs, and data/privacy considerations.
6. **Conclusion:** supported takeaways and explicitly identified future work; no new empirical claims.

Place supporting derivations, complete configurations, and extended analyses in appendices when appropriate. Keep information essential to interpreting the main comparisons in the main text.

## Project-specific methods and reporting
- Describe backbone adaptation as LoRA with a jointly trained task classification head. Report trainable parameters and do not imply full-parameter backbone fine-tuning.
- Full causal-mask removal is excluded. For partial unmasking, specify the affected layers and attention behavior explicitly.
- Compare causal single-input and JPT-style duplicated-input conditions under the same classifier. Call the latter a controlled duplication condition unless full JPT reproduction has actually been established.
- For duplication, specify formatting, positions, alignment, truncation, original-text coverage, and processed-token costs. Supervise and evaluate the second copy only.
- Define each loss mathematically, including index sets, normalization/reduction, smoothing, class weights, treatment of `O` and ignored labels, and absent-class handling. Explain genuinely distinct Dice variants; do not count a coefficient and its complementary loss as separate methods.
- Report training-only estimation of weights/statistics, development-only tuning and checkpoint selection, and test evaluation without test-based selection.
- Document dataset source/release, preprocessing version, document-level split provenance, label mapping, and explicit handling of nested/discontinuous annotations. Do not silently flatten annotations.
- State model/tokenizer revisions, seeds, optimizer, schedule, effective batch size, precision, LoRA settings, attention implementation, and selection rule, with pointers to resolved configurations.
- Report comparable tuning budgets and original-text coverage. Identify confounds and deviations instead of presenting unmatched settings as controlled evidence.
- Hardware consists of two A100 GPUs with 40 GB each; do not describe it as a single 80 GB device. Report measured resource use when available, distinguishing wall time, GPU-hours, and per-device memory.
- Do not present unavailable datasets as evaluated. Protect bioCRONER and other restricted data; do not include private text examples or derived artifacts without authorization to disclose them.

## Citations and claim traceability
- Verify references and the exact supporting claims against primary sources. An existing bibliography entry alone does not verify a claim. Cite the source supporting the specific statement, not merely a related paper.
- Preserve original exports under `bibliography/`. Put curated or corrected entries in a separately named derived bibliography, retaining stable citation keys where practical and recording its source.
- Check authors, title, year, venue, DOI or stable URL, and publication version. Distinguish preprints from published versions; do not fabricate missing metadata.
- Add newly introduced references to the root `PERSONAL_TODO.md` as reading tasks with enough identification and a source link. Preserve existing tasks and do not mark them complete without confirmation or direct evidence.
- Keep a claim-to-evidence record in `manuscript/claim_evidence.md` when adding substantive claims. For literature claims, record the source and supporting page/section/passage; for empirical claims, record run IDs, artifact paths, exact metric/split, and aggregation. Do not copy restricted text into this record.
- Record changed scientific decisions in the root `RESEARCH_DECISIONS.md`. Editorial changes alone do not require scientific decision entries.

## Results, tables, and figures
- Generate LaTeX tables in `tables/` and publication figures as PDF in `figures/` from recorded results. Keep generation code in `ner-losses-clm/` and link outputs to their source artifacts and generation command.
- Never manually alter a number to improve a narrative or replace a failed/missing run with an estimated measurement. Label missing results explicitly and explain relevant failures or exclusions.
- Define metric, split, averaging, units, scale, number of runs/seeds, and uncertainty statistic. Distinguish percentage points from relative percent changes. Do not label standard deviation as a confidence interval.
- Use exact entity-span evaluation as specified by the protocol; distinguish token-level metrics and any alternative matching criteria. Explain aggregation across datasets or labels.
- Claim statistical significance only with a documented test, sampling unit, assumptions, and any relevant multiple-comparison treatment.
- Captions should explain the comparison, conditions, metric, and uncertainty sufficiently to interpret the display. Identify external literature results and comparability limits.
- Use readable labels, consistent precision, accessible colors, and legible text at final paper size. Avoid selective axis ranges or selective reporting that distort conclusions.

## LaTeX organization and conventions
- Keep the main entry point at `manuscript/main.tex` when creating a draft, with section sources under `sections/` and reusable macros in a dedicated file as needed. Respect any subsequently established layout.
- Use the official template for the chosen venue and year when specified; verify its instructions before applying submission-specific rules. Until a venue is selected, keep the document portable and avoid invented formatting requirements.
- Use semantic sectioning, `\label`, `\ref` (or an established cross-reference package), and citation commands. Do not hard-code section, equation, figure, table, or reference numbers.
- Use descriptive label prefixes such as `sec:`, `eq:`, `fig:`, and `tab:`. Punctuate displayed equations as part of their sentences and keep notation consistent between equations, text, and captions.
- Prefer vector PDF figures and clean tables with units in headers. Avoid forced spacing, font shrinking, margin changes, and manual line breaks to bypass page limits.
- Escape LaTeX special characters and use portable relative paths. Add packages only when needed and compatible with the document class and venue template.
- Keep generated build files separate from source. Preserve source files, original bibliography exports, and completed run artifacts.

## Revision and validation
- After prose edits, check factual support, terminology, notation, cross-references, and agreement between abstract, methods, results, and conclusion.
- After changes affecting a LaTeX document, compile using its established build command when tooling is available. Check compilation errors, undefined citations/references, duplicate labels, and layout warnings; fix issues introduced by the edit.
- For layout changes, inspect the rendered affected pages, including equations, floats, captions, and bibliography. Check clipping, overflow, readability, and template compliance.
- If compilation or visual inspection cannot be performed, state that limitation explicitly; do not claim successful validation.
- Report what changed, what was verified, and any unresolved evidence or build issues. Do not describe a manuscript as submission-ready while required content or checks remain incomplete.
