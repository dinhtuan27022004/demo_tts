import asyncio, secrets, time
from app.models import Job, TTSRequest
from app.worker import Worker

class JobService:
    def __init__(self):
        self.jobs: dict[str, Job] = {}
        self.queue: asyncio.Queue[str] = asyncio.Queue()
        self.worker = Worker(self.jobs, self.queue)

    async def start(self):
        asyncio.create_task(self.worker.run())

    async def create_job(self, req: TTSRequest) -> Job:
        job_id = f"{int(time.time())}_{secrets.token_hex(4)}"
        job = Job(job_id=job_id, request=req)
        self.jobs[job_id] = job
        await self.queue.put(job_id)
        return job

    def get_job(self, job_id: str) -> Job | None:
        return self.jobs.get(job_id)
