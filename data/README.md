# Dataset acquisition and preparation

Start with the acquired NCBI Disease and BC5CDR archives. Preserve the original bytes and splits, resolve the audit findings, then build a versioned representation for NER. The [registry](registry.csv) separates acquisition, access, and training readiness; a successful download is not a prepared training dataset.

## Storage and provenance

| Path | Purpose |
| --- | --- |
| `raw/<dataset>/<snapshot>/` | Unchanged ZIPs or researcher-supplied originals; ignored by Git. |
| `manifests/<dataset>/<snapshot>.json` | Source URLs, revision where available, retrieval times, file hashes, archive inventories, and acquisition settings. |
| `manifests/pilot-audit-2026-11-02-v2.json` | Current pilot audit: document counts, annotation counts, offsets, and ID overlap. |
| `splits/` | Future document-ID lists tied to raw hashes; private IDs belong in ignored `splits/private/`. |
| `processed/<dataset>/<version>/` | Future derived span/token data; never replace raw inputs. |

The acquisition script records observed hashes and then the checked-in configurations pin those bytes for future downloads. These hashes identify this project's snapshot; they are not signatures supplied by the publisher. An updated upstream file requires a new snapshot ID and review, never silently changing an existing snapshot.

The original acquisition manifests retain the settings used at download time. Later verified checksum pins, audit member selections, and the BC5CDR terms clarification are in the current configuration files. This preserves the acquisition history rather than rewriting it.

## Current acquisition status

| Dataset | Status | Next action |
| --- | --- | --- |
| NCBI Disease | Three original archives acquired; training audit flags pending. | Decide a versioned duplicate and offset policy. |
| BC5CDR | Fixed-revision archive acquired; declared gold files pass current checks. | Define span-preserving preprocessing and label alignment. |
| DisTEMIST | Source record 7614764 and CC BY 4.0 notice verified; not downloaded. | Acquire that release and inspect its gold annotations and split definitions. |
| bioCRONER | Private, unpublished; not supplied. | Researcher adds manually and supplies schema/split/version metadata. |
| CoNLL03 | Original task source endpoint unavailable during review; not downloaded. | Verify authorized Reuters-based access and selected release; avoid arbitrary mirrors. |
| OntoNotes 5.0 | No access. | Researcher obtains access through the recorded LDC catalog. |
| ACE2005 | No access. | Researcher obtains access; specify language, entity task, and split protocol. |
| GENIA | Original project endpoint redirected to a sign-in page; not downloaded. | Verify a usable release/source, terms, and nested/flat task definition. |

No private corpus text is stored in the registry or manifests. Inspect metadata and derived outputs before publishing, particularly when bioCRONER is introduced.

## Findings from the acquired bytes

The current [audit](manifests/pilot-audit-2026-11-02-v2.json) measures:

| Dataset | Training records / unique IDs | Development records | Test records |
| --- | --- | --- | --- |
| NCBI Disease | 593 / 592 | 100 | 100 |
| BC5CDR | 500 / 500 | 500 | 500 |

- NCBI training repeats document ID `8528200` and has one annotation whose mention string differs from the text at its stated offsets under the audited title-space-abstract convention. Do not silently deduplicate, repair, or drop it.
- NCBI original types include `SpecificDisease`, `DiseaseClass`, `Modifier`, and `CompositeMention`. Preserve them in source metadata even if the benchmark task maps them to `Disease`.
- BC5CDR gold inputs are the three `CDR_Data/CDR.Corpus.v010516/CDR_*Set.PubTator.txt` files listed explicitly in its configuration. Do not use `DNorm.TestSet` or `tmChem.TestSet` system outputs as gold labels.
- No document-ID overlap was found between splits within either dataset, or across the two audited datasets. This does not rule out duplicate text under different IDs or model pretraining contamination.
- BC5CDR's archive contains a public-domain notice at `CDR_Data/README.txt`. NCBI's notice is linked below. The earlier uncertainty about BC5CDR terms was resolved by inspecting the original archive.

The first audit report (`pilot-audit-2026-11-02.json`) is retained as superseded evidence. Version 2 fixes the audit parser to validate each repeated document occurrence independently rather than merge its text by ID. Use version 2 for the findings above.

## Recreate or verify a snapshot

From the workspace root, using Python 3.9+:

```powershell
# Verify an existing local snapshot, without using the network.
py -3 ner-losses-clm/scripts/gather_dataset.py --config ner-losses-clm/configs/datasets/ncbi-disease.download.json --data-root data --verify

# On a new machine, acquire the missing snapshot using the pinned hashes.
py -3 ner-losses-clm/scripts/gather_dataset.py --config ner-losses-clm/configs/datasets/ncbi-disease.download.json --data-root data --download
```

For BC5CDR, substitute `bc5cdr.download.json`. On Linux, use `python3`. `--data-root` can point to cluster storage. ZIPs are validated but never extracted by this script. Existing snapshots are refused; interrupted final snapshots require inspection rather than automatic replacement.

## Preparation checklist

- [ ] Resolve NCBI source anomalies in a documented derived-data policy.
- [ ] Preserve source IDs, text, original types, and character offsets in a versioned intermediate format.
- [ ] Audit overlapping/nested/discontinuous mentions before choosing a BIO representation.
- [ ] Preserve official splits; record document IDs and split hashes. If a new development split is needed, create it only from training data and record the seed and IDs.
- [ ] Check document/text duplication, label inventories, annotation alignment, and conversion losses.
- [ ] Fix sentence segmentation, tokenizer revision, first/all-subword supervision, and truncation/window policy.
- [ ] Record training-only class counts and derived weights; never use development/test distributions to fit weights.
- [ ] Keep identical original text coverage across causal, partial-unmasking, and duplicated-input conditions.
- [ ] Validate strict entity-span evaluation before marking a dataset training-ready.

Researcher-owned access and private-corpus tasks remain in [PERSONAL_TODO.md](../PERSONAL_TODO.md).

## Verified source locations

- NCBI: [corpus](https://www.ncbi.nlm.nih.gov/CBBresearch/Dogan/DISEASE/), [terms](https://www.ncbi.nlm.nih.gov/CBBresearch/Dogan/DISEASE/disclaimer.html).
- BC5CDR: [pinned archive](https://github.com/JHnlp/BioCreative-V-CDR-Corpus/blob/dd0b3165a94338874979a2a8aaedf74b67466b9c/CDR_Data.zip), including its internal README notice.
- DisTEMIST: [versioned Zenodo record and terms](https://zenodo.org/records/7614764), [task website](https://temu.bsc.es/distemist/).
- OntoNotes: [LDC2013T19](https://catalog.ldc.upenn.edu/LDC2013T19). ACE2005: [LDC2006T06](https://catalog.ldc.upenn.edu/LDC2006T06).
