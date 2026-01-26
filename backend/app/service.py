import asyncio, secrets, time, json
from pathlib import Path
from dataclasses import asdict
from app.models import Job, TTSRequest, TTSResult, JobStatus
from app.worker import Worker
from app.utils.path_util import get_artifact_dir

JOBS_DIR = get_artifact_dir()
JOBS_FILE = JOBS_DIR / "jobs.json"

class JobService:
    def __init__(self, concurrency: int = 1):
        self.jobs: dict[str, Job] = self._load_jobs()
        self.queue: asyncio.Queue[str] = asyncio.Queue()
        self.worker = Worker(self, self.queue)
        self.concurrency = concurrency

    async def start(self):
        for i in range(self.concurrency):
            asyncio.create_task(self.worker.run())
            print(f"[Service] Đã khởi tạo Worker {i+1}/{self.concurrency}")
        
        # Re-queue unfinished jobs
        for job_id, job in self.jobs.items():
            if job.status in [JobStatus.QUEUED, JobStatus.RUNNING]:
                print(f"[Service] Re-queuing unfinished job: {job_id}")
                await self.queue.put(job_id)

    async def create_job(self, req: TTSRequest) -> Job:
        print(f"[Service] Nhận yêu cầu tạo Job | Model: {req.model}")
        # 1. Lọc tham số dựa trên config của runner
        runner = self.worker.runners.get(req.model)
        if runner:
            config = runner.get_config().get("parameters", {})
            filtered_params = {}
            for param_name, param_cfg in config.items():
                val = req.params.get(param_name)
                
                if val is None:
                    if "default" in param_cfg:
                        val = param_cfg["default"]
                
                if val is not None:
                    try:
                        if param_cfg.get("type") == "float":
                            val = float(val)
                        elif param_cfg.get("type") == "int":
                            val = int(val)
                    except (ValueError, TypeError):
                        pass
                
                filtered_params[param_name] = val
            
            req.params = filtered_params

        job_id = f"{int(time.time())}_{secrets.token_hex(4)}"
        job = Job(job_id=job_id, request=req)
        self.jobs[job_id] = job
        print(f"[Service] Đã tạo Job: {job_id} | Trạng thái: {job.status}")
        
        await self._save_jobs()
        await self.queue.put(job_id)
        print(f"[Service] Đã đưa Job {job_id} vào hàng đợi xử lý")
        return job

    def get_job(
        self, 
        job_id: str
    ) -> Job | None:
        return self.jobs.get(job_id)

    async def update_job(
        self, 
        job_id: str, 
        status: JobStatus = None,  
        result: TTSResult = None, 
        error: str = None, 
        start_time: float = None, 
        runtime: float = None
    ):
        if job_id in self.jobs:
            job = self.jobs[job_id]
            if status: job.status = status
            if result: job.result = result
            if error: job.error = error
            if start_time is not None: job.start_time = start_time
            if runtime is not None: job.runtime = runtime
            await self._save_jobs()

    def get_model_config(
        self, 
        model_name: str
    ) -> dict | None:
        runner = self.worker.runners.get(model_name)
        if not runner:
            return None
        return runner.get_config()["parameters"]

    async def _save_jobs(self):
        try:
            # Chụp ảnh nhanh danh sách job để tránh lỗi dictionary change size
            jobs_snapshot = list(self.jobs.values())
            
            def sync_save():
                # print(f"[Service] Đang lưu {len(jobs_snapshot)} jobs vào file...")
                data = {job.job_id: asdict(job) for job in jobs_snapshot}
                with open(JOBS_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                # print(f"[Service] Lưu file hoàn tất.")
            
            await asyncio.to_thread(sync_save)
        except Exception as e:
            print(f"[Service] ❌ Lỗi khi lưu jobs: {e}")

    def _load_jobs(self) -> dict[str, Job]:
        if not JOBS_FILE.exists():
            return {}
        try:
            with open(JOBS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            jobs = {}
            for jid, job_dict in data.items():
                # Convert dict back to objects
                req_dict = job_dict.pop('request')
                res_dict = job_dict.pop('result')
                
                request = TTSRequest(**req_dict)
                result = TTSResult(**res_dict) if res_dict else None
                
                # Status is an Enum
                status = JobStatus(job_dict.pop('status'))
                
                jobs[jid] = Job(
                    request=request,
                    result=result,
                    status=status,
                    **job_dict
                )
            print(f"[Service] Loaded {len(jobs)} jobs from storage")
            return jobs
        except Exception as e:
            print(f"[Service] Error loading jobs: {e}")
            return {}
