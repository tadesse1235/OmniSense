"""
meeting_transcriber.py – Real-time Whisper transcription
Records mic in 15-second chunks, transcribes locally, emits to frontend.
Saves notes to MongoDB Atlas via database.py
"""
import time
import os
import tempfile
import threading

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    print("[Transcriber] whisper not installed. Run: pip install openai-whisper")

try:
    import sounddevice as sd
    import soundfile as sf
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    print("[Transcriber] sounddevice/soundfile not installed. Run: pip install sounddevice soundfile")

SAMPLE_RATE    = 16000
CHUNK_SECONDS  = 15

_transcribing  = False
_model         = None
_lock          = threading.Lock()


def set_transcribing(enabled: bool):
    global _transcribing
    with _lock:
        _transcribing = enabled
    print(f"[Transcriber] {'Started' if enabled else 'Stopped'}")


def is_transcribing():
    return _transcribing


def _load_model():
    global _model
    if _model is None and WHISPER_AVAILABLE:
        print("[Transcriber] Loading Whisper base model…")
        _model = whisper.load_model("base")
        print("[Transcriber] Model ready.")


def _summarize(text: str) -> str:
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if len(s.strip()) > 20]
    summary   = ". ".join(sentences[:2])
    keywords  = [kw for kw in
                 ["action", "todo", "deadline", "follow up", "next step", "decision", "agree", "block"]
                 if kw in text.lower()]
    if keywords:
        summary += f" | Key topics: {', '.join(keywords)}"
    return summary or text[:200]


def transcription_loop(socket_instance, app_name_getter):
    print("[Transcriber] Thread started.")
    if not (WHISPER_AVAILABLE and AUDIO_AVAILABLE):
        print("[Transcriber] Dependencies missing — thread idle.")
        while True:
            time.sleep(10)

    _load_model()
    full_chunks = []

    while True:
        try:
            if _transcribing:
                frames     = int(SAMPLE_RATE * CHUNK_SECONDS)
                audio_data = sd.rec(frames, samplerate=SAMPLE_RATE, channels=1, dtype="float32")
                sd.wait()

                tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                sf.write(tmp.name, audio_data, SAMPLE_RATE)
                tmp.close()

                result = _model.transcribe(tmp.name, fp16=False)
                os.unlink(tmp.name)

                text = result.get("text", "").strip()
                if text and len(text) > 5:
                    full_chunks.append(text)
                    summary     = _summarize(" ".join(full_chunks))
                    current_app = app_name_getter() if callable(app_name_getter) else "Unknown"

                    socket_instance.emit("transcription_update", {
                        "chunk":   text,
                        "full":    " ".join(full_chunks[-10:]),
                        "summary": summary,
                        "app":     current_app,
                    })

                    if len(full_chunks) % 5 == 0:
                        try:
                            from database import save_meeting_note
                            save_meeting_note(current_app, " ".join(full_chunks), summary)
                        except Exception as db_err:
                            print(f"[Transcriber] DB error: {db_err}")
            else:
                if full_chunks:
                    full_chunks = []
                time.sleep(1)
        except Exception as e:
            print(f"[Transcriber] Error: {e}")
            time.sleep(2)
