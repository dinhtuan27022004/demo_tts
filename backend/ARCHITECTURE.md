# Luồng hoạt động TTS Backend

## 🎯 Tổng quan kiến trúc

Backend này sử dụng **kiến trúc bất đồng bộ (async)** với **job queue** để xử lý TTS requests mà không block API response.

```mermaid
graph TB
    Client[Client/Browser] -->|POST /jobs| API[API Router]
    API -->|Create Job| Service[JobService]
    Service -->|Push job_id| Queue[AsyncIO Queue]
    Service -->|Return job_id| Client
    
    Queue -->|Pull job_id| Worker[Worker Loop]
    Worker -->|Select Runner| Registry[Runner Registry]
    Registry -->|Execute| Runner[TTS Runner]
    Runner -->|Save| Artifacts[artifacts/job_id/]
    
    Client -->|GET /jobs/id| API2[API Router]
    API2 -->|Get Status| Service2[JobService]
    Service2 -->|Return| Client
    
    style Queue fill:#f9f,stroke:#333
    style Worker fill:#bbf,stroke:#333
    style Artifacts fill:#bfb,stroke:#333
```

## 📋 Các thành phần chính

### 1. **main.py** - Entry Point

```python
# Khởi tạo FastAPI app
app = FastAPI(title="TTS Backend (Simple)")

# Khởi động worker khi server start
@app.on_event("startup")
async def startup():
    await service.start()  # ← Tạo background task cho worker
```

**Vai trò:**

- Tạo FastAPI application
- Đăng ký routes từ `api.py`
- Khởi động worker loop khi server starts

---

### 2. **service.py** - JobService (Use Case Layer)

```python
class JobService:
    def __init__(self):
        self.jobs = {}           # In-memory storage
        self.queue = asyncio.Queue()
        self.worker = Worker(self.jobs, self.queue)
```

**Vai trò:**

- Quản lý danh sách jobs
- Tạo job mới và push vào queue
- Cung cấp API để get job status

---

### 3. **worker.py** - Background Worker

```python
async def run(self):
    while True:
        job_id = await self.queue.get()  # ← Blocking, chờ job mới
        # Xử lý job...
```

**Vai trò:**

- Chạy vô hạn trong background
- Lấy job từ queue và xử lý tuần tự
- Update job status theo thời gian thực

---

### 4. **runners/** - TTS Model Executors

- `base.py`: Interface (abstract class)
- `dummy.py`: Demo runner (sinh file WAV giả)
- `subprocess.py`: Gọi model ở venv khác
- `registry.py`: Mapping model name → runner

---

## 🔄 Luồng hoạt động chi tiết

### **Flow 1: Tạo Job (POST /jobs)**

```
┌─────────┐
│ Client  │
└────┬────┘
     │ POST /jobs {"model":"dummy", "text":"Xin chào"}
     ▼
┌─────────────────────────────────────┐
│ 1. api.py: create_job()             │
│    - Parse request body             │
│    - Validate với Pydantic schema   │
└────┬────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────┐
│ 2. service.py: create_job()         │
│    - Tạo job_id unique              │
│    - Tạo Job object (status=QUEUED) │
│    - Lưu vào self.jobs[job_id]      │
│    - await queue.put(job_id)        │ ← Push vào queue
└────┬────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────┐
│ 3. Return Response                  │
│    {"job_id": "...", "status": "queued"}
└────┬────────────────────────────────┘
     │
     ▼
┌─────────┐
│ Client  │ ← Nhận job_id ngay lập tức (không chờ xử lý)
└─────────┘
```

**Timeline:**

- `T=0ms`: Request đến
- `T=10ms`: Job created, push vào queue
- `T=15ms`: Response trả về ✅
- `T=100ms`: Worker bắt đầu xử lý (async, không block client)

---

### **Flow 2: Worker xử lý Job (Background)**

```
┌──────────────────────────────────────┐
│ Worker Loop (chạy mãi mãi)           │
│ while True:                          │
│     job_id = await queue.get()       │ ← Chờ job mới
└────┬─────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────┐
│ 1. Lấy Job object từ memory          │
│    job = self.jobs[job_id]           │
└────┬─────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────┐
│ 2. Update status = RUNNING           │
│    job.status = JobStatus.RUNNING    │
│    job.progress = 0.2                │
└────┬─────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────┐
│ 3. Chọn Runner từ Registry           │
│    runner = self.runners[model_name] │
│    # VD: "dummy" → DummyRunner()     │
└────┬─────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────┐
│ 4. Execute Runner (ĐỒNG BỘ!)         │
│    result = runner.run(job_id, req)  │ ← Chạy TTS, tốn thời gian
│                                      │
│    DummyRunner:                      │
│    - Tạo thư mục artifacts/job_id/   │
│    - Sinh file output.wav            │
│    - Sinh file meta.json             │
│    - Return TTSResult                │
└────┬─────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────┐
│ 5. Update Job với Result             │
│    job.result = result               │
│    job.status = JobStatus.DONE       │
│    job.progress = 1.0                │
└────┬─────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────┐
│ 6. Mark queue task done              │
│    queue.task_done()                 │
└────┬─────────────────────────────────┘
     │
     └─→ Quay lại bước 1, chờ job tiếp theo
```

**Xử lý lỗi:**

```python
try:
    # ... xử lý job
except Exception as e:
    job.status = JobStatus.FAILED
    job.error = str(e)
```

---

### **Flow 3: Poll Job Status (GET /jobs/{id})**

```
┌─────────┐
│ Client  │
└────┬────┘
     │ GET /jobs/1769053589_83b5a6c0
     ▼
┌─────────────────────────────────────┐
│ 1. api.py: get_job()                │
│    - Parse job_id từ URL            │
└────┬────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────┐
│ 2. service.py: get_job()            │
│    job = self.jobs.get(job_id)      │ ← Đọc từ memory
│    if not job: raise HTTPException  │
└────┬────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────┐
│ 3. Return Job Status                │
│    {                                │
│      "job_id": "...",               │
│      "status": "done",              │
│      "progress": 1.0,               │
│      "result": {                    │
│        "audio_path": "...",         │
│        "meta_path": "..."           │
│      }                              │
│    }                                │
└────┬────────────────────────────────┘
     │
     ▼
┌─────────┐
│ Client  │ ← Lấy được status realtime
└─────────┘
```

**Polling pattern (client):**

```python
while True:
    status = get_job_status(job_id)
    if status['status'] in ['done', 'failed']:
        break
    time.sleep(1)  # Poll mỗi giây
```

---

## 🧩 Luồng dữ liệu qua các layer

```
┌─────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                  │
│  api.py - FastAPI Routes                                │
│  - Validate request với Pydantic                        │
│  - Convert DTO ↔ Domain model                           │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                     USE CASE LAYER                      │
│  service.py - JobService                                │
│  - Business logic: tạo job, quản lý queue               │
│  - Không biết chi tiết HTTP hay database                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                     DOMAIN LAYER                        │
│  models.py - Job, TTSRequest, TTSResult                 │
│  - Pure data structures, không logic                    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                   │
│  worker.py - Background worker                          │
│  runners/ - TTS model executors                         │
│  - Chi tiết implementation (subprocess, file I/O)       │
└─────────────────────────────────────────────────────────┘
```

---

## ⏱️ Timeline ví dụ cụ thể

Giả sử xử lý TTS mất **3 giây**:

```
T=0.000s  Client → POST /jobs
T=0.010s  ← Server trả job_id (QUEUED)         ✅ Client free!
T=0.015s  Worker bắt đầu xử lý
T=0.016s  Status = RUNNING, progress = 0.2
T=0.500s  Client poll: GET /jobs/{id}
T=0.501s  ← Response: status=RUNNING, progress=0.2
T=1.500s  Client poll lần 2
T=1.501s  ← Response: status=RUNNING, progress=0.2
T=3.000s  TTS hoàn thành, sinh file WAV
T=3.005s  Status = DONE, progress = 1.0
T=3.500s  Client poll lần 3
T=3.501s  ← Response: status=DONE, result={...}  ✅ Lấy file!
```

**So sánh với đồng bộ (BAD):**

```
T=0.000s  Client → POST /jobs
T=3.000s  Server sinh file... (client bị block!) ❌
T=3.001s  ← Server trả response
```

---

## 🎨 Runner Architecture

### Dummy Runner (cùng env)

```python
class DummyRunner(Runner):
    def run(self, job_id, req):
        # Chạy trực tiếp trong process hiện tại
        # ⚡ Nhanh, đơn giản
        # ❌ Dùng chung dependencies với backend
        return TTSResult(...)
```

### Subprocess Runner (khác venv)

```python
class SubprocessRunner(Runner):
    def run(self, job_id, req):
        # 1. Lưu request vào file JSON
        # 2. Gọi subprocess: python venv/bin/runner.py
        # 3. Subprocess đọc JSON, chạy TTS, lưu file
        # 4. Return TTSResult
        
        # ✅ Cô lập dependencies
        # ✅ Có thể dùng Python khác version
        # ⚠️ Overhead: start process, IPC
        return TTSResult(...)
```

---

## 🔑 Key Design Decisions

### 1. **Tại sao dùng AsyncIO Queue thay vì Celery/RabbitMQ?**

- ✅ Đơn giản, không cần infrastructure
- ✅ Đủ cho single-server
- ❌ Không persist (restart = mất jobs)
- ❌ Không scale nhiều server

**Khi nào nên migrate:**

- Cần xử lý >1000 jobs/phút
- Cần multiple workers trên nhiều máy
- Cần job persistence

### 2. **Tại sao lưu jobs trong memory (dict)?**

- ✅ Cực nhanh (O(1) lookup)
- ✅ Đơn giản, không cần database
- ❌ Restart = mất data
- ❌ Không scale horizontal

**Khi nào nên dùng DB:**

- Cần audit log
- Cần query phức tạp
- Jobs cần tồn tại lâu

### 3. **Tại sao Worker xử lý tuần tự thay vì song song?**

```python
# Hiện tại: 1 worker, xử lý lần lượt
await queue.get()  # Job 1
# Xử lý xong Job 1
await queue.get()  # Job 2

# Nếu muốn song song:
tasks = [process_job() for _ in range(5)]
await asyncio.gather(*tasks)
```

- ✅ Tránh TTS model load nhiều lần (memory intensive)
- ✅ Dễ debug
- ❌ Throughput thấp

---

## 🚀 Mở rộng

### Thêm model mới

```python
# 1. Tạo runner
class VieNeuRunner(Runner):
    def run(self, job_id, req):
        # Call VieNeu-TTS
        ...

# 2. Đăng ký
def build_registry():
    return {
        "dummy": DummyRunner(),
        "vieneu": VieNeuRunner(),  # ← Thêm dòng này
    }
```

### Thêm nhiều workers

```python
async def start(self):
    for i in range(3):  # 3 workers song song
        asyncio.create_task(self.worker.run())
```

### Thêm logging

```python
import logging
logger = logging.getLogger(__name__)

# Trong worker
logger.info(f"Processing job {job_id}, model={job.request.model}")
```

---

## 📊 Monitoring

Files được tạo trong quá trình xử lý:

```
backend/
└── artifacts/
    └── 1769053589_83b5a6c0/
        ├── output.wav     ← Audio file
        └── meta.json      ← Metadata (model, sample rate, etc)
```

Kiểm tra jobs đang chạy:

```python
# Thêm endpoint debug
@router.get("/debug/jobs")
def debug_jobs():
    return {
        "total": len(service.jobs),
        "queued": [j for j in service.jobs.values() if j.status == "queued"],
        "running": [j for j in service.jobs.values() if j.status == "running"],
    }
```

---

## 🎯 Tóm tắt

1. **Client POST /jobs** → Nhận `job_id` ngay lập tức
2. **Worker** (background) → Lấy job từ queue, xử lý
3. **Client poll GET /jobs/{id}** → Theo dõi progress
4. **Khi DONE** → Download file từ `artifacts/`

**Ưu điểm:**
✅ Non-blocking API
✅ Dễ hiểu, dễ debug
✅ Mở rộng dễ dàng

**Nhược điểm:**
❌ Không persist
❌ Single-server only
❌ Sequential processing
