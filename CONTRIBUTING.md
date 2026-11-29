# Contributing to HWCert Firmware Database

1. Add or update entries in `firmware_database.json` ensuring the map key equals `device_id`.
2. Run `python3 scripts/validate-db.py` (or `pwsh -File scripts/validate-db.ps1`) to verify strict `fw-check` `serde` compatibility.
3. Follow Conventional Commits (`feat(nvme): add Micron 3400 advisory`, `fix(bios): update Dell 5570 version`).
