# Hybrid AirTag

[![Validate](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml/badge.svg)](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml)

**Hybrid AirTag** is an experimental Home Assistant custom integration for Apple Find My accessories.

> **Development status: 0.2.0 alpha.** This version implements Apple account login, supported two-factor challenges, accessory JSON import, Find My report polling, and Home Assistant device tracker entities. It has not yet been validated against a real Apple account and AirTag.

## Important requirements and limitations

- For official AirTags, FindMy.py currently requires a compatible Mac to extract the accessory decryption data from the Find My keychain. The Home Assistant host cannot perform this extraction by itself.
- Export the accessory JSON on macOS using the documented FindMy.py procedure, then paste its complete contents into the integration setup form.
- The Apple account used by the integration must have been used to sign in to an Apple device at least once.
- FindMy.py currently documents SMS and trusted-device 2FA. Passkey-only Apple account authentication is not supported by the library.
- AirTags are not GPS trackers. Location reports depend on nearby Apple devices in the Find My network and may be delayed or unavailable.
- The integration stores the serialized Apple session and accessory key material in Home Assistant config-entry storage. Protect your Home Assistant configuration directory and backups as sensitive data.

## Setup

1. On a compatible Mac, install FindMy.py 0.10.2 and follow its official instructions to export the accessory JSON:
   https://docs.mikealmel.ooo/FindMy.py/getstarted/02-fetching.html
2. In Home Assistant, install Hybrid AirTag through HACS and restart Home Assistant.
3. Add the integration under **Settings → Devices & services**.
4. Enter your Apple ID, password, and paste the exported accessory JSON.
5. Complete the Apple verification challenge if requested.

The integration creates a device tracker for each imported accessory. The entity exposes the last reported coordinates and report metadata.

## Development

Run checks with:

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
python -m compileall -q custom_components
pytest
```

## Security

Never commit Apple passwords, verification codes, account session JSON, accessory JSON, private keys, or personal location data. Do not paste accessory JSON into public issues. Protect Home Assistant backups.

## Disclaimer

Hybrid AirTag is an independent community project and is not affiliated with, endorsed by, or supported by Apple Inc. Apple, AirTag, and Find My are trademarks of Apple Inc.
