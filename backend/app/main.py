from fastapi import FastAPI
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from app.api import setup_routes
from app.service import JobService
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # demo nhanh; production nên giới hạn domain streamlit
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = JobService()

app = FastAPI(title="TTS Backend (Simple)")

app.include_router(setup_routes(service))

@app.on_event("startup")
async def startup():
    await service.start()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
    # Chạy trực tiếp app instance để tránh uvicorn import lại module gây khởi tạo JobService 2 lần
    # uvicorn.run(app, host="0.0.0.0", port=8000)
