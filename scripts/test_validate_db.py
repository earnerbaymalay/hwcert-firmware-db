#!/usr/bin/env python3
"""Unit tests for scripts/validate-db.py."""

from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
VALIDATOR_PATH = SCRIPTS_DIR / "validate-db.py"

spec = importlib.util.spec_from_file_location("validate_db", VALIDATOR_PATH)
assert spec is not None and spec.loader is not None
validate_db = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validate_db)


def sample_db() -> dict:
    return {
        "version": 2,
        "last_updated": "2026-11-29T09:30:00Z",
        "entries": {
            "test-nvme-1tb": {
                "device_id": "test-nvme-1tb",
                "vendor": "TestVendor",
                "model": "NVME-1000",
                "current_version": "1.0.0",
                "latest_version": "1.1.0",
                "release_date": "2026-11-01T00:00:00Z",
                "severity": "High",
                "description": "Fixes controller timeout under sustained load.",
                "download_url": "https://example.com/firmware/nvme-1000.bin",
                "checksum": "sha256:" + "a" * 64,
                "size_bytes": 1048576,
            }
        },
    }


class ValidateDatabaseTests(unittest.TestCase):
    def test_live_database_passes(self) -> None:
        raw = (REPO_ROOT / "firmware_database.json").read_text(encoding="utf-8")
        stats = validate_db.validate_database(json.loads(raw))
        self.assertGreaterEqual(stats["checked_count"], 1)

    def test_valid_sample_passes(self) -> None:
        stats = validate_db.validate_database(sample_db())
        self.assertEqual(stats["checked_count"], 1)
        self.assertEqual(stats["outdated_count"], 1)
        self.assertEqual(stats["critical_count"], 1)

    def test_mismatched_device_id_fails(self) -> None:
        db = sample_db()
        db["entries"]["test-nvme-1tb"]["device_id"] = "other-id"
        with self.assertRaisesRegex(ValueError, "must match map key"):
            validate_db.validate_database(db)

    def test_invalid_severity_fails(self) -> None:
        db = sample_db()
        db["entries"]["test-nvme-1tb"]["severity"] = "Urgent"
        with self.assertRaisesRegex(ValueError, "severity"):
            validate_db.validate_database(db)

    def test_non_https_download_url_fails(self) -> None:
        db = sample_db()
        db["entries"]["test-nvme-1tb"]["download_url"] = "http://insecure.example.com/fw.bin"
        with self.assertRaisesRegex(ValueError, "HTTPS URL"):
            validate_db.validate_database(db)

    def test_null_download_url_and_checksum_allowed(self) -> None:
        db = sample_db()
        db["entries"]["test-nvme-1tb"]["download_url"] = None
        db["entries"]["test-nvme-1tb"]["checksum"] = None
        stats = validate_db.validate_database(db)
        self.assertEqual(stats["checked_count"], 1)

    def test_invalid_checksum_fails(self) -> None:
        db = sample_db()
        db["entries"]["test-nvme-1tb"]["checksum"] = "md5:1234"
        with self.assertRaisesRegex(ValueError, "checksum"):
            validate_db.validate_database(db)

    def test_naive_timestamp_fails(self) -> None:
        db = sample_db()
        db["last_updated"] = "2026-11-29T09:30:00"
        with self.assertRaisesRegex(ValueError, "missing timezone offset"):
            validate_db.validate_database(db)

    def test_missing_entry_field_fails(self) -> None:
        db = sample_db()
        del db["entries"]["test-nvme-1tb"]["model"]
        with self.assertRaisesRegex(ValueError, "missing fields"):
            validate_db.validate_database(db)

    def test_upsert_cli_bumps_version_and_validates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "firmware_database.json"
            db_path.write_text(json.dumps(sample_db(), indent=2), encoding="utf-8")

            new_entry = copy.deepcopy(sample_db()["entries"]["test-nvme-1tb"])
            new_entry["device_id"] = "test-bios-x1"
            new_entry["model"] = "X1-Gen12"
            new_entry["severity"] = "Medium"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(VALIDATOR_PATH),
                    "--db",
                    str(db_path),
                    "--upsert-json",
                    json.dumps(new_entry),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            updated = json.loads(db_path.read_text(encoding="utf-8"))
            self.assertEqual(updated["version"], 3)
            self.assertIn("test-bios-x1", updated["entries"])


if __name__ == "__main__":
    unittest.main()
