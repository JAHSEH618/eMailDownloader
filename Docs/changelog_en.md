# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-01-15

### Added

- **Multi-Provider Support**: Added built-in support for **China Mobile 139 Mail** (`imap.139.com`) alongside Netease and Custom IMAP.
- **Provider Selection Wizard**: Integrated a provider selection step in the interactive setup.
- **English Support**: Renamed all scripts and documentation files from Chinese to English standard names (e.g., `start_downloader.bat`, `README.md`).
- **New Documentation**: Added a professional English `README_EN.md` and set Chinese `README.md` as default.
- **Troubleshooting**: Added comprehensive troubleshooting guides in `Docs/`.

### Changed

- **Core Refactoring**: Extracted core downloading logic into a shared `downloader.py` module to reduce code duplication.
- **Platform Folders**: Renamed platform-specific folders to `Windows`, `Mac`, and `Linux`.
- **Startup Scripts**: Updated all startup scripts to support the new modular structure and branding.

---

## [1.1.0] - 2024-11-08

### Changed

- **Download Order**: Optimized download order to fetch "Sent" emails first, then "Inbox". This ensures sent items are prioritized during backup.
- **Config Defaults**: Updated default folder list in `easy_mail_downloader.py` and `mail_config.json.example`.

### Fixed

- Fixed minor issues with folder selection logic in interactive mode.

---

## [1.0.0] - 2024-11-08

### Added

- **Initial Release**: First public release of the Enterprise Email Downloader.
- **Interactive Wizard**: Step-by-step guide for non-technical users.
- **Smart Resume**: Support for skipping already downloaded emails.
- **Multi-threading**: Integrated thread pool for faster downloading.
- **Complete Backup**: Feature to save full email content (HTML/Text), attachments, and metadata.
- **Cross-Platform**: Support for Windows, macOS, and Linux with dedicated startup scripts.
