"""
Script test đơn giản để demo TTS backend API
"""
import requests
import time
import json

BASE_URL = "http://localhost:8000"

def create_job(text: str, model: str = "dummy"):
    """Tạo job TTS mới"""
    response = requests.post(
        f"{BASE_URL}/jobs",
        json={
            "model": model,
            "text": text,
            "language": "vi"
        }
    )
    return response.json()

def get_job_status(job_id: str):
    """Kiểm tra trạng thái job"""
    response = requests.get(f"{BASE_URL}/jobs/{job_id}")
    return response.json()

def wait_for_job(job_id: str, timeout: int = 30):
    """Đợi job hoàn thành"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        status = get_job_status(job_id)
        print(f"Job {job_id}: {status['status']} - Progress: {status['progress']:.0%}")
        
        if status['status'] in ['done', 'failed']:
            return status
        
        time.sleep(1)
    
    return get_job_status(job_id)

def main():
    print("🎤 TTS Backend Demo\n")
    
    # Test 1: Tạo job
    print("1️⃣ Tạo job TTS...")
    job = create_job("Xin chào, đây là demo Text-to-Speech backend!")
    print(f"✅ Job created: {job['job_id']}\n")
    
    # Test 2: Đợi job hoàn thành
    print("2️⃣ Đang xử lý...")
    result = wait_for_job(job['job_id'])
    
    # Test 3: Hiển thị kết quả
    print("\n3️⃣ Kết quả:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    if result['status'] == 'done':
        print(f"\n✅ Thành công!")
        print(f"📁 Audio file: {result['result']['audio_path']}")
        print(f"📄 Meta file: {result['result']['meta_path']}")
    else:
        print(f"\n❌ Lỗi: {result.get('error')}")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("❌ Không thể kết nối tới server!")
        print("💡 Hãy chạy: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"❌ Lỗi: {e}")
