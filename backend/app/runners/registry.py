from app.runners.VieNeu_runner import VieNeuRunner
from app.runners.f5_run import F5Runner
from app.runners.VietTTS_runner import VietTTSRunner
from app.runners.Piper_runner import PiperRunner
from app.runners.xtts_run import XTTSRunner

def build_registry():
    return {
        # "dummy": DummyRunner(),
        "VieNeu-TTS" : VieNeuRunner(),
        "F5-TTS" : F5Runner(),
        "Viet-TTS" : VietTTSRunner(),
        "XTTS-v2" : XTTSRunner(),
        # "Piper": PiperRunner(),
        # "xttsv2": SubprocessRunner([...])
        # Thêm các runner khác ở đây
    }
