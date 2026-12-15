# Security and privacy

HYBRID AirTag is experimental. Do not use it as a safety-critical tracker.

## Sensitive information

Accessory JSON files contain private cryptographic material. Account session
state contains sensitive authentication tokens. Treat both as credentials.
Never post them in issues, logs, screenshots, or support requests.

The 0.2.1-beta.2 release candidate removes the Apple password from newly
serialized account state and migrates version-1 entries. Offline regression
checks passed; live session restoration remains unverified. Historical backups
may retain passwords.

Home Assistant configuration storage is not an encrypted credential vault
provided by this integration. Restrict access to the configuration directory,
protect backups with encryption where supported, and keep backup recovery
keys separate. Do not manually edit Home Assistant internal storage files.

Location entities intentionally expose coordinates to Home Assistant.
Review recorder retention, dashboard access and external integrations before
using real accessories.

The dedicated diagnostics module returns only aggregate counts, versions and
update status. It does not make other Home Assistant logs or backups safe
to publish.

## Reporting a vulnerability

Use GitHub private vulnerability reporting if enabled:
https://github.com/hybridtech-br/hybrid-airtag/security/advisories/new

If unavailable, request a private reporting channel without including
sensitive details in a public issue.

## Release limitations

Real accessory import, Apple authentication, session restoration and ARM64
Home Assistant operation remain unverified. Do not disable macOS security
protections to obtain accessory data.
