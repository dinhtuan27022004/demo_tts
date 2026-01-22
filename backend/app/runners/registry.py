from app.runners.dummy import DummyRunner
from app.runners.subprocess import SubprocessRunner

def build_registry():
    return {
        "dummy": DummyRunner(),
        # "xttsv2": SubprocessRunner([...])
        # Thêm các runner khác ở đây
    }
