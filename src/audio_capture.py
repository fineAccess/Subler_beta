import numpy as np
import sounddevice as sd
from collections import deque
from silero_vad import load_silero_vad, VADIterator

SR = 16000
BLOCK = 512
PRE_ROLL = int(0.2 * SR / BLOCK)

class AudioCapture:
    def __init__(self, on_utterance):
        self.on_utterance = on_utterance
        self.vad = VADIterator(
            load_silero_vad(),
            threshold=0.5,
            sampling_rate=SR,
            min_silence_duration_ms=100, 
        )
        self.pre_roll = deque(maxlen=PRE_ROLL)
        self.speech = []
        self.in_speech = False

    def _callback(self, indata, frames, t, status):
        if status:
            pass
        
        audio = indata[:, 0].copy()
        ev = self.vad(audio, return_seconds=False)

        if ev and "start" in ev:
            self.in_speech = True
            self.speech = list(self.pre_roll)

        if self.in_speech:
            self.speech.append(audio)
        else:
            self.pre_roll.append(audio)

        if ev and "end" in ev and self.in_speech:
            self.in_speech = False
            audio_np = np.concatenate(self.speech) if self.speech else np.zeros(0, np.float32)
            self.speech = []
            if audio_np.size > SR * 0.2:
                self.on_utterance(audio_np)

    def run(self):
        with sd.InputStream(
            samplerate=SR, blocksize=BLOCK, channels=1,
            dtype="float32", callback=self._callback,
        ):
            while True:
                sd.sleep(1000)