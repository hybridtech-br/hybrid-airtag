# Changelog

## 0.2.1-beta.2 — Release candidate

### Changes since beta.1

- Align integration and Python package versions.
- Validate coordinate ranges and reject nonnumeric or nonfinite coordinates.
- Flag stale locations, including reports older than 30 minutes.
- Retain the last valid coordinates in memory when a report is missing or invalid.
- Allowlist tracker metadata and guard invalid horizontal accuracy.
- Expose aggregate recent, stale and missing location counts.
- Preserve registered accessory identifiers across refreshes and reject invalid or duplicate stored identifiers.
- Suppress redundant coordinator notifications when data and update health are unchanged.

### Validation

The code candidate at commit `4b10bbc8cc608100792b630a2ee6300bb8e27598` passed all 26 offline tests, Python compilation, Ruff, HACS validation and hassfest on Linux x64 with Python 3.14.10.

[CI results](https://github.com/hybridtech-br/hybrid-airtag/actions/runs/49602158428)

### Known limitations

- Experimental integration; real accessory import, Apple authentication, location retrieval and ARM64 runtime remain unverified.
- Export failed on macOS 27.2 in the project environment.
- Last known locations are not persisted across restarts. Out-of-order reports can replace newer reports.
- Stale coordinates can remain visible; automations must check freshness and availability.
- Dynamic accessory management and multiple account configurations are not implemented.
- Sensitive accessory data and session tokens remain in Home Assistant storage. See [SECURITY.md](SECURITY.md).
- Not suitable for safety-critical tracking.
