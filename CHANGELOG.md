# Changelog

All notable changes to `hwcert-firmware-db` will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.0] - 2026-12-04

### Added
- **Release Tarball Workflow:** Added `.github/workflows/release-tarball.yml` (`Build Offline Firmware DB Snapshot`) to validate `firmware_database.json`, package `hwcert-firmware-db-<tag>.tar.gz` with `SHA256SUMS.txt`, upload workflow artifacts, and publish GitHub Releases on `v*` tags.
- **Automated Schema Validation Suite:** Added `scripts/test_validate_db.py` (10 unit tests covering schema rules and atomic `--upsert-json` updates) and expanded `.github/workflows/ci.yml` to run `py_compile`, `unittest`, `scripts/validate-db.py`, and offline tarball verification on PRs and pushes.
- **Attribution & Ownership:** Added `NOTICE` with Palexus / `earnerbaymalay` attribution and branding terms, and `.github/CODEOWNERS` (`* @earnerbaymalay`).

### Changed
- **Schema v2 Baseline (`firmware_database.json`):** Standardized the Schema v2 advisory feed (`version: 2`, 16 entries across NVMe, UEFI/BIOS, Surface UEFI, Thunderbolt 4 NVM, and AST2600 BMC; 12 outdated, 9 `Critical`/`High`) with strict `fw-check` serde compatibility (`scripts/validate-db.py`, `scripts/validate-db.ps1`).
- **Relicensing to Apache-2.0:** Relicensed the repository under the Apache License 2.0 (`LICENSE`), updating `README.md` license badge and attribution details.
- **Contributor & Cadence Documentation:** Updated `CONTRIBUTING.md` with field-by-field `fw-check` schema rules, severity rubric, and PR validation checklist, and updated `README.md` with update cadence and offline snapshot usage.

## [0.2.0] - 2026-11-29

### Added
- Expanded `firmware_database.json` (schema version 2) to 16 realistic NVMe, UEFI/BIOS, Surface UEFI, Thunderbolt 4 NVM, and BMC firmware entries across `Critical`, `High`, `Medium`, `Low`, and `Info` severities.
- Added `scripts/validate-db.py` and `scripts/validate-db.ps1` strict schema validators and atomic upsert tooling matching `hwcert/crates/fw-check/src/database.rs`.
- Added `.github/workflows/deploy-pages.yml`, `.github/workflows/ci.yml`, `.github/dependabot.yml`, `.nojekyll`, and repository documentation.

## [0.1.0] - 2026-11-28

### Added
- Initial `firmware_database.json` seed entries.
