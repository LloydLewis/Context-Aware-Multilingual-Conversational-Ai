from faster_whisper import WhisperModel
from app.config import Config


class WhisperASR:
    def __init__(self, config: Config):
        self.config = config
        # Force CPU usage to avoid CUDA library issues
        device = "cpu"
        compute_type = "int8"
        
        print(f"🎧 Initializing Whisper with device: {device}, compute_type: {compute_type}")
        
        self.model = WhisperModel(
            config.whisper_model,
            device=device,
            compute_type=compute_type
        )

    def transcribe(self, wav_path: str) -> tuple:
        segments, info = self.model.transcribe(
            wav_path, 
            beam_size=5,
            task="transcribe"
        )
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())
        transcribed_text = " ".join(text_parts).strip()
        detected_language = info.language
        return transcribed_text, detected_language
