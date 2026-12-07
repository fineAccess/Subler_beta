from faster_whisper import WhisperModel

class ASR:
    def __init__(self, model_size="small", device="cpu", compute_type="int8"):
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        self.allowed_languages = {"ru", "en", "es"}

    def transcribe(self, audio_np, forced_lang=None) -> tuple[str | None, str | None]:
        # Если forced_lang передан (например, 'ru'), модель не будет гадать
        lang_to_use = forced_lang if forced_lang else None
        
        segments, info = self.model.transcribe(
            audio_np,
            language=lang_to_use,
            beam_size=1, 
            vad_filter=False,
            condition_on_previous_text=False,
            no_speech_threshold=0.6,
        )
        
        text = " ".join(s.text.strip() for s in segments if s.no_speech_prob <= 0.6).strip()
        
        # Если язык был задан вручную, берем его. Иначе — тот, что определила модель
        detected_lang = lang_to_use if lang_to_use else info.language
        
        if detected_lang not in self.allowed_languages:
            return None, detected_lang
            
        if not text:
            return None, detected_lang

        return text, detected_lang