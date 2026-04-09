
import sounddevice as sd
import tempfile
import scipy.io.wavfile as wav
from faster_whisper import WhisperModel
from services.logger import get_logger

logger = get_logger(__name__)

try:
    model = WhisperModel("base", compute_type="int8")  # you can use "small", "medium"
    logger.info("Whisper model initialized")
except Exception:
    logger.fatal("Failed to initialize Whisper model", exc_info=True)
    raise

def listen(duration=4, fs=16000):
    logger.info("Listening for speech input")
    print("🎤 Listening...")
    try:
        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
        sd.wait()
    except Exception:
        logger.error("Audio recording failed", exc_info=True)
        return ""

    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            wav.write(f.name, fs, recording)
            segments, _ = model.transcribe(f.name)
            text = " ".join(seg.text for seg in segments).strip()
    except Exception:
        logger.error("Speech transcription failed", exc_info=True)
        return ""

    if not text:
        logger.warning("Speech was captured but transcription was empty")
        return ""

    logger.debug("Transcription result: %s", text)
    print("You:", text)
    return text
