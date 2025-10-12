# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]
### Planned
- Improve transcription accuracy (hybrid Whisper + VAD model)
- Add GPU stability checks and better error messages
- Add auto-updater and online translation toggle
- Enhance UI polish and responsiveness

---

## [v0.1.0-alpha.1] - 2025-10-12
### Added
- Initial **pre-release** version.
- Offline transcription via **Faster-Whisper**.
- Optional offline Dutch translation using **Argos Translate**.
- Built-in **GPU detection** with safe CPU fallback.
- **VAD (Voice Activity Detection)** toggle for smarter segmenting.
- **Dark mode** and **English/Dutch language switching**.
- Export to **.docx** with both original and translated text.
- Added **Donate button** linking to BuyMeACoffee.

### Fixed
- Resolved crash during empty audio segment handling.
- Improved progress bar stability during transcription.

### Known Issues
- GPU mode may crash if CUDA 12+ is missing (`cublas64_12.dll`).
- Translations may still be inconsistent for long-form text.
- First startup can be slow while models download.
