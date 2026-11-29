# Changelog

All notable changes to `hwcert-firmware-db` will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.2.0] - 2026-11-29

### Added
- Expanded `firmware_database.json` (schema version 2) to 16 realistic NVMe, UEFI/BIOS, Surface UEFI, Thunderbolt 4 NVM, and BMC firmware entries across `Critical`, `High`, `Medium`, `Low`, and `Info` severities.
- Added `scripts/validate-db.py` and `scripts/validate-db.ps1` strict schema validators and atomic upsert tooling matching `hwcert/crates/fw-check/src/database.rs`.
- Added `.github/workflows/deploy-pages.yml`, `.github/workflows/ci.yml`, `.github/dependabot.yml`, `.nojekyll`, and repository documentation.

## [0.1.0] - 2026-11-28

### Added
- Initial `firmware_database.json` seed entries.
