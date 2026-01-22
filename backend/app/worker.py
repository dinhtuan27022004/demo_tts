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

            try:
                job.status = JobStatus.RUNNING
                job.progress = 0.2

                runner = self.runners[job.request.model]
                result = runner.run(job_id, job.request)

                job.result = result
                job.status = JobStatus.DONE
                job.progress = 1.0
            except Exception as e:
                job.status = JobStatus.FAILED
                job.error = str(e)
            finally:
                self.queue.task_done()
