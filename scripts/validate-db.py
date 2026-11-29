#!/usr/bin/env python3
"""Validate and update hwcert-firmware-db/firmware_database.json.

Strictly enforces the Rust serde schema expected by
`hwcert/crates/fw-check/src/database.rs`:

  FirmwareDatabase {
    version: u32,
    last_updated: DateTime<Utc>,
    entries: HashMap<String, FirmwareDatabaseEntry>,
  }
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any

VALID_SEVERITIES = {"Critical", "High", "Medium", "Low", "Info"}
U32_MAX = (1 << 32) - 1
U64_MAX = (1 << 64) - 1
SHA256_RE = re.compile(r"^(sha256:)?[0-9a-fA-F]{64}$")
URL_RE = re.compile(r"^https://[^\s/$.?#].[^\s]*$")
REQUIRED_ENTRY_KEYS = {
    "device_id",
    "vendor",
    "model",
    "current_version",
    "latest_version",
    "release_date",
    "severity",
    "description",
    "download_url",
    "checksum",
    "size_bytes",
}


def parse_rfc3339_utc(value: Any, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name}: expected non-empty RFC3339 UTC string")
    if not (value.endswith("Z") or "+" in value[10:] or "-" in value[10:]):
        raise ValueError(f"{field_name}: timestamp '{value}' missing timezone offset")
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError(f"{field_name}: invalid RFC3339 timestamp '{value}': {exc}") from exc
    if dt.tzinfo is None:
        raise ValueError(f"{field_name}: timestamp '{value}' is naive (must be UTC)")


def validate_database(data: Any) -> dict[str, int]:
    if not isinstance(data, dict):
        raise ValueError("Root JSON value must be an object")

    expected_root = {"version", "last_updated", "entries"}
    missing_root = expected_root - set(data.keys())
    extra_root = set(data.keys()) - expected_root
    if missing_root:
        raise ValueError(f"Missing root fields: {sorted(missing_root)}")
    if extra_root:
        raise ValueError(f"Unexpected root fields: {sorted(extra_root)}")

    version = data["version"]
    if isinstance(version, bool) or not isinstance(version, int) or not (0 <= version <= U32_MAX):
        raise ValueError(f"version: expected u32 integer, got {version!r}")

    parse_rfc3339_utc(data["last_updated"], "last_updated")

    entries = data["entries"]
    if not isinstance(entries, dict) or len(entries) == 0:
        raise ValueError("entries: expected non-empty object map")

    checked = 0
    outdated = 0
    critical = 0

    for map_key, entry in entries.items():
        prefix = f"entries['{map_key}']"
        if not isinstance(entry, dict):
            raise ValueError(f"{prefix}: expected object")

        missing = REQUIRED_ENTRY_KEYS - set(entry.keys())
        extra = set(entry.keys()) - REQUIRED_ENTRY_KEYS
        if missing:
            raise ValueError(f"{prefix}: missing fields {sorted(missing)}")
        if extra:
            raise ValueError(f"{prefix}: unexpected fields {sorted(extra)}")

        if entry["device_id"] != map_key:
            raise ValueError(
                f"{prefix}: device_id '{entry['device_id']}' must match map key '{map_key}'"
            )

        for str_field in (
            "device_id",
            "vendor",
            "model",
            "current_version",
            "latest_version",
            "description",
        ):
            val = entry[str_field]
            if not isinstance(val, str) or not val.strip():
                raise ValueError(f"{prefix}.{str_field}: expected non-empty string")

        parse_rfc3339_utc(entry["release_date"], f"{prefix}.release_date")

        severity = entry["severity"]
        if severity not in VALID_SEVERITIES:
            raise ValueError(
                f"{prefix}.severity: '{severity}' not in {sorted(VALID_SEVERITIES)}"
            )

        download_url = entry["download_url"]
        if download_url is not None:
            if not isinstance(download_url, str) or not URL_RE.match(download_url):
                raise ValueError(f"{prefix}.download_url: expected HTTPS URL or null")

        checksum = entry["checksum"]
        if checksum is not None:
            if not isinstance(checksum, str) or not SHA256_RE.match(checksum):
                raise ValueError(
                    f"{prefix}.checksum: expected 'sha256:<64-hex>' or null, got {checksum!r}"
                )

        size_bytes = entry["size_bytes"]
        if (
            isinstance(size_bytes, bool)
            or not isinstance(size_bytes, int)
            or not (0 <= size_bytes <= U64_MAX)
        ):
            raise ValueError(f"{prefix}.size_bytes: expected u64 integer, got {size_bytes!r}")

        checked += 1
        if entry["latest_version"] != entry["current_version"]:
            outdated += 1
            if severity in {"Critical", "High"}:
                critical += 1

    return {
        "version": version,
        "checked_count": checked,
        "outdated_count": outdated,
        "critical_count": critical,
    }


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    default_db = repo_root / "firmware_database.json"

    parser = argparse.ArgumentParser(
        description="Validate or update firmware_database.json for HWCert fw-check."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=default_db,
        help="Path to firmware_database.json",
    )
    parser.add_argument(
        "--touch",
        action="store_true",
        help="Bump version and set last_updated to current UTC timestamp",
    )
    parser.add_argument(
        "--upsert-json",
        type=str,
        default=None,
        help="JSON string for a FirmwareDatabaseEntry to insert or update",
    )
    args = parser.parse_args()

    raw = args.db.read_text(encoding="utf-8")
    data = json.loads(raw)

    mutated = False
    if args.upsert_json:
        new_entry = json.loads(args.upsert_json)
        if not isinstance(new_entry, dict) or "device_id" not in new_entry:
            raise ValueError("--upsert-json must be an object containing 'device_id'")
        data.setdefault("entries", {})[new_entry["device_id"]] = new_entry
        mutated = True

    if args.touch or mutated:
        data["version"] = int(data.get("version", 0)) + 1
        data["last_updated"] = now_utc_iso()
        stats = validate_database(data)
        args.db.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"Updated {args.db}: {stats}")
        return 0

    stats = validate_database(data)
    print(
        f"OK: {args.db.name} valid (version={stats['version']}, "
        f"entries={stats['checked_count']}, outdated={stats['outdated_count']}, "
        f"critical_or_high={stats['critical_count']})"
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as err:  # noqa: BLE001
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(1)
