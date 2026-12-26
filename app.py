import streamlit as st
import whisper
import tempfile
import os
import time
import shutil
import html
import textwrap
import subprocess
import wave
from pathlib import Path
import numpy as np

st.set_page_config(page_title="Echo Studio", page_icon="🎙️", layout="centered")

def render(markup):
    st.html(textwrap.dedent(markup).strip())

def find_ffmpeg():
    found = shutil.which("ffmpeg")
    if found:
        return found
    roots = [Path(os.environ[k]) / "Microsoft" / "WinGet" / "Packages"
             for k in ("LOCALAPPDATA", "ProgramFiles") if os.environ.get(k)]
    for root in roots:
        if root.is_dir():
            for folder in root.glob("*FFmpeg*"):
                for exe in folder.rglob("ffmpeg.exe"):
                    return str(exe)
    return None

ffmpeg_path = find_ffmpeg()
if ffmpeg_path:
    os.environ["PATH"] = str(Path(ffmpeg_path).parent) + os.pathsep + os.environ.get("PATH", "")

render("""
<style>
.stApp {background:linear-gradient(165deg,#fff 0%,#f5f8f6 25%,#c8dcd3 52%,#4b796a 78%,#204f40 100%);color:#172622;}
[data-testid="stHeader"]{background:transparent;}
.block-container{max-width:690px;padding-top:3rem;padding-bottom:3rem;}
section[data-testid="stSidebar"]{background:#f6f8f6;border-right:1px solid #d8e3dc;}
.hero{text-align:center;padding:20px 0 25px;}
.tag{display:inline-block;background:#fff;border:1px solid #e0e8e3;border-radius:30px;padding:8px 18px;color:#285c4c;font-size:13px;box-shadow:0 4px 14px #183d2810;}
.hero h1{font-size:clamp(46px,8vw,72px);font-weight:600;letter-spacing:-3px;color:#152b23;margin:20px 0 10px;line-height:1.1;}
.hero p{font-size:16px;color:#496358;margin:0;}
.glass{background:rgba(255,255,255,.30);border:1px solid rgba(255,255,255,.8);border-radius:36px;padding:28px;box-shadow:0 15px 45px #183e2c12;backdrop-filter:blur(24px);}
.glass h3{color:#172622;font-size:20px;font-weight:600;margin:0;}
.glass p{color:#456155;margin:6px 0;}
.orb-wrap{display:flex;justify-content:center;padding:30px 0 12px;}
.orb{width:100px;height:100px;border-radius:50%;display:grid;place-items:center;background:#285d4c;color:white;font-size:38px;box-shadow:0 0 0 12px #ffffff50,0 8px 28px #214b3960;animation:pulse 3s infinite;}
@keyframes pulse{50%{transform:scale(1.05);box-shadow:0 0 0 18px #ffffff45,0 8px 30px #214b3960}}
.waves{height:65px;display:flex;align-items:center;justify-content:center;gap:6px;}
.waves span{width:4px;height:15px;border-radius:8px;background:#39705e;animation:wave 1.5s infinite ease-in-out;}
.waves span:nth-child(3n){animation-delay:.2s}.waves span:nth-child(4n){animation-delay:.5s}
@keyframes wave{0%,100%{height:12px;opacity:.4}50%{height:46px;opacity:1}}
.status{text-align:center;color:#244c3d;font-size:13px;padding:12px;}
div[data-testid="stMetric"]{background:#ffffffc9;border:1px solid white;border-radius:22px;padding:16px;color:#20382d;}
div[data-testid="stMetric"] [data-testid="stMetricLabel"],
div[data-testid="stMetric"] [data-testid="stMetricValue"]{color:#20382d !important;-webkit-text-fill-color:#20382d !important;}
.stButton button,.stDownloadButton button{border-radius:24px!important;border:1px solid #ffffffaa!important;color:#ffffff !important;-webkit-text-fill-color:#ffffff !important;transition:transform .2s;}
.stButton button[kind="primary"]{background:#285d4c!important;color:white!important;}
.stButton button:hover,.stDownloadButton button:hover{transform:translateY(-2px);}
textarea{border-radius:18px!important;}
/* Keep text clearly white inside dark/black main-area text boxes (works across Streamlit versions) */
[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="textarea"],
[data-testid="stMain"] [data-baseweb="textarea"] textarea,
[data-testid="stMain"] input,
.stTextArea textarea,
textarea[aria-label="Your transcription"],
textarea[aria-label="Translated text"]{
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    caret-color:#ffffff !important;
    background-color:#1e2421 !important;
    font-family:"Segoe UI","Nirmala UI","Nirmala Text","Noto Sans Devanagari","Noto Sans Malayalam",system-ui,sans-serif !important;
}
[data-testid="stMain"] textarea::placeholder,
.stTextArea textarea::placeholder{
    color:#cfd8d3 !important;
    -webkit-text-fill-color:#cfd8d3 !important;
    opacity:1 !important;
}
/* Also ensure labels above the transcription/translation boxes stay legible */
[data-testid="stMain"] [data-testid="stWidgetLabel"] p{
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
}
.footer{text-align:center;color:#edf6f0;font-size:12px;padding:35px 0;}

/* Explicit light sidebar colors, independent of Streamlit theme */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] small,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color:#173b30 !important;
    -webkit-text-fill-color:#173b30 !important;
}
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea,
section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-baseweb="base-input"],
section[data-testid="stSidebar"] [data-baseweb="textarea"] {
    background-color:#ffffff !important;
    color:#173b30 !important;
    -webkit-text-fill-color:#173b30 !important;
    border-color:#9bb6a9 !important;
}
section[data-testid="stSidebar"] input::placeholder,
section[data-testid="stSidebar"] textarea::placeholder {
    color:#55776a !important;
    -webkit-text-fill-color:#55776a !important;
    opacity:1 !important;
}
section[data-testid="stSidebar"] svg {color:#285d4c !important;fill:#285d4c !important;}
section[data-testid="stSidebar"] [role="slider"] {background-color:#285d4c !important;}

/* Native Streamlit recorder inside the capture card */
[data-testid="stVerticalBlockBorderWrapper"]:has(.capture-heading) {
    background:rgba(255,255,255,.35);
    border:1px solid rgba(255,255,255,.85);
    border-radius:32px;
    padding:24px;
    box-shadow:0 15px 45px #183e2c12;
    backdrop-filter:blur(24px);
}
.capture-heading h3{color:#173b30;font-size:24px;font-weight:600;margin:0 0 6px;}
.capture-heading p{color:#345b4c;font-size:14px;margin:0 0 16px;}
.capture-hint{text-align:center;color:#345b4c;font-size:12px;margin-top:8px;}
@media(prefers-reduced-motion:reduce){.orb,.waves span{animation:none;}}
</style>
""")

@st.cache_resource(show_spinner=False)
def load_model(name):
    return whisper.load_model(name)

for key, default in {
    "transcript": "",
    "detected": "",
    "elapsed": 0.0,
    "translation": "",
    "translation_detected": "",
    "translation_elapsed": 0.0,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def write_temp_wav(audio_bytes):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp:
        temp.write(audio_bytes)
        return temp.name

def remove_temp_file(path):
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass

def preprocess_audio(raw_path):
    """Resample to 16 kHz mono PCM, cut mic rumble/hiss, and normalize volume for Whisper."""
    if not ffmpeg_path:
        return raw_path, False
    cleaned_fd, cleaned_path = tempfile.mkstemp(suffix="_clean.wav")
    os.close(cleaned_fd)
    cmd = [
        ffmpeg_path,
        "-y",
        "-i", raw_path,
        "-vn",
        "-af", "highpass=f=80,lowpass=f=7600,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        cleaned_path,
    ]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=30)
        if proc.returncode == 0 and os.path.exists(cleaned_path) and os.path.getsize(cleaned_path) > 44:
            return cleaned_path, True
    except (OSError, subprocess.SubprocessError):
        pass
    remove_temp_file(cleaned_path)
    return raw_path, False

def format_timestamp(seconds):
    total = max(0, int(round(seconds)))
    mins, secs = divmod(total, 60)
    return f"{mins:02d}:{secs:02d}"

def load_wav_mono_16k(wav_path):
    """Read a WAV file as float32 mono samples at its sample rate (16 kHz after preprocess)."""
    temp_pcm = None
    read_path = wav_path
    try:
        try:
            with wave.open(read_path, "rb") as wf:
                if wf.getnchannels() != 1 or wf.getsampwidth() != 2:
                    raise wave.Error("Need 16-bit mono PCM")
                sr = wf.getframerate()
                raw = wf.readframes(wf.getnframes())
        except (wave.Error, EOFError):
            if not ffmpeg_path:
                return None, None
            fd, temp_pcm = tempfile.mkstemp(suffix="_spk.wav")
            os.close(fd)
            subprocess.run(
                [ffmpeg_path, "-y", "-i", wav_path, "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", temp_pcm],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30,
            )
            with wave.open(temp_pcm, "rb") as wf:
                sr = wf.getframerate()
                raw = wf.readframes(wf.getnframes())
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        return samples, sr
    except Exception:
        return None, None
    finally:
        if temp_pcm:
            remove_temp_file(temp_pcm)

def extract_voice_fingerprint(samples, sr):
    """Compute a robust voiced-frame acoustic fingerprint (spectral timbre + pitch) for speaker grouping."""
    if samples is None or len(samples) < int(0.2 * sr):
        return None
    x = samples - np.mean(samples)
    global_rms = float(np.sqrt(np.mean(x * x)) + 1e-8)
    if global_rms < 1e-4:
        return None
    x = x / global_rms

    # Split into overlapping 32 ms frames (16 ms hop) and keep only active speech frames
    frame_len = max(128, int(0.032 * sr))
    hop = max(64, int(0.016 * sr))
    if len(x) < frame_len:
        return None
    window = np.hanning(frame_len).astype(np.float32)
    freqs = np.fft.rfftfreq(frame_len, d=1.0 / sr)
    edges = np.geomspace(80.0, min(4200.0, sr / 2.0 - 1.0), 17)  # 16 log-spaced bands
    band_masks = [(freqs >= lo) & (freqs < hi) for lo, hi in zip(edges[:-1], edges[1:])]

    frame_energies = []
    frame_bands = []
    frame_pitches = []
    min_lag = max(1, int(sr / 360))
    max_lag = max(min_lag + 1, int(sr / 75))

    for start in range(0, len(x) - frame_len + 1, hop):
        frame = x[start:start + frame_len]
        rms = float(np.sqrt(np.mean(frame * frame)))
        frame_energies.append(rms)
        if rms < 0.35:
            continue
        spec = np.abs(np.fft.rfft(frame * window))
        b = [np.log1p(float(np.mean(spec[m]))) if np.any(m) else 0.0 for m in band_masks]
        frame_bands.append(b)
        # Lightweight frame pitch estimate
        ac = np.correlate(frame, frame, mode="full")[frame_len - 1:]
        if max_lag < len(ac) and ac[0] > 1e-6:
            peak_idx = min_lag + int(np.argmax(ac[min_lag:max_lag]))
            if ac[peak_idx] / ac[0] > 0.3:
                frame_pitches.append(sr / float(peak_idx))

    if len(frame_bands) < 3:
        return None

    bands_arr = np.asarray(frame_bands, dtype=np.float32)
    mean_bands = np.mean(bands_arr, axis=0)
    # Subtract average level so volume doesn't bias speaker identity
    mean_bands = mean_bands - np.mean(mean_bands)
    mean_bands = mean_bands / (np.std(mean_bands) + 1e-6)

    if frame_pitches:
        f0 = float(np.median(frame_pitches))
        pitch_feat = (np.log(f0) - np.log(160.0)) * 2.5
    else:
        pitch_feat = 0.0

    vec = np.concatenate([mean_bands, np.array([pitch_feat], dtype=np.float32)])
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm > 1e-6 else None

def format_with_speakers(segments, wav_path, max_speakers=4):
    """Group Whisper segments by acoustic speaker similarity and format with Speaker labels + timestamps."""
    clean_segs = [s for s in (segments or []) if s.get("text", "").strip()]
    if not clean_segs:
        return ""
    if len(clean_segs) == 1:
        s = clean_segs[0]
        return f"Speaker 1 [{format_timestamp(s['start'])} - {format_timestamp(s['end'])}]: {s['text'].strip()}"

    samples, sr = load_wav_mono_16k(wav_path)
    centroids = []
    counts = []
    labels = []
    similarity_threshold = 0.88  # voiced-frame spectral+pitch cosine similarity

    for seg in clean_segs:
        fp = None
        if samples is not None and sr:
            a = max(0, int(seg["start"] * sr))
            b = min(len(samples), int(seg["end"] * sr))
            if b > a:
                fp = extract_voice_fingerprint(samples[a:b], sr)

        if fp is None:
            labels.append(labels[-1] if labels else 0)
            continue

        if not centroids:
            centroids.append(fp.copy())
            counts.append(1)
            labels.append(0)
            continue

        sims = [float(np.dot(fp, c)) for c in centroids]
        best_idx = int(np.argmax(sims))
        best_sim = sims[best_idx]

        if best_sim < similarity_threshold and len(centroids) < max_speakers:
            centroids.append(fp.copy())
            counts.append(1)
            labels.append(len(centroids) - 1)
        else:
            n = counts[best_idx]
            updated = (centroids[best_idx] * n + fp) / (n + 1)
            norm = float(np.linalg.norm(updated))
            centroids[best_idx] = updated / norm if norm > 1e-6 else updated
            counts[best_idx] = n + 1
            labels.append(best_idx)

    # Merge consecutive segments from the same speaker for cleaner reading
    merged = []
    for seg, spk in zip(clean_segs, labels):
        txt = seg["text"].strip()
        if merged and merged[-1]["spk"] == spk:
            merged[-1]["end"] = seg["end"]
            merged[-1]["text"] += " " + txt
        else:
            merged.append({"spk": spk, "start": seg["start"], "end": seg["end"], "text": txt})

    lines = [
        f"Speaker {m['spk'] + 1} [{format_timestamp(m['start'])} - {format_timestamp(m['end'])}]: {m['text']}"
        for m in merged
    ]
    return "\n".join(lines)

def run_whisper(audio_bytes, model_name, task, language, beam_size, initial_prompt=None, enhance=True, label_speakers=False, max_speakers=4):
    raw_path = None
    target_path = None
    created_cleaned = False
    try:
        raw_path = write_temp_wav(audio_bytes)
        if enhance:
            target_path, created_cleaned = preprocess_audio(raw_path)
        else:
            target_path = raw_path
        model = load_model(model_name)
        start = time.perf_counter()
        use_fp16 = (model.device.type == "cuda")
        # NOTE: Do NOT combine beam_size > 1 with best_of or multi-temperature fallback tuple,
        # which triggers a known openai-whisper tensor mismatch: "Expected size 5 but got size 1".
        transcribe_kwargs = {
            "language": language,
            "task": task,
            "beam_size": beam_size if beam_size and beam_size > 1 else None,
            "temperature": 0.0,
            "compression_ratio_threshold": 2.4,
            "logprob_threshold": -1.0,
            "no_speech_threshold": 0.6,
            "initial_prompt": initial_prompt,
            "condition_on_previous_text": False,
            "fp16": use_fp16,
            "verbose": False,
        }
        if transcribe_kwargs["beam_size"]:
            transcribe_kwargs["patience"] = 1.0
        try:
            result = model.transcribe(target_path, **transcribe_kwargs)
        except RuntimeError as err:
            if "Sizes of tensors must match" in str(err):
                # Safe greedy fallback (batch size 1)
                fallback_kwargs = dict(transcribe_kwargs)
                fallback_kwargs["beam_size"] = None
                fallback_kwargs.pop("patience", None)
                result = model.transcribe(target_path, **fallback_kwargs)
            else:
                raise
        elapsed = time.perf_counter() - start
        if label_speakers:
            text = format_with_speakers(result.get("segments", []), target_path, max_speakers=max_speakers)
            if not text:
                text = result.get("text", "").strip()
        else:
            text = result.get("text", "").strip()
        return text, result.get("language", "") or "unknown", elapsed
    finally:
        if created_cleaned:
            remove_temp_file(target_path)
        remove_temp_file(raw_path)

with st.sidebar:
    st.title("⚙️ Studio settings")
    st.caption("Customize how Echo listens.")
    model_name = st.selectbox("AI model", ["tiny","base","small","small.en","medium","turbo"], index=2,
                              help="Small is a good balance for CPU. Medium and Turbo are heavier.")
    language = st.selectbox(
        "Spoken language",
        ["English", "Malayalam", "Hindi", "Auto detect"],
        index=3,
        help="Auto detect supports Hindi, Malayalam, English, and 90+ languages. Select the specific language for best native script accuracy.",
    )
    beam = st.slider("Beam search", 1, 10, 5, help="More candidates may help accuracy, but take longer.")
    context = st.text_area("Custom vocabulary", placeholder="Python, TinkerHub, Kochi, Whisper...",
                           help="Optional hints. Use only words relevant to the recording.")
    enhance_audio = st.checkbox(
        "Enhance audio",
        value=True,
        help="Resamples to 16 kHz mono, removes mic rumble/hiss (80–7600 Hz), and normalizes voice volume before Whisper decodes.",
    )
    label_speakers = st.checkbox(
        "Label multiple speakers",
        value=True,
        help="Groups segments by voice pitch & timbre into Speaker 1, Speaker 2, etc. with timestamps (runs locally, no API key needed).",
    )
    max_speakers = st.slider(
        "Max speakers",
        2, 6, 4,
        disabled=not label_speakers,
        help="Upper limit on distinct speaker labels detected.",
    )
    st.divider()
    st.markdown("**Recommended:** `small` for English · `medium` for Malayalam/Hindi accuracy (beam 5).")
    st.caption("Audio is processed locally after model weights are downloaded.")
    with st.expander("Diagnostics"):
        import torch
        st.write("Streamlit:", st.__version__)
        st.write("PyTorch:", torch.__version__)
        st.write("Device:", "CUDA" if torch.cuda.is_available() else "CPU")
        st.write("FFmpeg:", ffmpeg_path or "Not found")
        st.write("Script:", str(Path(__file__).resolve()))

lang = {"English":"en","Malayalam":"ml","Hindi":"hi","Auto detect":None}[language]

render("""
<div class="hero">
<div class="tag">⌁ &nbsp; echo.</div>
<h1>AI-Powered<br>Recording Made Simple</h1>
<p>Speak naturally. Let your words come to life.</p>
</div>
""")

# One recording card: the microphone inside is the real Streamlit recorder.
with st.container(border=True):
    render("""
    <div class="capture-heading">
    <h3>Capture your voice</h3>
    <p>Tap the microphone below to start and stop recording.</p>
    </div>
    """)
    audio = st.audio_input("Capture your voice", label_visibility="collapsed", key="capture_voice")
    render("""<div class="capture-hint">Malayalam · Hindi · English</div>""")

if audio is not None:
    audio_bytes = audio.getvalue()
    st.audio(audio_bytes, format="audio/wav")

    col_transcribe, col_translate = st.columns(2)
    transcribe_clicked = col_transcribe.button("Transcribe audio", type="primary", use_container_width=True)
    translate_clicked = col_translate.button("Translate to English", use_container_width=True)

    if transcribe_clicked:
        if not audio_bytes:
            st.error("Recorded audio is empty. Please record again.")
        elif model_name.endswith(".en") and lang != "en":
            st.error("small.en supports English only. Choose English or a multilingual model (e.g. small).")
        elif not ffmpeg_path:
            st.error("FFmpeg is not visible to Python. Install FFmpeg or add its bin folder to PATH, then restart Streamlit.")
        else:
            try:
                with st.spinner(f"Loading Whisper {model_name} and transcribing…"):
                    text, detected_lang, elapsed = run_whisper(
                        audio_bytes=audio_bytes,
                        model_name=model_name,
                        task="transcribe",
                        language=lang,
                        beam_size=beam,
                        initial_prompt=context.strip() or None,
                        enhance=enhance_audio,
                        label_speakers=label_speakers,
                        max_speakers=max_speakers,
                    )
                if not text:
                    st.warning("No speech detected. Try speaking louder/closer to the mic or checking your microphone input.")
                else:
                    st.session_state.transcript = text
                    st.session_state.detected = detected_lang
                    st.session_state.elapsed = elapsed
                    st.session_state.translation = ""
                    st.session_state.translation_detected = ""
                    st.session_state.translation_elapsed = 0.0
                    st.session_state.pop("editor", None)
                    st.session_state.pop("translation_editor", None)
                    st.success("✦ Transcription complete!")
            except Exception as exc:
                st.error(f"Transcription failed: {exc}")

    if translate_clicked:
        if not audio_bytes:
            st.error("Recorded audio is empty. Please record again.")
        elif model_name.endswith(".en"):
            st.error("small.en supports English only. Choose a multilingual model such as small to translate.")
        elif model_name == "turbo":
            st.error("The turbo model does not support translation. Switch to small, base, or medium to translate to English.")
        elif not ffmpeg_path:
            st.error("FFmpeg is not visible to Python. Install FFmpeg or add its bin folder to PATH, then restart Streamlit.")
        else:
            try:
                if lang == "en":
                    st.info("Tip: Spoken language is set to English. Choose Malayalam, Hindi, or Auto detect if you are translating non-English speech.")
                with st.spinner(f"Loading Whisper {model_name} and translating to English…"):
                    translated_text, detected_lang, elapsed = run_whisper(
                        audio_bytes=audio_bytes,
                        model_name=model_name,
                        task="translate",
                        language=lang,
                        beam_size=beam,
                        initial_prompt=None,
                        enhance=enhance_audio,
                        label_speakers=label_speakers,
                        max_speakers=max_speakers,
                    )
                if not translated_text:
                    st.warning("No speech detected to translate. Try speaking closer to the mic or switching Spoken language to Auto detect.")
                else:
                    st.session_state.translation = translated_text
                    st.session_state.translation_detected = detected_lang
                    st.session_state.translation_elapsed = elapsed
                    st.session_state.pop("translation_editor", None)
                    st.success("English translation complete!")
            except Exception as exc:
                st.error(f"Translation failed: {exc}")

if st.session_state.transcript:
    render("""
    <div class="glass">
    <h3>✦ Your words, decoded.</h3>
    <p>Review, edit or download your transcription.</p>
    </div>
    """)
    a,b,c = st.columns(3)
    a.metric("🌍 Language", st.session_state.detected.upper())
    b.metric("📝 Words", len(st.session_state.transcript.split()))
    c.metric("⚡ Processing", f"{st.session_state.elapsed:.2f}s")
    edited = st.text_area("Your transcription", value=st.session_state.transcript,
                          height=180, key="editor")
    a,b = st.columns(2)
    a.download_button("⬇ Download TXT", edited, "echo_transcription.txt", "text/plain", use_container_width=True)
    if b.button("🗑 Clear transcript", use_container_width=True):
        for key in ("transcript", "detected", "elapsed", "editor", "translation", "translation_detected", "translation_elapsed", "translation_editor"):
            st.session_state.pop(key, None)
        st.rerun()

if st.session_state.translation:
    st.subheader("🌐 English translation")
    ta, tb, tc = st.columns(3)
    ta.metric("🌍 Source", (st.session_state.translation_detected or "auto").upper())
    tb.metric("📝 Words", len(st.session_state.translation.split()))
    tc.metric("⚡ Processing", f"{st.session_state.translation_elapsed:.2f}s")
    translated_edited = st.text_area("Translated text", value=st.session_state.translation, height=160, key="translation_editor")
    st.download_button("⬇ Download English translation", translated_edited, "echo_translation.txt", "text/plain", use_container_width=True)

render("""
<div class="footer">echo. &nbsp; · &nbsp; Powered by Whisper<br><br>BUILT FOR CURIOUS MINDS ✦</div>
""")
