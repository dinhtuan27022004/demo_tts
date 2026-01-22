from fastapi import FastAPI
from app.api import setup_routes
from app.service import JobService

service = JobService()

app = FastAPI(title="TTS Backend (Simple)")

app.include_router(setup_routes(service))

@app.on_event("startup")
async def startup():
    await service.start()
