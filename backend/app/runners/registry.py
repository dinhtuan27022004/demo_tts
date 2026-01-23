from app.runners.VieNeu_runner import VieNeuRunner
from app.runners.f5_run import F5Runner
from app.runners.VietTTS_runner import VietTTSRunner
from app.runners.Piper_runner import PiperRunner
def build_registry():
    return {
        # "dummy": DummyRunner(),
        "VieNeu-TTS" : VieNeuRunner(),
        "F5-TTS" : F5Runner(),
        "Viet-TTS" : VietTTSRunner(),
        # "Piper": PiperRunner(),
        # "xttsv2": SubprocessRunner([...])
        # Thêm các runner khác ở đây
    }
