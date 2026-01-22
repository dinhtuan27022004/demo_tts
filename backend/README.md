# TTS Backend - Simple Architecture

Backend đơn giản cho hệ thống Text-to-Speech với FastAPI + Job Queue.

## Cấu trúc thư mục

```
backend/
  app/
    main.py              # FastAPI app + startup worker
    api.py               # HTTP endpoints
    schemas.py           # Request / Response schema
    models.py            # Domain: Job, TTSRequest, TTSResult
    service.py           # JobService (use-case)
    worker.py            # Worker loop + queue
    runners/
      base.py            # Runner interface
      registry.py        # Đăng ký runner theo model name
      dummy.py           # Ví dụ runner chạy trong cùng env
      subprocess.py      # Runner gọi sang venv khác
  artifacts/             # output/{job_id}/output.wav, meta.json
```

## Cài đặt

```bash
cd backend
pip install -r requirements.txt
```

## Chạy server

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

### 1. Tạo job mới

```bash
POST /jobs
{
  "model": "dummy",
  "text": "Xin chào",
  "language": "vi",
  "params": {}
}

Response:
{
  "job_id": "1234567890_abcd1234",
  "status": "queued"
}
```

### 2. Kiểm tra trạng thái job

```bash
GET /jobs/{job_id}

Response:
{
  "job_id": "1234567890_abcd1234",
  "status": "done",
  "progress": 1.0,
  "result": {
    "audio_path": "artifacts/1234567890_abcd1234/output.wav",
    "meta_path": "artifacts/1234567890_abcd1234/meta.json"
  },
  "error": null
}
```

## Thêm Model mới

1. Tạo runner mới trong `app/runners/`
2. Đăng ký trong `app/runners/registry.py`
3. Restart server

## Luồng hoạt động

1. **POST /jobs** → Tạo Job → Push vào Queue → Trả job_id
2. **Worker** → Lấy job từ queue → Chọn runner → Xử lý → Lưu kết quả
3. **GET /jobs/{id}** → Poll để kiểm tra trạng thái và lấy kết quả
