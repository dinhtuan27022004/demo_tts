import asyncio
from app.runners.registry import build_registry
from app.models import JobStatus

class Worker:
    def __init__(self, service, queue: asyncio.Queue):
        self.service = service
        self.queue = queue
        self.runners = build_registry()

    async def run(self):
        while True:
            job_id = await self.queue.get()
            job = self.service.get_job(job_id)
            if not job: 
                self.queue.task_done()
                continue
            print(f"[Worker] 🚀 Lấy Job từ hàng đợi: {job_id} | Model: {job.request.model}")
            try:
                print(f"[Worker] Đang cập nhật trạng thái RUNNING cho {job_id}")
                await self.service.update_job(job_id, status=JobStatus.RUNNING, progress=0.1)

                runner = self.runners.get(job.request.model)
                if not runner:
                    raise ValueError(f"Không tìm thấy model '{job.request.model}' trong hệ thống")
                
                result = await asyncio.to_thread(runner.run, job_id, job.request)

                await self.service.update_job(job_id, status=JobStatus.DONE, progress=1.0, result=result)
                print(f"✅ [Worker job {job_id} Done]")
            except Exception as e:
                await self.service.update_job(job_id, status=JobStatus.FAILED, error=str(e))
            finally:
                self.queue.task_done()
