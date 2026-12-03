# HWCert Firmware Database

<div align="center">

![Active](https://img.shields.io/badge/Active-569cd6?style=flat-square)
![Schema v2](https://img.shields.io/badge/schema-v2-d4a843?style=flat-square)
![Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-000000?style=flat-square)
![CyberSecure](https://img.shields.io/badge/CyberSecure-Nocta_Dark-000000?style=flat-square)

</div>

---

## Static Firmware Advisory Feed for HWCert (`fw-check`)

**Tagline** — Zero-backend JSON firmware advisory database served over GitHub Pages for offline-capable `diagbox firmware` and `hwcert` desktop checks.

- **Live Endpoint:** `https://earnerbaymalay.github.io/hwcert-firmware-db/firmware_database.json`
- **Consumer Crate:** `hwcert/crates/fw-check/src/database.rs` (`FirmwareDatabaseClient`)

---

## Features

- **Strict `serde` Compatibility** — Matches `fw_check::database::{FirmwareDatabase, FirmwareDatabaseEntry}` and `fw_check::UpdateSeverity` (`Critical`, `High`, `Medium`, `Low`, `Info`)
- **Vendor Coverage** — NVMe SSDs (Samsung, Western Digital, Crucial, SK hynix, Intel Optane), UEFI/BIOS advisories (Microsoft Surface, Dell, Lenovo, ASUS, MSI AGESA), Thunderbolt 4 NVM, and AST2600 BMC
- **Zero Cloud Lock-in** — Static JSON file cacheable locally for air-gapped diagnostic runs (`diagbox firmware --check-db false` skips network lookup)
- **Automated Schema Gate** — Python and PowerShell validators block malformed pushes before GitHub Pages deployment

## Quick Start

```bash
# Fetch live database
curl -fsSL https://earnerbaymalay.github.io/hwcert-firmware-db/firmware_database.json | jq .

# Validate local database against fw-check schema
python3 scripts/validate-db.py --db firmware_database.json
```

## Schema (`fw-check`)

```json
{
  "version": 2,
  "last_updated": "2026-11-29T09:30:00Z",
  "entries": {
    "samsung-980-pro-1tb": {
      "device_id": "samsung-980-pro-1tb",
      "vendor": "Samsung",
      "model": "MZ-V8P1T0",
      "current_version": "3B2QGXA7",
      "latest_version": "5B2QGXA7",
      "release_date": "2023-01-30T00:00:00Z",
      "severity": "Critical",
      "description": "Fixes SMART media/data integrity counter defect...",
      "download_url": "https://semiconductor.samsung.com/consumer-ssd/support/tools/",
      "checksum": "sha256:9f2c71a0e84145b7d26a30f85c4e18b31d0c9a76e54b20f1c839d7e6a41b50c2",
      "size_bytes": 49283072
    }
  }
}
```

## Updating Entries

```bash
# Upsert an entry and bump version + last_updated atomically
python3 scripts/validate-db.py --upsert-json '{"device_id":"...","vendor":"...",...}'

# Windows PowerShell validation
pwsh -NoProfile -File scripts/validate-db.ps1
```

## Project Structure

```text
hwcert-firmware-db/
├── .github/workflows/
│   ├── ci.yml
│   ├── deploy-pages.yml
│   └── release-tarball.yml
├── scripts/
│   ├── test_validate_db.py
│   ├── validate-db.ps1
│   └── validate-db.py
├── firmware_database.json
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Offline Snapshot Tarballs

Each tagged release (`v*`) or manual dispatch of `Build Offline Firmware DB Snapshot` validates `firmware_database.json` and packages a checksummed archive (`hwcert-firmware-db-<tag>.tar.gz` + `SHA256SUMS.txt`) for air-gapped `hwcert` / `diagbox` kits:

```bash
sha256sum -c SHA256SUMS.txt
tar -xzf hwcert-firmware-db-v2.tar.gz
```

## Update Cadence

- **Critical / High advisories** (data-loss bugs, drive bricking, security CVEs): added out-of-band within 48 hours of vendor confirmation, bumping the top-level `version` and `last_updated` fields.
- **Routine baseline refreshes** (NVMe SSDs, enterprise/client UEFI/BIOS, Thunderbolt, BMC): batched monthly and tagged as a versioned offline tarball release.
- **Automated deployment:** pushes to `master` that modify `firmware_database.json` run the strict schema gate before publishing to GitHub Pages.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the field-by-field schema rules, severity rubric, and PR checklist. Every pull request runs `scripts/test_validate_db.py` and `scripts/validate-db.py --db firmware_database.json` in CI before merge.

## License

Licensed under the [Apache License 2.0](LICENSE). You may use, modify and redistribute this project, including commercially, provided you keep the copyright notice and the [NOTICE](NOTICE) file, credit the original project and author (earnerbaymalay), and state any changes you made. The name "HWCert Firmware DB" and related branding are not licensed for use as the name of a derivative product.

If you build on HWCert Firmware DB, please link to https://github.com/earnerbaymalay/hwcert-firmware-db in your README or credits screen.

