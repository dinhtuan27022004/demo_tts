import asyncio
from app.runners.registry import build_registry
from app.models import JobStatus

class Worker:
    def __init__(self, jobs: dict, queue: asyncio.Queue):
        self.jobs = jobs
        self.queue = queue
        self.runners = build_registry()

    async def run(self):
        while True:
            job_id = await self.queue.get()
            job = self.jobs[job_id]
            if not job: 
                self.queue.task_done()
                continue
            print(f"[Worker] Bắt đầu xủa lý Job: {job_id} | Model: {job.request.model}")
            try:
                job.status = JobStatus.RUNNING
                job.progress = 0.1

                runner = self.runners[job.request.model]
                # runner = self.runners.get(job.request.model)
                # if not runner: 
                #     raise ValueError(f"Không tìm thấy model '{job.request.model} trong hệ thống")

                # loop = asyncio.get_running_loop()
                # result = await loop.run_in_executor(
                #     None,
                #     runner.run,
                #     job_id, job_request
                # )
                result = runner.run(job_id, job.request)

                job.result = result
                job.status = JobStatus.DONE
                job.progress = 1.0
                print(f"✅ [Worker job {job_id} Done]")
            except Exception as e:
                job.status = JobStatus.FAILED
                job.error = str(e)
            finally:
                self.queue.task_done()
