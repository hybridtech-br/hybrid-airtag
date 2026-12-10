# Contributing

Thanks for helping with Hybrid AirTag. The integration is experimental; changes involving Apple authentication or Find My cryptography require particular care.

## Development environment (Windows 11)

### HOST — Windows 11 / PowerShell

Install Python 3.12, Git, and Visual Studio Code. Then:

```powershell
git clone https://github.com/hybridtech-br/hybrid-airtag.git
cd hybrid-airtag
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Run checks:

```powershell
ruff check .
ruff format --check .
pytest
```

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` directly instead.

## Home Assistant testing

Copy `custom_components/hybrid_airtag` into the Home Assistant configuration's `custom_components` directory, restart Home Assistant, and inspect the logs. Do not use a real Apple account while testing unfinished authentication code.

## Contribution rules

- Never commit credentials, 2FA codes, cookies, private keys, exported reports, or personal location data.
- Add tests for behavior changes.
- Keep translations in `strings.json` and `translations/` synchronized.
- Do not claim live AirTag tracking until the Find My implementation has been independently tested.
- Document Apple API/library limitations and licensing implications.
