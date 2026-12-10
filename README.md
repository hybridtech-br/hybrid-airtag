# Hybrid AirTag

[![Validate](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml/badge.svg)](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml)

**Hybrid AirTag** is an experimental Home Assistant custom integration intended to expose Apple Find My accessory information (including AirTags) as Home Assistant entities.

> **Development status:** initial scaffold (0.1.0). Apple authentication, Find My report retrieval, key management, and live AirTag entities are not implemented yet. Do not install this version expecting AirTag tracking.

## Planned capabilities

- Apple Account authentication and supported two-factor authentication.
- Import/manage Find My accessory keys without exposing secrets in logs.
- Retrieve and decrypt location reports through a maintained Python library.
- Home Assistant device trackers and diagnostic sensors.
- Configurable polling, diagnostics, translations, and automated tests.

Location availability depends on Apple's Find My network. AirTags are not continuous GPS trackers; reports can be delayed or unavailable.

## Installation (future)

Once a tested release is available:
1. Open HACS.
2. Add `https://github.com/hybridtech-br/hybrid-airtag` as a custom **Integration** repository.
3. Install **Hybrid AirTag**.
4. Restart Home Assistant and add the integration under **Settings → Devices & services**.

## Development

This repository targets a Home Assistant custom integration installed at `custom_components/hybrid_airtag/`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the Windows 11 development setup.

## Security

Never commit Apple passwords, 2FA codes, session cookies, private keys, exported key files, or personal location data. Report security issues privately to the repository maintainers rather than publishing secrets in an issue.

## Disclaimer

Hybrid AirTag is an independent community project and is not affiliated with, endorsed by, or supported by Apple Inc. Apple, AirTag, and Find My are trademarks of Apple Inc.
