# Contributing to HWCert Firmware Database

## Adding or Updating an Entry

1. Add or update entries in `firmware_database.json` ensuring the map key exactly equals `device_id` (lowercase kebab-case, e.g. `samsung-980-pro-1tb`).
2. Bump the top-level `version` integer and set `last_updated` to an RFC 3339 UTC timestamp (`YYYY-MM-DDTHH:MM:SSZ`), or use the helper CLI:
   ```bash
   python3 scripts/validate-db.py --upsert-json '{"device_id":"...","vendor":"...",...}'
   ```
3. Run the full local validation suite before opening a PR:
   ```bash
   python3 -m py_compile scripts/validate-db.py scripts/test_validate_db.py
   python3 -m unittest discover -s scripts -p "test_*.py" -v
   python3 scripts/validate-db.py --db firmware_database.json
   ```
   On Windows PowerShell, you can also run `pwsh -NoProfile -File scripts/validate-db.ps1`.
4. Follow Conventional Commits (for example: `feat(nvme): add Micron 3400 advisory`, `fix(bios): update Dell 5570 version`).

## Entry Schema Rules (`fw-check`)

Every object under `entries` must contain exactly these 11 fields:

| Field | Type | Rules |
|---|---|---|
| `device_id` | string | Non-empty; must match the enclosing map key |
| `vendor` | string | Non-empty vendor name (e.g. `Samsung`, `Dell`) |
| `model` | string | Non-empty hardware model identifier |
| `current_version` | string | Non-empty known affected/baseline firmware string |
| `latest_version` | string | Non-empty recommended firmware string |
| `release_date` | string | RFC 3339 UTC timestamp (e.g. `2024-10-16T00:00:00Z`) |
| `severity` | string | One of `Critical`, `High`, `Medium`, `Low`, `Info` |
| `description` | string | Concise summary of the advisory or baseline fix |
| `download_url` | string \| `null` | Official vendor `https://` URL, or `null` if unavailable |
| `checksum` | string \| `null` | `sha256:<64-hex>` digest of the firmware package, or `null` |
| `size_bytes` | integer | Unsigned 64-bit byte size (`0` if unknown) |

## Severity Rubric

- **Critical** — Data loss, irreversible drive/board failure, or actively exploited firmware vulnerability.
- **High** — System crashes (BSOD/kernel panic), security CVE without known active exploit, or severe stability regression.
- **Medium** — Reliability, power-management, or compatibility fixes without data-loss risk.
- **Low** — Minor bug fixes or telemetry improvements.
- **Info** — Known-good baseline entry where `current_version == latest_version`.
