# 🎙️ Echo Studio

**Echo Studio** is a local AI voice transcription and translation app built with Streamlit, OpenAI Whisper, PyTorch, and FFmpeg. Record directly in your browser to get noise-cleaned audio, transcripts (English, Malayalam, Hindi & 90+ languages), English translations, multi-speaker labels with timestamps, and instant `.txt` exports—all processed offline.

Built for students, journalists, teams, and multilingual creators who want fast, private speech-to-text without cloud uploads.

## ✨ Features

- **In-browser voice recording** using Streamlit's native audio recorder
- **Automatic FFmpeg audio enhancement** — resamples to 16 kHz mono PCM, removes mic rumble/hiss (80–7600 Hz), and normalizes voice volume
- **Local OpenAI Whisper transcription** — supports English, Malayalam, Hindi, and 90+ languages
- **Translate to English** — convert non-English speech directly into English
- **Multi-speaker labeling** — groups segments by voice pitch & timbre into `Speaker 1`, `Speaker 2`, … with `MM:SS` timestamps (runs 100% locally, no API keys required)
- **Edit & export** — review, edit, and download transcripts or translations as UTF-8 `.txt` files
- **Indic script font support** — includes Devanagari/Malayalam font fallbacks (`Nirmala UI`, `Noto Sans`) for crisp rendering
- **Privacy-first** — after a Whisper model is downloaded once, all processing happens locally on your machine

## 🛠️ Requirements

- **Python 3.12** (recommended for Whisper & PyTorch compatibility)
- **FFmpeg** installed and available on your `PATH`
- Optional: NVIDIA GPU with CUDA-enabled PyTorch for faster transcription on larger models

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/Nahas-00/echostudio.git
cd echostudio
```

### 2. Create a virtual environment

**Windows (PowerShell):**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify FFmpeg is available
```bash
ffmpeg -version
```

### 5. Run Echo Studio
```bash
streamlit run app.py
```

Open the local URL printed in your terminal (usually `http://localhost:8501`).

## 💡 Tips for Best Accuracy

- **Malayalam / Hindi transcription:** Select the **`medium`** model (or **`turbo`** for fast transcription only), explicitly choose **Malayalam** or **Hindi** in **Spoken language**, and leave **Custom vocabulary** empty unless adding hints in that script.
- **Translation to English:** Use a multilingual model (`tiny`, `base`, `small`, or `medium`). Do **not** use `small.en` (English-only) or `turbo` (not trained for translation).
- **Multiple speakers:** Keep **Label multiple speakers** enabled and adjust **Max speakers** (2–6) in the sidebar.
- **GPU acceleration (optional):** Install a CUDA build of PyTorch matching your GPU driver instead of the default CPU wheel for much faster `medium` / `turbo` inference.

## 🧰 Tech Stack

- [Streamlit](https://streamlit.io/)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [PyTorch](https://pytorch.org/)
- [NumPy](https://numpy.org/)
- [FFmpeg](https://ffmpeg.org/)

## 📄 License

This project is licensed under the [MIT License](LICENSE).
