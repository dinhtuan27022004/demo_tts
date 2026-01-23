from abc import ABC, abstractmethod
from app.models import TTSRequest, TTSResult

class Runner(ABC):
    """
    Lớp trừu tượng (Abstract Base Class).
    Tất cả các Runner (Dummy, F5, XTTS...) đều phải kế thừa từ lớp này.
    """

    @abstractmethod
    def run(self, job_id: str, req: TTSRequest) -> TTSResult:
        """
        Hàm thực thi chính.
        
        Args:
            job_id (str): ID duy nhất của request (dùng để tạo tên folder/file).
            req (TTSRequest): Object chứa dữ liệu đầu vào (text, speed, path giọng mẫu...).
            
        Returns:
            TTSResult: Object chứa đường dẫn file kết quả và metadata.
        """
        pass

    @abstractmethod
    def get_config(self) -> dict:
        """
        Trả về cấu hình tham số hỗ trợ của runner.
        """
        pass