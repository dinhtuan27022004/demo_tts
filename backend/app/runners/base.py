from abc import ABC, abstractmethod
from app.models import TTSRequest, TTSResult

class Runner(ABC):
    @abstractmethod
    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        ...
