"""Audit declared PubTator gold splits without extracting or modifying raw archives."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys
import zipfile

from gather_dataset import load_config, locations, sha256, verify


def inspect_text(text):
    documents = []
    current = None
    annotations = []
    errors = Counter()
    title_ids = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if "|t|" in line or "|a|" in line:
            pmid, kind, content = line.split("|", 2)
            if kind == "t":
                current = {"pmid": pmid}
                documents.append(current)
                title_ids.append(pmid)
            if current is None or current["pmid"] != pmid:
                errors["text_without_matching_title"] += 1
                continue
            if kind in current:
                errors["duplicate_text_field"] += 1
            current[kind] = content
            continue
        fields = line.split("\t")
        if len(fields) >= 6 and fields[1].isdigit() and fields[2].isdigit():
            document = current if current and current["pmid"] == fields[0] else {}
            annotations.append((document, int(fields[1]), int(fields[2]), fields[3], fields[4]))
        elif len(fields) >= 2 and fields[1] == "CID":
            continue  # Relation labels are outside this NER audit.
        else:
            errors["unrecognized_line"] += 1
    types = Counter()
    for document, start, end, mention, label in annotations:
        types[label] += 1
        if "t" not in document or "a" not in document:
            errors["missing_document_text_for_annotation"] += 1
            continue
        source = document["t"] + " " + document["a"]
        if not 0 <= start < end <= len(source):
            errors["invalid_span_range"] += 1
        elif source[start:end] != mention:
            errors["span_surface_mismatch"] += 1
    errors["incomplete_document"] += sum("t" not in doc or "a" not in doc for doc in documents)
    result = {"documents": len(set(title_ids)), "document_records": len(documents),
              "duplicate_document_ids": len(title_ids) - len(set(title_ids)),
              "mentions": len(annotations), "mentions_by_source_type": dict(sorted(types.items())),
              "errors": {name: count for name, count in sorted(errors.items()) if count}}
    return result, set(title_ids)


def audit(config, data_root):
    manifest = verify(config, data_root)
    raw, manifest_path = locations(config, data_root)
    splits = {}
    ids = {}
    approved_archives = {entry["name"] for entry in manifest["files"]}
    for item in config["pubtator_splits"]:
        split = item["split"]
        if split in splits or item["archive"] not in approved_archives:
            raise ValueError("Duplicate split or unverified archive in audit specification")
        with zipfile.ZipFile(raw / item["archive"]) as archive:
            content = archive.read(item["member"])
        result, ids[split] = inspect_text(content.decode("utf-8-sig"))
        result["archive"] = item["archive"]
        result["member"] = item["member"]
        result["member_sha256"] = hashlib.sha256(content).hexdigest()
        splits[split] = result
    overlaps = {a + "__" + b: len(ids[a] & ids[b]) for a, b in combinations(sorted(ids), 2)}
    result = {"dataset_id": config["dataset_id"], "snapshot_id": config["snapshot_id"],
              "acquisition_manifest_sha256": sha256(manifest_path), "splits": splits,
              "within_dataset_document_id_overlap": overlaps}
    return result, ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, nargs="+", required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="New JSON report path; existing files are never overwritten")
    args = parser.parse_args()
    results = []
    datasets = {}
    for path in args.config:
        config = load_config(path)
        if config["dataset_id"] in datasets:
            raise ValueError("Each dataset may be audited once per report")
        result, ids = audit(config, args.data_root)
        results.append(result)
        datasets[config["dataset_id"]] = ids
    cross = []
    for a, b in combinations(sorted(datasets), 2):
        for split_a, ids_a in datasets[a].items():
            for split_b, ids_b in datasets[b].items():
                cross.append({"dataset_a": a, "split_a": split_a, "dataset_b": b, "split_b": split_b,
                              "shared_document_ids": len(ids_a & ids_b)})
    report = {"schema_version": 1, "audited_at_utc": datetime.now(timezone.utc).isoformat(),
              "audit_script_sha256": sha256(Path(__file__)), "datasets": results,
              "cross_dataset_document_id_overlap": cross,
              "scope": "Original gold PubTator files: document IDs, mention offsets, source types. Not a tokenization, nested/discontinuous-span, text-duplicate, or training-readiness certification."}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
    print(json.dumps(report, indent=2))
    has_errors = any(s["errors"] or s["duplicate_document_ids"] for result in results for s in result["splits"].values())
    has_overlap = any(any(result["within_dataset_document_id_overlap"].values()) for result in results)
    # Cross-corpus overlap is reported for protocol decisions, not silently removed.
    return 1 if has_errors or has_overlap else 0


if __name__ == "__main__":
    sys.exit(main())
