# === Transcribe_gui.py (offline-only, full) ===
import os, sys, tempfile, datetime, threading, queue, subprocess, pathlib, shutil, traceback, webbrowser

import tkinter as tk
from tkinter import ttk, filedialog

# ----- optional drag & drop -----
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    HAS_DND = True
except Exception:
    HAS_DND = False


# =============================
# crash logger (keep UI alive)
# =============================
def _appdata_dir():
    base = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "Transcriptor")
    os.makedirs(base, exist_ok=True)
    return base


def _install_crash_hook():
    log_file = os.path.join(_appdata_dir(), "last_crash.txt")

    def _hook(exc_type, exc, tb):
        try:
            with open(log_file, "w", encoding="utf-8") as f:
                traceback.print_exception(exc_type, exc, tb, file=f)
        except Exception:
            pass
        # Do not kill the process—leave UI running.

    sys.excepthook = _hook


_install_crash_hook()

# ----- safe defaults -----
os.environ.setdefault("CT2_USE_CUDA", "0")                      # flipped at runtime if GPU truly usable
os.environ.setdefault("ORT_PROVIDERS", "CPUExecutionProvider")  # keep VAD (onnxruntime) on CPU

# =============================
# i18n strings
# =============================
STRINGS = {
    "nl": {
        "title": "Video → Transcript (+NL) • Whisper GUI",
        "video_file": "Videobestand:",
        "browse": "Bladeren…",
        "output_folder": "Uitvoermap:",
        "doc_title": "Documenttitel:",
        "whisper_model": "Whisper-model:",
        "hint_model": "(kleiner = sneller; large = beste kwaliteit maar heel traag)",
        "translate_checkbox": "Vertalen naar Nederlands (offline, Argos)",
        "vad_checkbox": "Stiltefilter (VAD) inschakelen",
        "start": "Start",
        "quit": "Afsluiten",
        "donate": "Doneren…",
        "language": "Taal:",
        "language_value_nl": "Nederlands",
        "language_value_en": "Engels",
        "dark_mode": "Donkere modus",
        "gpu": "GPU-versnelling",
        "gpu_na": "GPU niet beschikbaar",
        "gpu_on": "GPU: aan (runtime OK)",
        "gpu_off": "GPU: uit (driver/CUDA/cuDNN niet volledig)",
        "gpu_lib_missing": "GPU bibliotheek ontbreekt: {name} ({err})",
        "starting": "Bezig…",
        "missing_file": "Bestand ontbreekt",
        "choose_valid_file": "Kies een geldig video-/audiobestand.",
        "missing_folder": "Map ontbreekt",
        "choose_valid_folder": "Kies een geldige uitvoermap.",
        "ffmpeg_missing": "FFmpeg niet gevonden. Installeer FFmpeg of plaats ffmpeg\\bin\\ffmpeg.exe naast deze app.",
        "output": "Uitvoer",
        "extracting_audio": "Audio extraheren…",
        "transcribing": "Transcriberen met Whisper ({})…",
        "transcription_done": "Transcriptie voltooid.",
        "translating": "Vertalen naar Nederlands…",
        "translation_done": "Vertaling voltooid.",
        "writing_docx": "Schrijven naar .docx…",
        "done_saved": "Klaar → {}",
        "error": "Fout",
        "finished": "Gereed",
        "saved": "Opgeslagen:\n{}",
        "default_doc_title": "Transcript & Vertaling",
        # Quality
        "quality": "Kwaliteit:",
        "quality_fast": "Snel (tiny)",
        "quality_balanced": "Gebalanceerd (small)",
        "quality_accurate": "Nauwkeurig (large-v3)",
        "quality_best": "Beste (large-v3 + hogere precisie)",
        # VAD logs
        "vad_unavailable": "VAD niet beschikbaar → uitgeschakeld (verder zonder VAD).",
        "vad_asset_missing": "VAD asset ontbreekt: {name}",
        "vad_provider_forced_cpu": "VAD draait op CPU (onnxruntime).",
        "whisper_init_error": "Whisper initialisatiefout: {err}",
        "transcribe_error": "Transcribe fout: {err}",
        "transcribe_retry_no_vad": "Transcribe fout met VAD: {err} → opnieuw zonder VAD…",
        "docx_error": "Docx fout: {err}",
        "donate_open": "Open donatiepagina…",
        "donate_error": "Kon donatie-URL niet openen: {err}",
    },
    "en": {
        "title": "Video → Transcript (+NL) • Whisper GUI",
        "video_file": "Video file:",
        "browse": "Browse…",
        "output_folder": "Output folder:",
        "doc_title": "Document title:",
        "whisper_model": "Whisper model:",
        "hint_model": "(smaller = faster; large = best quality but very slow)",
        "translate_checkbox": "Translate to Dutch (offline, Argos)",
        "vad_checkbox": "Enable silence filter (VAD)",
        "start": "Start",
        "quit": "Quit",
        "donate": "Donate…",
        "language": "Language:",
        "language_value_nl": "Dutch",
        "language_value_en": "English",
        "dark_mode": "Dark mode",
        "gpu": "GPU acceleration",
        "gpu_na": "GPU not available",
        "gpu_on": "GPU: on (runtime OK)",
        "gpu_off": "GPU: off (driver/CUDA/cuDNN incomplete)",
        "gpu_lib_missing": "GPU library missing: {name} ({err})",
        "starting": "Starting…",
        "missing_file": "Missing file",
        "choose_valid_file": "Please choose a valid video/audio file.",
        "missing_folder": "Missing folder",
        "choose_valid_folder": "Please choose an output folder.",
        "ffmpeg_missing": "FFmpeg not found. Install it or put ffmpeg\\bin\\ffmpeg.exe next to this app.",
        "output": "Output",
        "extracting_audio": "Extracting audio…",
        "transcribing": "Transcribing with Whisper ({})…",
        "transcription_done": "Transcription finished.",
        "translating": "Translating to Dutch…",
        "translation_done": "Translation finished.",
        "writing_docx": "Writing .docx…",
        "done_saved": "Done → {}",
        "error": "Error",
        "finished": "Finished",
        "saved": "Saved:\n{}",
        "default_doc_title": "Transcript & Translation",
        # Quality
        "quality": "Quality:",
        "quality_fast": "Fast (tiny)",
        "quality_balanced": "Balanced (small)",
        "quality_accurate": "Accurate (large-v3)",
        "quality_best": "Best (large-v3 + higher precision)",
        # VAD logs
        "vad_unavailable": "VAD unavailable → disabled (continuing without VAD).",
        "vad_asset_missing": "VAD asset missing: {name}",
        "vad_provider_forced_cpu": "VAD runs on CPU (onnxruntime).",
        "whisper_init_error": "Whisper init error: {err}",
        "transcribe_error": "Transcribe error: {err}",
        "transcribe_retry_no_vad": "Transcribe error with VAD: {err} → retrying without VAD…",
        "docx_error": "Docx error: {err}",
        "donate_open": "Opening donation page…",
        "donate_error": "Could not open donation URL: {err}",
    }
}

# =============================
# helpers
# =============================
def _parse_dnd_paths(data: str):
    out, token, in_brace = [], "", False
    for ch in data:
        if ch == "{":
            in_brace, token = True, ""
        elif ch == "}":
            in_brace = False; out.append(token); token = ""
        elif ch == " " and not in_brace:
            if token: out.append(token); token = ""
        else:
            token += ch
    if token: out.append(token)
    return out


def try_import_argos():
    try:
        from argostranslate import translate as argostranslate
        return argostranslate
    except Exception:
        return None


def make_docx(out_path, title, original_text, translated_text=None):
    from docx import Document
    from docx.shared import Pt
    doc = Document()
    styles = doc.styles['Normal']; styles.font.name = 'Calibri'; styles.font.size = Pt(11)
    doc.add_heading(title, level=1)
    doc.add_paragraph(f"Generated on {datetime.date.today().isoformat()}")
    doc.add_heading("Original Transcript", level=2)
    for para in (original_text or "").split("\n"):
        p = (para or "").strip()
        if p: doc.add_paragraph(p)
    if translated_text:
        doc.add_heading("Vertaling (Nederlands)", level=2)
        for para in (translated_text or "").split("\n"):
            p = (para or "").strip()
            if p: doc.add_paragraph(p)
    doc.save(out_path)


def get_app_base():
    return sys._MEIPASS if hasattr(sys, "_MEIPASS") else os.path.dirname(os.path.abspath(__file__))


def find_ffmpeg():
    base = pathlib.Path(get_app_base())
    cand = base / "ffmpeg" / "bin" / "ffmpeg.exe"
    if cand.exists(): return str(cand)
    return shutil.which("ffmpeg") or "ffmpeg"


def extract_audio(ffmpeg, video_path, workdir):
    audio_path = os.path.join(workdir, "audio.wav")
    subprocess.check_call(
        [ffmpeg, "-y", "-i", video_path, "-ac", "1", "-ar", "16000", audio_path],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    return audio_path


def detect_windows_dark_mode() -> bool:
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
            val,_ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return val == 0
    except Exception:
        return False


def apply_theme(root: tk.Tk, style: ttk.Style, dark: bool):
    try:
        style.theme_use("clam")
    except Exception:
        pass
    if dark:
        bg, fg, acc, entrybg, dis = "#1e1f22", "#e6e6e6", "#2d6cdf", "#2b2d31", "#8a8a8a"
        hover, press, selectbg = "#2a2b2e", "#2d2f33", "#3a3d41"
    else:
        bg, fg, acc, entrybg, dis = "#f2f2f2", "#111111", "#2d6cdf", "#ffffff", "#666666"
        hover, press, selectbg = "#e9e9e9", "#dcdcdc", "#cfe3ff"

    root.configure(bg=bg)
    style.configure("TFrame", background=bg)
    style.configure("TLabel", background=bg, foreground=fg)
    style.configure("TButton", background=bg, foreground=fg, padding=6)
    style.map("TButton",
        background=[("active", hover), ("pressed", press)],
        relief=[("pressed", "sunken"), ("!pressed", "raised")],
        foreground=[("disabled", dis), ("active", fg)],
    )
    style.configure("TCheckbutton", background=bg, foreground=fg, padding=4)
    style.map("TCheckbutton",
        background=[("active", hover)],
        foreground=[("disabled", dis)],
    )
    style.configure("TEntry", fieldbackground=entrybg, foreground=fg, padding=3)
    style.configure("TCombobox", fieldbackground=entrybg, background=entrybg, foreground=fg, arrowcolor=fg, padding=3)
    style.map("TCombobox",
        fieldbackground=[("readonly", entrybg), ("active", entrybg)],
        foreground=[("disabled", dis)],
        background=[("active", hover)]
    )
    style.configure("Horizontal.TProgressbar", troughcolor=entrybg, background=acc)


def detect_cuda_gpu_available() -> bool:
    try:
        import ctranslate2
        fn = getattr(ctranslate2, "get_cuda_device_count", None)
        return bool(fn and fn() > 0)
    except Exception:
        return False


def cuda_runtime_ok(log=None) -> bool:
    """
    Return True if the key CUDA/cuDNN DLLs can be loaded.
    - Never raises (safe under PyInstaller).
    - Uses `log` if provided; otherwise prints.
    """
    def _emit(msg):
        try:
            (log or print)(msg)
        except Exception:
            # absolutely silent fallback
            pass

    try:
        import ctypes
        required = [
            "nvcuda.dll",            # NVIDIA driver
            "cublas64_12.dll",       # cuBLAS
            "cublasLt64_12.dll",     # cuBLAS Lt
            "cudnn_ops64_9.dll",     # cuDNN ops (v9)
            "cudnn_cnn_infer64_9.dll"
        ]
        for name in required:
            try:
                ctypes.WinDLL(name)
            except Exception as e:
                _emit(STRINGS[current_lang()]["gpu_lib_missing"].format(name=name, err=e))
                return False
        return True
    except Exception as e:
        _emit(f"GPU check failed: {e}")
        return False


def vad_is_ready(log=None) -> bool:
    try:
        import onnxruntime  # noqa
    except Exception as e:
        if log: log("onnxruntime missing for VAD")
        return False
    try:
        import faster_whisper, os as _os
        assets = _os.path.join(_os.path.dirname(faster_whisper.__file__), "assets")
        needed = ["silero_vad.onnx", "silero_encoder_v5.onnx"]
        for n in needed:
            if not _os.path.exists(_os.path.join(assets, n)):
                if log: log(STRINGS[current_lang()]["vad_asset_missing"].format(name=n))
                return False
    except Exception as e:
        if log: log(f"VAD asset check failed: {e}")
        return False
    return True


# =============================
# transcription & translation
# =============================
def transcribe_offline(audio_path, model_size, use_gpu, beam_size, log, progress_cb=None, use_vad=True):
    from faster_whisper import WhisperModel

    device = "cuda" if use_gpu else "cpu"
    if device == "cuda" and not cuda_runtime_ok(log):
        log(STRINGS[current_lang()]["gpu_off"])
        device = "cpu"
    compute_type = "float16" if device == "cuda" else "int8"

    # set envs: Whisper may use CUDA; keep VAD on CPU
    if device == "cuda":
        os.environ["CT2_USE_CUDA"] = "1"
        os.environ.pop("CUDA_VISIBLE_DEVICES", None)
    else:
        os.environ["CT2_USE_CUDA"] = "0"
        os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
    os.environ.setdefault("ORT_PROVIDERS", "CPUExecutionProvider")

    effective_vad = bool(use_vad and vad_is_ready(log))

    try:
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
    except Exception as e:
        log(STRINGS[current_lang()]["whisper_init_error"].format(err=e))
        return ""

    def _run(vad_flag: bool):
        return model.transcribe(
            audio_path,
            task="transcribe",
            vad_filter=vad_flag,
            beam_size=beam_size
        )

    try:
        segments, info = _run(effective_vad)
    except Exception as e:
        if effective_vad:
            log(STRINGS[current_lang()]["transcribe_retry_no_vad"].format(err=e))
            try:
                segments, info = _run(False)
            except Exception as e2:
                log(STRINGS[current_lang()]["transcribe_error"].format(err=e2))
                return ""
        else:
            log(STRINGS[current_lang()]["transcribe_error"].format(err=e))
            return ""

    total = getattr(info, "duration", 0.0) or 0.0
    collected, seen = [], 0.0
    for s in segments:
        try:
            collected.append((s.text or "").strip())
            if s.end is not None and total > 0:
                seen = min(float(s.end), total)
                if progress_cb:
                    progress_cb(seen / total)
        except Exception:
            continue

    text = "\n".join(x for x in collected if x).strip()
    log("TRANSCRIPTION_DONE")
    return text


def translate_to_dutch_offline(text, log):
    argos = try_import_argos()
    if not argos:
        log("Argos Translate not installed; skipping translation.")
        return None
    try:
        langs = argos.get_installed_languages()
        lang_en = next((l for l in langs if l.code == "en" or "English" in l.name), None)
        lang_nl = next((l for l in langs if l.code == "nl" or "Dutch" in l.name), None)
        if not (lang_en and lang_nl):
            log("Argos EN→NL model not installed; skipping translation.")
            return None
        translator = lang_en.get_translation(lang_nl)
        out = translator.translate(text)
        return out
    except Exception as e:
        log(f"Translate error: {e}")
        return None


# =============================
# GUI
# =============================
def current_lang():
    # helper used by helpers above during early init
    return getattr(App, "_ACTIVE_LANG", "nl")


class App(TkinterDnD.Tk if HAS_DND else tk.Tk):
    _ACTIVE_LANG = "nl"  # used by helpers before instance exists

    def __init__(self):
        super().__init__()
        # ---- state

        self.log_q = queue.Queue()

        self.language = tk.StringVar(value="nl")
        App._ACTIVE_LANG = "nl"
        self.dark_mode = tk.BooleanVar(value=detect_windows_dark_mode())
        self.use_vad = tk.BooleanVar(value=True)

        base_gpu_available = detect_cuda_gpu_available()
        runtime_ok = cuda_runtime_ok(self.log) if base_gpu_available else False
        self.cuda_available = bool(base_gpu_available and runtime_ok)
        self.use_gpu = tk.BooleanVar(value=self.cuda_available)

        self.title(self._t("title"))
        self.geometry("780x620")
        self.resizable(False, False)

        self.style = ttk.Style(self)
        # Combobox dropdown colors
        if self.dark_mode.get():
            self.option_add("*TCombobox*Listbox.background", "#2b2d31")
            self.option_add("*TCombobox*Listbox.foreground", "#e6e6e6")
            self.option_add("*TCombobox*Listbox.selectBackground", "#3a3d41")
            self.option_add("*TCombobox*Listbox.selectForeground", "#e6e6e6")
        else:
            self.option_add("*TCombobox*Listbox.background", "#ffffff")
            self.option_add("*TCombobox*Listbox.foreground", "#111111")
            self.option_add("*TCombobox*Listbox.selectBackground", "#cfe3ff")
            self.option_add("*TCombobox*Listbox.selectForeground", "#111111")

        apply_theme(self, self.style, self.dark_mode.get())
        self.dark_mode.trace_add("write", lambda *_: apply_theme(self, self.style, self.dark_mode.get()))

        self.video_path = tk.StringVar()
        self.out_dir = tk.StringVar(value=str(pathlib.Path.home() / "Documents"))
        self.title_text = tk.StringVar(value=self._t("default_doc_title"))
        self.model = tk.StringVar(value="small")
        self.do_translate = tk.BooleanVar(value=True)
        self.quality = tk.StringVar(value="balanced")  # fast | balanced | accurate | best
        self.beam_size = 5

        pad = {"padx": 12, "pady": 6}
        frm = ttk.Frame(self); frm.pack(fill="both", expand=True, **pad)

        # Row 0: Video
        self.lbl_video = ttk.Label(frm, text=self._t("video_file")); self.lbl_video.grid(row=0, column=0, sticky="w")
        self.e_video = ttk.Entry(frm, textvariable=self.video_path, width=64); self.e_video.grid(row=0, column=1, sticky="we")
        self.btn_video = ttk.Button(frm, text=self._t("browse"), command=self.pick_video); self.btn_video.grid(row=0, column=2)

        # Row 1: Out dir
        self.lbl_out = ttk.Label(frm, text=self._t("output_folder")); self.lbl_out.grid(row=1, column=0, sticky="w")
        self.e_out = ttk.Entry(frm, textvariable=self.out_dir, width=64); self.e_out.grid(row=1, column=1, sticky="we")
        self.btn_out = ttk.Button(frm, text=self._t("browse"), command=self.pick_outdir); self.btn_out.grid(row=1, column=2)

        # Row 2: Doc title
        self.lbl_title = ttk.Label(frm, text=self._t("doc_title")); self.lbl_title.grid(row=2, column=0, sticky="w")
        self.e_title = ttk.Entry(frm, textvariable=self.title_text, width=64); self.e_title.grid(row=2, column=1, columnspan=2, sticky="we")

        # Row 3: Model + hint
        self.lbl_model = ttk.Label(frm, text=self._t("whisper_model")); self.lbl_model.grid(row=3, column=0, sticky="w")
        self.cb_model = ttk.Combobox(frm, state="readonly", textvariable=self.model,
                                     values=["tiny", "base", "small", "medium", "large-v3"], width=14)
        self.cb_model.grid(row=3, column=1, sticky="w")
        self.lbl_hint = ttk.Label(frm, text=self._t("hint_model")); self.lbl_hint.grid(row=3, column=2, sticky="w")

        # Row 3.5: Quality selector
        ttk.Label(frm, text=self._t("quality")).grid(row=4, column=0, sticky="w", pady=(0, 0))
        self.cb_quality = ttk.Combobox(
            frm, state="readonly", textvariable=self.quality,
            values=[
                self._t("quality_fast"),
                self._t("quality_balanced"),
                self._t("quality_accurate"),
                self._t("quality_best"),
            ],
            width=28
        )
        self.cb_quality.grid(row=4, column=1, sticky="w", pady=(0, 0))
        self.cb_quality.bind("<<ComboboxSelected>>", self._on_quality_change)

        # Row 4: toggles
        self.chk_translate = ttk.Checkbutton(frm, text=self._t("translate_checkbox"), variable=self.do_translate)
        self.chk_translate.grid(row=5, column=1, sticky="w")
        self.chk_vad = ttk.Checkbutton(frm, text=self._t("vad_checkbox"), variable=self.use_vad)
        self.chk_vad.grid(row=5, column=0, sticky="w")

        # Row 5: progress
        self.pbar = ttk.Progressbar(frm, orient="horizontal", mode="determinate", length=620)
        self.pbar.grid(row=6, column=0, columnspan=3, sticky="we", pady=(10, 0))
        self.status = ttk.Label(frm, text="")
        self.status.grid(row=7, column=0, columnspan=3, sticky="w")

        # Row 6: bottom buttons
        btns = ttk.Frame(frm); btns.grid(row=8, column=0, columnspan=3, sticky="we", pady=(8,0))
        btns.grid_columnconfigure(0, weight=1)
        left = ttk.Frame(btns); left.grid(row=0, column=0, sticky="w")
        right = ttk.Frame(btns); right.grid(row=0, column=1, sticky="e")

        self.btn_lang = ttk.Button(left, text=f"{self._t('language')} {self._lang_value()}", command=self.toggle_language)
        self.btn_lang.grid(row=0, column=0, padx=(0,12))
        self.chk_dark = ttk.Checkbutton(left, text=self._t("dark_mode"), variable=self.dark_mode)
        self.chk_dark.grid(row=0, column=1, padx=(0,12))
        self.chk_gpu = ttk.Checkbutton(left, text=self._t("gpu"), variable=self.use_gpu, command=self._on_gpu_toggle)
        self.chk_gpu.grid(row=0, column=2, padx=(0,8))
        if not self.cuda_available:
            self.chk_gpu.state(["disabled"])
            ttk.Label(left, text=f"({self._t('gpu_na')})").grid(row=0, column=3, sticky="w")

        self.btn_start = ttk.Button(right, text=self._t("start"), command=self.start); self.btn_start.grid(row=0, column=0, padx=(0,6))
        ttk.Button(right, text=self._t("quit"), command=self.destroy).grid(row=0, column=1, padx=(0,6))
        ttk.Button(right, text=self._t("donate"), command=self.open_donate_link).grid(row=0, column=2)

        # Row 7: Log box
        self.log_box = tk.Text(frm, height=12, width=92, state="disabled", relief="flat", wrap="word")
        self.log_box.grid(row=9, column=0, columnspan=3, sticky="we", pady=(10, 0))

        for i in range(3): frm.grid_columnconfigure(i, weight=(1 if i==1 else 0))

        if HAS_DND: self._enable_drag_and_drop()
        self.after(150, self.drain_log)

        # GPU startup info + enforce envs
        if self.cuda_available:
            self.log(self._t("gpu_on"))
            os.environ["CT2_USE_CUDA"] = "1"
        else:
            self.log(self._t("gpu_off"))
            os.environ["CT2_USE_CUDA"] = "0"
            os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")

        # Initialize quality UI to current internal state (Balanced)
        self.cb_quality.set(self._t("quality_balanced"))
        self._on_quality_change()

    # ---- i18n helpers ----
    def _t(self, key):
        App._ACTIVE_LANG = self.language.get()
        return STRINGS[self.language.get()][key]

    def _lang_value(self):
        return self._t("language_value_nl") if self.language.get()=="nl" else self._t("language_value_en")

    def toggle_language(self):
        self.language.set("en" if self.language.get()=="nl" else "nl")
        App._ACTIVE_LANG = self.language.get()
        # retitle/retag
        self.title(self._t("title"))
        self.lbl_video.configure(text=self._t("video_file")); self.btn_video.configure(text=self._t("browse"))
        self.lbl_out.configure(text=self._t("output_folder")); self.btn_out.configure(text=self._t("browse"))
        self.lbl_title.configure(text=self._t("doc_title"))
        self.lbl_model.configure(text=self._t("whisper_model")); self.lbl_hint.configure(text=self._t("hint_model"))
        self.chk_translate.configure(text=self._t("translate_checkbox"))
        self.chk_vad.configure(text=self._t("vad_checkbox"))
        self.btn_start.configure(text=self._t("start"))
        self.btn_lang.configure(text=f"{self._t('language')} {self._lang_value()}")
        self.chk_dark.configure(text=self._t("dark_mode"))
        self.chk_gpu.configure(text=self._t("gpu"))
        # Quality re-localization
        self.cb_quality.configure(values=[
            self._t("quality_fast"),
            self._t("quality_balanced"),
            self._t("quality_accurate"),
            self._t("quality_best"),
        ])
        # re-apply selection to show localized label
        self._on_quality_change()

        # default title localization if unchanged
        if self.title_text.get() in (STRINGS["nl"]["default_doc_title"], STRINGS["en"]["default_doc_title"]):
            self.title_text.set(self._t("default_doc_title"))

    # ---- toggles ----
    def _on_gpu_toggle(self):
        use_gpu = self.use_gpu.get() and self.cuda_available
        if use_gpu:
            os.environ["CT2_USE_CUDA"] = "1"; os.environ.pop("CUDA_VISIBLE_DEVICES", None)
        else:
            os.environ["CT2_USE_CUDA"] = "0"; os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
        os.environ.setdefault("ORT_PROVIDERS", "CPUExecutionProvider")
        self.log(f"GPU: {'on' if use_gpu else 'off'}")

    def _on_quality_change(self, *_):
        """Map quality preset to model + beam size (all offline)."""
        label = self.cb_quality.get()
        if label in (self._t("quality_fast"),):
            self.model.set("tiny");      self.beam_size = 3
        elif label in (self._t("quality_balanced"),):
            self.model.set("small");     self.beam_size = 5
        elif label in (self._t("quality_accurate"),):
            self.model.set("large-v3");  self.beam_size = 7
        else:  # best
            self.model.set("large-v3");  self.beam_size = 9
        self.log(f"Quality preset → model={self.model.get()}, beam={self.beam_size}")

    # ---- Donate link ----
    def open_donate_link(self):
        try:
            webbrowser.open("https://buymeacoffee.com/raufkrm", new=2)
            self.log(self._t("donate_open"))
        except Exception as e:
            self.log(self._t("donate_error").format(err=e))

    # ---- DnD ----
    def _enable_drag_and_drop(self):
        try:
            self.e_video.drop_target_register(DND_FILES)
            self.e_video.dnd_bind("<<Drop>>", self._on_drop_files)
        except Exception: pass
        try:
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_drop_files)
        except Exception: pass
        try:
            self.log_box.drop_target_register(DND_FILES)
            self.log_box.dnd_bind("<<Drop>>", self._on_drop_files)
        except Exception: pass

    def _on_drop_files(self, event):
        paths = _parse_dnd_paths(event.data)
        if not paths: return
        for p in paths:
            ext = pathlib.Path(p).suffix.lower()
            if ext in (".mp4",".mkv",".mov",".avi",".mp3",".wav",".m4a"):
                self.video_path.set(p); self.log(f"📥 {p}"); return
        self.video_path.set(paths[0]); self.log(f"📥 {paths[0]}")

    # ---- util & UI plumbing ----
    def pick_video(self):
        f = filedialog.askopenfilename(
            title=self._t("video_file"),
            filetypes=[("Media", "*.mp4 *.mkv *.mov *.avi *.mp3 *.wav *.m4a"), ("All files", "*.*")]
        )
        if f: self.video_path.set(f)

    def pick_outdir(self):
        d = filedialog.askdirectory(title=self._t("output_folder"), mustexist=True)
        if d: self.out_dir.set(d)

    def log(self, msg):
        try:
            self.log_q.put(str(msg))
        except Exception:
            try:
                print(msg)
            except Exception:
                pass


    def set_status(self, text):
        self.status.configure(text=text)

    def drain_log(self):
        try:
            while True:
                msg = self.log_q.get_nowait()
                if msg == "TRANSCRIPTION_DONE": msg = self._t("transcription_done")
                elif msg == "TRANSLATING":       msg = self._t("translating")
                elif msg == "TRANSLATION_DONE":  msg = self._t("translation_done")

                self.log_box.configure(state="normal")
                if self.dark_mode.get():
                    self.log_box.configure(bg="#2b2d31", fg="#e6e6e6", insertbackground="#e6e6e6")
                else:
                    self.log_box.configure(bg="#ffffff", fg="#111111", insertbackground="#111111")

                self.log_box.insert("end", msg + "\n")
                self.log_box.see("end")
                self.log_box.configure(state="disabled")
                self.set_status(msg)
        except queue.Empty:
            pass
        self.after(150, self.drain_log)

    def set_progress(self, frac):
        self.pbar["value"] = max(0.0, min(1.0, float(frac))) * 100.0
        self.update_idletasks()

    def set_running(self, running: bool):
        self.btn_start.configure(state=("disabled" if running else "normal"))

    def start(self):
        v = self.video_path.get().strip()
        if not v or not os.path.exists(v):
            self.log(self._t("missing_file")); self.log(self._t("choose_valid_file"))
            self.set_status(self._t("choose_valid_file"))
            return
        outdir = self.out_dir.get().strip()
        if not outdir:
            self.log(self._t("missing_folder")); self.log(self._t("choose_valid_folder"))
            self.set_status(self._t("choose_valid_folder"))
            return
        pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)

        # ensure envs match GPU toggle
        self._on_gpu_toggle()

        # pre-check VAD
        if self.use_vad.get():
            if not vad_is_ready(self.log):
                self.use_vad.set(False)
                self.log(self._t("vad_unavailable"))
            else:
                self.log(self._t("vad_provider_forced_cpu"))

        # clear log + progress
        self.log_box.configure(state="normal"); self.log_box.delete("1.0", "end"); self.log_box.configure(state="disabled")
        self.pbar["value"] = 0
        self.set_running(True)
        self.log(self._t("starting"))

        def done_cb(success, path=None, error=None):
            def finalize():
                self.set_running(False)
                if success:
                    self.set_progress(1.0)
                    self.log(self._t("done_saved").format(path))
                    self.set_status(self._t("saved").format(path))
                else:
                    self.set_progress(0.0)
                    self.log(f"{self._t('error')}: {error}")
                    self.set_status(f"{self._t('error')}: {error}")
            self.after(0, finalize)

        t = threading.Thread(target=self._run_pipeline_wrapper,
                             args=(v, outdir, self.model.get(), self.beam_size, self.do_translate.get(),
                                   self.title_text.get(), done_cb),
                             daemon=True)
        t.start()

    def _run_pipeline_wrapper(self, video_path, out_dir, model_size, beam_size, do_translate, title, done_cb):
        try:
            ffmpeg = find_ffmpeg()
            if not shutil.which(ffmpeg) and not os.path.exists(ffmpeg):
                return done_cb(False, error=self._t("ffmpeg_missing"))

            basename = pathlib.Path(video_path).stem
            out_docx = os.path.join(out_dir, f"{basename}_NL.docx" if do_translate else f"{basename}.docx")
            self.log(f"{self._t('output')}: {out_docx}")

            with tempfile.TemporaryDirectory() as tmp:
                self.log(self._t("extracting_audio"))
                try:
                    audio = extract_audio(ffmpeg, video_path, tmp)
                except Exception as e:
                    self.log(f"FFmpeg error: {e}")
                    return done_cb(False, error=f"FFmpeg error: {e}")

                self.log(self._t("transcribing").format(model_size))
                text = transcribe_offline(
                    audio,
                    model_size=model_size,
                    use_gpu=(self.use_gpu.get() and self.cuda_available),
                    beam_size=beam_size,
                    log=self.log,
                    progress_cb=self.set_progress,
                    use_vad=self.use_vad.get(),
                )
                translated = translate_to_dutch_offline(text, self.log) if (do_translate and text) else None

                self.log(self._t("writing_docx"))
                try:
                    make_docx(out_docx, title or self._t("default_doc_title"), text, translated_text=translated)
                except Exception as e:
                    self.log(self._t("docx_error").format(err=e))
                    return done_cb(False, error=f"Docx error: {e}")

            return done_cb(True, path=out_docx)
        except Exception as e:
            return done_cb(False, error=str(e))


if __name__ == "__main__":
    try:
        from ctypes import windll; windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App().mainloop()
