"""Plan, acquire, or verify immutable public ZIP snapshots (standard library only)."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from urllib.request import Request, urlopen
import zipfile


MAX_BYTES = 100 * 1024 * 1024


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_name(value):
    if not isinstance(value, str) or value in (".", "..") or not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
        raise ValueError("Dataset IDs, snapshot IDs, and filenames must be simple path components")
    return value


def load_config(path):
    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("schema_version") != 1:
        raise ValueError("Unsupported acquisition schema")
    safe_name(config["dataset_id"])
    safe_name(config["snapshot_id"])
    if not config.get("files"):
        raise ValueError("No source files specified")
    names = set()
    for entry in config["files"]:
        name = safe_name(entry["name"])
        if name in names or not name.endswith(".zip"):
            raise ValueError("Source files must be distinct ZIP filenames")
        names.add(name)
        if not entry["url"].startswith("https://"):
            raise ValueError("Only HTTPS source URLs are supported")
        checksum = entry.get("sha256")
        if checksum is not None and not re.fullmatch(r"[a-f0-9]{64}", checksum):
            raise ValueError("Invalid expected SHA-256")
    return config


def locations(config, data_root):
    dataset = safe_name(config["dataset_id"])
    snapshot = safe_name(config["snapshot_id"])
    root = data_root.resolve()
    raw = root / "raw" / dataset / snapshot
    manifest = root / "manifests" / dataset / (snapshot + ".json")
    for path in (raw, manifest):
        if root not in path.resolve().parents:
            raise ValueError("Resolved data paths must stay within the data root")
    return raw, manifest


def verify(config, data_root):
    raw, manifest_path = locations(config, data_root)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (manifest["dataset_id"], manifest["snapshot_id"]) != (config["dataset_id"], config["snapshot_id"]):
        raise ValueError("Manifest identity mismatch")
    records = {record["name"]: record for record in manifest["files"]}
    if set(records) != {entry["name"] for entry in config["files"]}:
        raise ValueError("Manifest file list mismatch")
    for entry in config["files"]:
        record = records[entry["name"]]
        path = raw / entry["name"]
        if record["requested_url"] != entry["url"]:
            raise ValueError("Manifest source mismatch")
        actual = sha256(path)
        if actual != record["sha256"] or path.stat().st_size != record["bytes"]:
            raise ValueError("Snapshot integrity failure: " + entry["name"])
        if entry.get("sha256") and actual != entry["sha256"]:
            raise ValueError("Pinned source checksum mismatch: " + entry["name"])
    return manifest


def acquire(config, data_root):
    raw, manifest_path = locations(config, data_root)
    if raw.exists() or manifest_path.exists():
        raise FileExistsError("Snapshot already exists; use --verify or a new snapshot ID. Nothing overwritten.")
    raw.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    records = []
    # Temporary downloads remain outside the final snapshot until every file passes.
    with tempfile.TemporaryDirectory(prefix=".acquiring-", dir=raw.parent) as staging:
        stage = Path(staging)
        payload = stage / "payload"
        payload.mkdir()
        for entry in config["files"]:
            path = payload / entry["name"]
            request = Request(entry["url"], headers={"User-Agent": "ner-losses-clm-research/0.1"})
            digest = hashlib.sha256()
            size = 0
            with urlopen(request, timeout=60) as response, path.open("xb") as output:
                final_url = response.geturl()
                if not final_url.startswith("https://"):
                    raise ValueError("Source redirected away from HTTPS")
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > MAX_BYTES:
                        raise ValueError("Download exceeds the 100 MiB per-file limit")
                    output.write(chunk)
                    digest.update(chunk)
                headers = {key: response.headers.get(key) for key in ("ETag", "Last-Modified", "Content-Type")}
            actual = digest.hexdigest()
            if entry.get("sha256") and actual != entry["sha256"]:
                raise ValueError("Pinned source checksum mismatch: " + entry["name"])
            with zipfile.ZipFile(path) as archive:
                if sum(member.file_size for member in archive.infolist()) > 1024 * 1024 * 1024:
                    raise ValueError("Archive expands beyond the 1 GiB validation limit")
                if archive.testzip() is not None:
                    raise ValueError("ZIP integrity failure")
                members = [{"name": member.filename, "bytes": member.file_size} for member in archive.infolist()]
            records.append({"name": entry["name"], "split": entry.get("split"), "requested_url": entry["url"],
                            "resolved_url": final_url, "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                            "sha256": actual, "bytes": size, "response_headers": headers, "zip_members": members})
        manifest = {"schema_version": 1, "dataset_id": config["dataset_id"], "snapshot_id": config["snapshot_id"],
                    "status": "raw_acquired_not_preprocessed", "acquisition_config": config,
                    "acquisition_script_sha256": sha256(Path(__file__)),
                    "checksum_note": "Hashes identify acquired bytes; do not imply publisher authentication.",
                    "files": records}
        # Reserve the destination before moving files, so existing inputs cannot be replaced.
        raw.mkdir(exist_ok=False)
        for path in payload.iterdir():
            path.rename(raw / path.name)
        # If interrupted here, raw data remains for inspection; retries refuse to overwrite it.
        with manifest_path.open("x", encoding="utf-8") as output:
            json.dump(manifest, output, indent=2, ensure_ascii=False)
            output.write("\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--download", action="store_true")
    action.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    try:
        config = load_config(args.config)
        if args.download:
            result = acquire(config, args.data_root)
        elif args.verify:
            result = verify(config, args.data_root)
        else:
            raw, manifest = locations(config, args.data_root)
            print(json.dumps({"action": "plan_only", "raw_path": str(raw), "manifest_path": str(manifest),
                              "config": config}, indent=2))
            return 0
        print(json.dumps({"dataset_id": result["dataset_id"], "snapshot_id": result["snapshot_id"],
                          "action": "verified" if args.verify else "acquired", "files": len(result["files"])}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        print("ERROR: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
