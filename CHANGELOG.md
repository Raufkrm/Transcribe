# 🎧 Transcriptor – Video → Transcript (+NL)

Fast, offline video/audio transcription and translation tool built in Python with Faster-Whisper and Argos Translate.

---

## ⬇️ [Download Latest Version](https://github.com/Raufkrm/Transcribe/releases/latest/download/VideoTranscriber_windows_x64.zip)

You can always get the newest build from the link above.  
Each release also includes a `SHA256.txt` file for verification.

---

## 🗒️ Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased]
- Planned improvements:
  - Add multilingual model selection
  - Add online translation fallback
  - Refine VAD for long recordings

---

## [v0.1.0-alpha.1] - 2025-10-12
### Added
- First pre-release build.
- GPU detection with safe CPU fallback.
- Fixed VAD crash when model missing.
- UI improvements and full English localization.
- Added “Donate” button linking to Buy Me a Coffee.

### Known issues
- GPU mode requires CUDA/cuDNN setup.
- Argos translation accuracy varies.
