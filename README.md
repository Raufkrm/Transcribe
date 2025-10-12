# 🎧 Transcriptor – Video → Transcript (+NL)

Fast, offline transcription and translation tool built with **Python**, **Faster-Whisper**, and **Argos Translate**.

---

## ⬇️ [Download Latest Version](https://github.com/Raufkrm/Transcribe/releases/latest/download/VideoTranscriber_windows_x64.zip)

**👉 Always get the newest build** here — this link auto-updates whenever you publish a new (pre-)release on GitHub.  
Each build includes:
- `VideoTranscriber.exe` – the standalone Windows app
- `SHA256.txt` – for checksum verification

---

## ✨ Features

- 🎤 Transcribes video & audio automatically (MP4, MKV, MOV, MP3, WAV…)
- 🌍 Offline English → Dutch translation (Argos Translate)
- 🧠 Whisper-based models: `tiny` → `large-v3`
- ⚡ GPU acceleration (CUDA) auto-detected if available
- 🕶️ Dark mode + full bilingual UI (English / Dutch)
- 💾 Exports `.docx` files with transcripts & translations
- 💸 [Donate a Coffee](https://buymeacoffee.com/raufkrm) — support development ❤️

---

## 🧰 How to Use

1. Download the latest `.zip` from the link above.
2. Extract it anywhere (e.g., Desktop).
3. Run `VideoTranscriber.exe`.
4. Select your video file, model, and options.
5. Click **Start** to transcribe.

No installation required.

---

## 🧪 Development Setup (Optional)

If you want to build or modify it yourself:

```bash
git clone https://github.com/Raufkrm/Transcribe.git
cd Transcribe
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pyinstaller --onefile --noconsole Transcribe_gui.py
