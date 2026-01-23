import subprocess
import time
import requests
import os
import signal

# Cấu hình đường dẫn và cổng cho từng Model
MODELS_CONFIG = {
    "F5-TTS": {
        "cmd": ["/home/lamquy/miniconda3/envs/f5-tts/bin/python", "servers/f5_server.py"],
        "port": 8001,
        "host": "http://127.0.0.1"
    },
    "XTTSv2": {
        "cmd": ["/home/lamquy/miniconda3/envs/xtts/bin/python", "servers/xtts_server.py"],
        "port": 8002,
        "host": "http://127.0.0.1"
    },
    # ... thêm các model khác
}

class ModelManager:
    def __init__(self):
        self.current_model_name = None
        self.current_process = None

    def ensure_model_running(self, model_name):
        # 1. Nếu model này đang chạy rồi thì thôi, không làm gì cả
        if self.current_model_name == model_name and self.current_process is not None:
            # Kiểm tra xem nó còn sống không (hay bị crash rồi)
            if self.current_process.poll() is None:
                return True # Vẫn đang chạy ngon
        
        # 2. Nếu model khác đang chạy -> GIẾT NÓ ĐI (Giải phóng VRAM)
        if self.current_process:
            print(f"🛑 Đang tắt model cũ: {self.current_model_name}...")
            os.kill(self.current_process.pid, signal.SIGTERM)
            self.current_process.wait() # Chờ nó chết hẳn
            self.current_process = None
            self.current_model_name = None

        # 3. Khởi động Model mới
        print(f"🚀 Đang khởi động model mới: {model_name}...")
        config = MODELS_CONFIG.get(model_name)
        if not config:
            raise ValueError("Model không tồn tại trong config")

        # Mở subprocess chạy server
        self.current_process = subprocess.Popen(config["cmd"])
        self.current_model_name = model_name
        
        # 4. Chờ Server khởi động xong (Ping thử port)
        self._wait_for_server(config["host"], config["port"])
        print(f"✅ Model {model_name} đã sẵn sàng!")
        return True

    def _wait_for_server(self, host, port, timeout=30):
        # Vòng lặp ping liên tục xem server lên chưa
        start = time.time()
        url = f"{host}:{port}/health" # Giả sử server con có api /health
        while time.time() - start < timeout:
            try:
                requests.get(url)
                return True
            except requests.exceptions.ConnectionError:
                time.sleep(1) # Đợi 1s rồi thử lại
        raise RuntimeError("Server khởi động quá lâu!")

# Tạo instance duy nhất dùng chung cho cả app
manager = ModelManager()