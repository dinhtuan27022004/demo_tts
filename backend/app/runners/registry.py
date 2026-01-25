from app.runners.models.vieneu_runner import VieNeuRunner
from app.runners.models.f5_run import F5Runner
from app.runners.models.viettts_runner import VietTTSRunner
from app.runners.models.piper_runner import PiperRunner
from app.runners.models.xtts_run import XTTSRunner

def build_registry():
    return {
        # "dummy": DummyRunner(),
        "VieNeu-TTS" : VieNeuRunner(),
        "F5-TTS" : F5Runner(),
        "Viet-TTS" : VietTTSRunner(),
        "Piper": PiperRunner(),
        "XTTS-v2" : XTTSRunner(),
        # Thêm các runner khác ở đây
    }
