from app.runners.VieNeu_runner import VieNeuRunner
from app.runners.f5_run import F5Runner

def build_registry():
    return {
        # "dummy": DummyRunner(),
        "VieNeu" : VieNeuRunner(),
        "F5-TTS" : F5Runner()
        # "xttsv2": SubprocessRunner([...])
        # Thêm các runner khác ở đây
    }
