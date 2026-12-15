"""Offline checks for input preservation and data-audit failures."""

import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import gather_dataset as gather
import audit_pubtator as audit


class DataToolsTests(unittest.TestCase):
    def config(self):
        return {"schema_version": 1, "dataset_id": "fixture", "snapshot_id": "v1",
                "files": [{"name": "fixture.zip", "url": "https://example.org/fixture.zip", "sha256": None}]}

    def response(self, payload):
        response = io.BytesIO(payload)
        response.geturl = lambda: "https://example.org/fixture.zip"
        response.headers = {}
        return response

    def payload(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("fixture.txt", "test")
        return stream.getvalue()

    def test_acquisition_verification_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = self.config()
            with patch.object(gather, "urlopen", return_value=self.response(self.payload())):
                gather.acquire(config, root)
            gather.verify(config, root)
            with self.assertRaises(FileExistsError):
                gather.acquire(config, root)
            raw, _ = gather.locations(config, root)
            (raw / "fixture.zip").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "integrity"):
                gather.verify(config, root)

    def test_checksum_mismatch_does_not_publish_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = self.config()
            config["files"][0]["sha256"] = "0" * 64
            with patch.object(gather, "urlopen", return_value=self.response(self.payload())):
                with self.assertRaisesRegex(ValueError, "checksum"):
                    gather.acquire(config, root)
            raw, manifest = gather.locations(config, root)
            self.assertFalse(raw.exists())
            self.assertFalse(manifest.exists())

    def test_html_response_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            config = self.config()
            with patch.object(gather, "urlopen", return_value=self.response(b"<html>Error</html>")):
                with self.assertRaises(zipfile.BadZipFile):
                    gather.acquire(config, Path(directory))

    def test_unsafe_paths_rejected(self):
        for value in ("..", "../raw", "C:/data", "a/b"):
            with self.assertRaises(ValueError):
                gather.safe_name(value)

    def test_pubtator_offsets_and_duplicate_ids(self):
        valid = "1|t|Disease\n1|a|text\n1\t0\t7\tDisease\tDisease\tD1\n1\tCID\tC1\tD1\n"
        result, ids = audit.inspect_text(valid)
        self.assertEqual(ids, {"1"})
        self.assertEqual(result["mentions"], 1)
        self.assertEqual(result["errors"], {})
        result, _ = audit.inspect_text(valid.replace("\t0\t7\t", "\t1\t7\t") + "1|t|Disease\n")
        self.assertEqual(result["errors"]["span_surface_mismatch"], 1)
        self.assertEqual(result["duplicate_document_ids"], 1)

    def test_duplicate_ids_do_not_merge_distinct_record_text(self):
        text = "1|t|one\n1|a|text\n1\t0\t3\tone\tDisease\tD1\n\n1|t|two\n1|a|text\n1\t0\t3\ttwo\tDisease\tD1\n"
        result, _ = audit.inspect_text(text)
        self.assertEqual(result["documents"], 1)
        self.assertEqual(result["document_records"], 2)
        self.assertEqual(result["duplicate_document_ids"], 1)
        self.assertEqual(result["errors"], {})


if __name__ == "__main__":
    unittest.main()
