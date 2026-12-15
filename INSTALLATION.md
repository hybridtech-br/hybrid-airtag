<p align="center">
  <img src="custom_components/hybrid_airtag/brand/icon.png" alt="Hybrid AirTag logo" width="160">
</p>

# HYBRID AirTag — Illustrated Installation Manual

[![Validate](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml/badge.svg)](https://github.com/hybridtech-br/hybrid-airtag/actions/workflows/validate.yml)

An experimental Home Assistant custom integration for Apple Find My accessories, developed by HYBRID Tecnologia Inteligente.

> [!WARNING]
> **Development status: 0.2.1-beta.2 (experimental release candidate).** Installation through Marketplace has been reported successful, but real Apple account authentication, accessory export, location retrieval and end-to-end operation have not yet been validated. Do not rely on this integration for safety-critical tracking. Review its credential handling before entering real credentials.

**Revision 2.0 · English · Beginner-friendly guide**

All interface illustrations below are mockups, not verified screenshots. Actual labels and appearance may differ.

## Contents

- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [Exporting AirTag accessory data](#exporting-airtag-accessory-data)
- [One or multiple AirTags](#one-or-multiple-airtags)
- [Configuration](#configuration)
- [Viewing locations](#viewing-locations)
- [Adding or removing accessories later](#adding-or-removing-accessories-later)
- [Troubleshooting](#troubleshooting)
- [Security and privacy](#security-and-privacy)
- [Uninstallation](#uninstallation)
- [Development](#development)

## How it works

```mermaid
flowchart TD
    A[Your AirTags] --> B[Apple Find My network]
    B --> C[Find My location reports]
    D[Authorized accessory JSON exported on Mac] --> E[HYBRID AirTag]
    C --> E
    E --> F[Home Assistant device tracker entities]
    F --> G[Map and automations]
```

AirTags broadcast Bluetooth signals rather than independently determining GPS coordinates. Nearby participating Apple devices can report their locations. Hybrid AirTag is designed to retrieve and decrypt these reports using the imported accessory data. Reports may be delayed, inaccurate or unavailable.

## Requirements

| Requirement | Details |
| --- | --- |
| Home Assistant Core | 2026.12.0 or later, as declared in hacs.json |
| Marketplace | Access to install custom integrations |
| Network | Internet access from Home Assistant |
| Permissions | Home Assistant administrator |
| Apple account | Previously used on an Apple device; supported two-factor authentication |
| Accessories | Your own AirTags or authorized compatible Find My accessories |
| Mac | Compatible macOS for initial accessory export |
| Python | Python 3.14.x recommended on Mac; FindMy.py 0.10.2 requires >=3.10,<3.15 |
| Backup | Current, securely stored Home Assistant backup |

A Mac is not needed merely to install the integration. It is needed for the documented third-party AirTag export procedure, unless you already possess compatible authorized accessory JSON. The intended runtime does not require the Mac to remain online.

## Installation

### 1. Back up Home Assistant

Open **Settings → System → Backups** and create a backup. Wait for completion.

### 2. Add the repository

![Illustrative guide: 01-marketplace](docs/images/01-marketplace.svg)



![Illustrative guide: 02-add-link](docs/images/02-add-link.svg)



Open **Settings → Marketplace**, choose **Add from link**, and paste:

```text
https://github.com/hybridtech-br/hybrid-airtag
```

Confirm and open the Hybrid AirTag listing. The repository is not necessarily discoverable in the default catalog.

### 3. Install and restart

![Illustrative guide: 03-install](docs/images/03-install.svg)



Select **Install**, wait for completion, then restart Home Assistant through its system controls.

### 4. Verify installation

![Illustrative guide: 04-verify](docs/images/04-verify.svg)



Open **Settings → System → Logs** and check for errors mentioning `hybrid_airtag` or `findmy`. Then open **Settings → Devices & services → Add integration** and search for **Hybrid AirTag**.

```mermaid
flowchart LR
    A[Settings] --> B[Marketplace]
    B --> C[Add from link]
    C --> D[Hybrid AirTag]
    D --> E[Install]
    E --> F[Restart]
    F --> G[Devices and services]
```

These diagrams are illustrative, not screenshots. Menu labels may vary by language and Home Assistant version. If you do not have your Mac or accessory data yet, stop here.

## Exporting AirTag accessory data

Only export data for accessories you own or are explicitly authorized to manage. Accessory JSON contains sensitive cryptographic material.

### 5. Check your Mac and accessories

![Illustrative guide: 05-find-my](docs/images/05-find-my.svg)



![Illustrative guide: 06-macos](docs/images/06-macos.svg)



On your Mac, open the Apple menu and select **About This Mac**. Open the **Find My** app, select **Items**, and confirm that your intended AirTags are visible under your Apple account.

Consult the [official FindMy.py accessory export instructions](https://docs.mikealmel.ooo/FindMy.py/getstarted/02-fetching.html).

| macOS version | Export status according to upstream documentation |
| --- | --- |
| macOS 14 or earlier | Built-in export utility documented |
| macOS 15 Sequoia | Built-in export may work; additional key protection may prevent it |
| macOS 26 Tahoe | Upstream reports that the required key is protected; no supported direct export documented |
| macOS 27.2 | Export failed in the project environment; no compatible method validated |
| Windows, Linux, iOS, iPadOS | No supported direct export of official AirTag accessory data documented |

If the supported export fails, stop. Do not disable macOS security protections. Use a compatible Mac instead. The compatibility information is based on upstream documentation, not a completed Hybrid AirTag test.

### 6. Prepare Python 3.14 on your Mac

FindMy.py 0.10.2 requires Python 3.10 or newer (below 3.15). This guide standardizes on **Python 3.14.x**. The macOS-provided Python 3.9.6 is incompatible; updating pip alone does not fix this.

![Python 3.14 installation workflow](docs/images/07-terminal.svg)

#### 6.1. Install Python 3.14

1. Open the [official Python downloads for macOS](https://www.python.org/downloads/macos/).
2. Select the latest stable Python **3.14.x** release offering a **macOS 64-bit universal2 installer**. Check its macOS requirements.
3. Download the .pkg file, open it, and follow the installer instructions.
4. If the installer provides an Install Certificates.command shortcut, run it as instructed by the installer.
5. Close Terminal and reopen it (Command + Space, type Terminal, press Return).

Do not remove or replace the system Python. See the [Python 3.14 macOS guide](https://docs.python.org/3.14/using/mac.html) and [FindMy.py 0.10.2 on PyPI](https://pypi.org/project/findmy/0.10.2/).

#### 6.2. Verify Python

```bash
python3.14 --version
```

Expected: Python 3.14.x. If the command is not found, stop and check the installer and PATH before continuing.

#### 6.3. Create a fresh virtual environment

If a previous virtual environment is active, run `deactivate` first. Use a new environment named .venv314 so an older .venv is preserved. If .venv314 already exists, verify its Python version before reusing it; do not overwrite an incompatible environment.

Run each command separately and stop if any command fails:

```bash
umask 077
mkdir -p ~/HybridAirTag
cd ~/HybridAirTag
python3.14 -m venv .venv314
source .venv314/bin/activate
python --version
python -m pip install --upgrade pip
python -m pip install findmy==0.10.2
python -m pip show findmy
```

Expected: Python 3.14.x and FindMy version 0.10.2. Keep the environment active for the following steps. In a new Terminal session, run `cd ~/HybridAirTag` and `source .venv314/bin/activate` again.

If pip reports "No matching distribution found", verify `python --version` and `python -m pip --version` inside the environment. Do not downgrade FindMy.py or change Home Assistant dependencies to work around the error.

The restrictive file-creation mask helps protect new files. Python compatibility does not guarantee macOS key export compatibility. The Python 3.14 procedure still requires end-to-end testing on a real Mac.

### 7. Export accessory JSON

![Illustrative guide: 08-export](docs/images/08-export.svg)



![Illustrative guide: 09-files](docs/images/09-files.svg)



On a compatible Mac, follow the upstream procedure:

```bash
python3 -m findmy decrypt --out-dir devices/
```

The utility may request local keychain authorization. Run it in a graphical Mac session, not over SSH. If it fails, consult the upstream documentation rather than attempting to bypass protections.

Open the output directory:

```bash
open ~/HybridAirTag/devices
```

The expected output is one JSON file per exported accessory. Actual filenames may differ. Exported accessories may include items you do not want to import.

## One or multiple AirTags

### 8. Select the accessories to import

Use the Finder to identify the exported files for your intended accessories. Do not assume that every exported file belongs to an AirTag you wish to track.

For one accessory, use its original JSON file. For multiple accessories, the integration accepts a JSON array containing complete accessory objects. It does not accept a list of filenames or serial numbers.

```mermaid
flowchart TD
    A[Keys AirTag JSON] --> D[Combined JSON array]
    B[Backpack AirTag JSON] --> D
    C[Luggage AirTag JSON] --> D
    D --> E[One Hybrid AirTag configuration]
    E --> F[Individual tracker entities]
```

### 9. Combine selected files (multiple AirTags only)

![Illustrative guide: 10-combine](docs/images/10-combine.svg)



In Finder, create a folder named `selected` inside `~/HybridAirTag`. Copy only the intended accessory JSON files from `devices` into `selected`. Preserve the originals.

In Terminal, run:

```bash
cd ~/HybridAirTag
source .venv314/bin/activate
python3 - <<'PY'
import json
from pathlib import Path
from findmy import FindMyAccessory

files = sorted(Path("selected").glob("*.json"))
if not files:
    raise SystemExit("No selected JSON files found.")

accessories = []
identifiers = set()
for file in files:
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Expected one accessory object")
        accessory = FindMyAccessory.from_json(data)
        identifier = accessory.identifier or accessory.name or "AirTag"
        if identifier in identifiers:
            raise ValueError("Duplicate accessory identifier")
        identifiers.add(identifier)
        accessories.append(data)
    except Exception:
        raise SystemExit(
            f"Invalid or duplicate accessory in {file.name}. "
            "Check your selection."
        ) from None

with Path("airtags.json").open("x", encoding="utf-8") as output:
    json.dump(accessories, output, indent=2)

print(f"Created airtags.json with {len(accessories)} accessories.")
PY
```

This helper validates each selected object using the same library as the integration and refuses to overwrite an existing output file. It does not contact Apple or test location retrieval. The helper has not yet been tested with real exported AirTag data.

## Configuration

### 10. Open the setup form

![Illustrative guide: 11-config](docs/images/11-config.svg)



After reviewing the security notes, open **Settings → Devices & services → Add integration → Hybrid AirTag**.

| Field | What to enter |
| --- | --- |
| Account label | A friendly name, such as Apple Find My |
| Apple ID | Your Apple account email or sign-in identifier |
| Password | Your Apple account password, entered only in your trusted Home Assistant instance |
| Accessory JSON | Complete contents of the original single-accessory file or combined array |

The field is a multiline text input, not a file-upload control.

For multiple accessories, copy the combined file to the Mac clipboard:

```bash
pbcopy < ~/HybridAirTag/airtags.json
```

For one accessory, replace the example filename below with its actual filename:

```bash
pbcopy < "$HOME/HybridAirTag/devices/example.json"
```

Open your trusted Home Assistant instance in the Mac browser and paste into the accessory JSON field using **Command + V**. Do not paste into public websites, chats or issue trackers. Clear the clipboard afterward:

```bash
printf '' | pbcopy
```

### 11. Complete Apple authentication

![Illustrative guide: 12-2fa](docs/images/12-2fa.svg)



Submit the form. If Apple requires two-factor authentication, select an available method, request the verification code, and enter it directly in Home Assistant. FindMy.py documents SMS and trusted-device challenges; passkey-only authentication is not supported by the documented library flow.

Never share verification codes with anyone. If authentication fails, stop and check the logs without exposing secrets.

```mermaid
flowchart TD
    A[Setup form] --> B[Validate accessory JSON]
    B --> C[Apple login]
    C --> D{Verification required?}
    D -->|Yes| E[Choose method and enter code]
    D -->|No| F[Create configuration]
    E --> F
    F --> G[Poll location reports]
```

## Viewing locations

![Illustrative guide: 13-trackers](docs/images/13-trackers.svg)



![Illustrative guide: 14-map](docs/images/14-map.svg)



Open **Settings → Devices & services → Hybrid AirTag** and inspect the associated entities. The code is designed to create one device tracker per distinct imported accessory identifier. Actual entity IDs are assigned by Home Assistant.

Add a native Map card to a dashboard and select the tracker entities after valid coordinates become available. Compare each reported location with Find My and check its freshness. A successful installation or login alone does not establish that tracking works.

## Adding or removing accessories later

Version 0.2.1-beta.2 supports importing multiple accessories during initial setup. The current options flow does not implement accessory management. Only one integration configuration is supported by the current unique-ID logic.

To change the accessory list, the proposed workaround is to back up the system, retain the authorized original JSON files, remove the existing configuration, and configure it again with the complete desired list. This workaround has not been validated and may affect entity IDs, history and automations.

## Troubleshooting

| Problem | Suggested action |
| --- | --- |
| Repository not found | Check the URL and add it directly through Marketplace |
| Icon missing | Refresh the page; verify the repository image and Marketplace behavior |
| Incompatible HA version | Check the minimum version before installation |
| Integration missing after install | Restart and inspect system logs |
| Python unavailable or no matching distribution | Install Python 3.14.x and recreate the virtual environment as described above |
| Export fails | Check macOS compatibility and upstream instructions |
| Invalid accessory JSON | Use complete original objects or a valid combined array |
| Duplicate accessory | Select each accessory only once |
| Apple login or 2FA fails | Check supported authentication methods; avoid repeated attempts |
| No location | Check Find My, report freshness and sanitized HA logs |
| No compatible Mac | Install only; defer configuration until compatible data is available |

## Security and privacy

- Track only your own accessories or those you have explicit authorization to manage.
- Protect exported JSON, private keys, serialized Apple sessions, location data and backups.
- The integration stores serialized account state and accessory data in Home Assistant config-entry storage. Do not assume these values are encrypted at rest or that serialized account state excludes credentials.
- Use a trusted Home Assistant instance and secure network access. Review the implementation before entering real credentials.
- Never commit or attach credentials, verification codes, accessory JSON or unredacted location data to GitHub issues.
- Do not disable macOS security protections.
- This integration is experimental and is not an emergency, theft-recovery or safety-critical tracking service.

## Uninstallation

Remove the integration configuration under **Settings → Devices & services**, uninstall the package through Marketplace, and restart Home Assistant. Review any remaining sensitive local exports and backups. Removing the integration does not necessarily revoke Apple sessions or erase historical backups.

## Installation checklist

- [ ] Compatible Home Assistant and secure backup
- [ ] Repository added and integration installed
- [ ] Home Assistant restarted and logs reviewed
- [ ] Compatible Mac and authorized accessories confirmed
- [ ] Accessory JSON exported and selected
- [ ] Multiple-accessory array prepared if needed
- [ ] Security review completed
- [ ] Apple authentication completed
- [ ] Each tracker and its location verified

## Development

Run checks with:

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
python -m compileall -q custom_components
pytest
```

| Feature | Status |
| --- | --- |
| Marketplace installation | Reported successful |
| Apple authentication and supported 2FA | Implemented; real-world validation pending |
| Single and multiple accessory JSON import | Implemented; real-world validation pending |
| Location polling and tracker entities | Implemented; real-world validation pending |
| Accessory management after setup | Not implemented |
| Multiple account configurations | Not implemented |

## Support and references

- [Report an issue](https://github.com/hybridtech-br/hybrid-airtag/issues)
- [FindMy.py documentation](https://docs.mikealmel.ooo/FindMy.py/)
- [Accessory export instructions](https://docs.mikealmel.ooo/FindMy.py/getstarted/02-fetching.html)
- [Integration source code](custom_components/hybrid_airtag/)

When reporting an issue, include the Home Assistant version, integration version, macOS version if relevant, and sanitized error messages. Never include credentials or accessory data.

## Disclaimer

Hybrid AirTag is an independent community project and is not affiliated with, endorsed by, or supported by Apple Inc. Apple, AirTag, and Find My are trademarks of Apple Inc.

**HYBRID Tecnologia Inteligente**
