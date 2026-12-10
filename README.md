# Hybrid AirTag

[![Validate](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml/badge.svg)](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml)

**Hybrid AirTag** is an experimental Home Assistant custom integration intended to expose Apple Find My accessory information, including AirTags.

> **Development status:** initial scaffold (0.1.0). Apple account authentication, accessory-key acquisition/import, and live AirTag entities are not implemented. Do not install this version expecting AirTag tracking.

## Find My implementation assessment

The current integration adapter is designed against the public async API of [FindMy.py](https://github.com/malmeloo/FindMy.py), pinned to findmy 0.10.2.

The library can restore an async Apple account session, query Find My location reports, decrypt reports for supplied accessory keys, and serialize updated account/accessory state. It is cross-platform and does not require a Mac merely to query reports.

**Important limitation:** the upstream documentation states that extracting the decryption keys for official accessories (such as AirTags) currently requires access to compatible macOS hardware. Therefore, this library alone does not complete the AirTag onboarding process. Key acquisition must be designed and validated separately before Apple login is implemented.

The library is actively maintained but is still in the 0.x series; pinning the version and reviewing release notes before upgrades is intentional. Its latest published release includes a fix for an Apple authentication failure and restores TLS certificate verification.

## Planned capabilities

- Apple Account authentication and supported two-factor methods.
- Safe import and storage of Find My accessory keys.
- Location report polling and decryption through FindMy.py.
- Home Assistant device trackers and diagnostic sensors.
- Configurable polling, diagnostics, translations, and automated tests.

Location availability depends on Apple's Find My network. AirTags are not continuous GPS trackers; reports can be delayed or unavailable.

## Installation (future)

Once a tested release is available:
1. Open HACS.
2. Add the repository URL https://github.com/hybridtech-br/hybrid-airtag as a custom **Integration** repository.
3. Install **Hybrid AirTag**.
4. Restart Home Assistant and add the integration under **Settings → Devices & services**.

## Development

See CONTRIBUTING.md for the Windows 11 development setup.

## Security

Never commit Apple passwords, 2FA codes, session cookies, private keys, exported key files, or personal location data. Find My accessory state contains sensitive cryptographic material. Protect Home Assistant configuration and backups.

## Disclaimer

Hybrid AirTag is an independent community project and is not affiliated with, endorsed by, or supported by Apple Inc. Apple, AirTag, and Find My are trademarks of Apple Inc.
