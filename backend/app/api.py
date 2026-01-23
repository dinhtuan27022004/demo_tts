from fastapi import APIRouter, HTTPException
from app.schemas import JobCreate, JobCreateResponse, JobStatusResponse, ModelConfigResponse
from app.models import TTSRequest
from app.utils.file_util import save_sample_audio_file
from fastapi import Form, File, UploadFile, BackgroundTasks, Request

router = APIRouter()

def setup_routes(service):
    @router.post("/jobs", response_model=JobCreateResponse)
    async def create_job(
        request: Request,
        model: str = Form(...),
        text: str = Form(...),
        language: str = Form("vi"),
        audio: UploadFile | None = File(None),
    ):  
        # 1. Thu thập tất cả form fields khác
        form_data = await request.form()
        params = {}
        for key, value in form_data.items():
            if key not in ["model", "text", "language", "audio"]:
                params[key] = value

        # 2. Xử lý file audio nếu có
        sample_audio_path = None
        if audio is not None:
            path = save_sample_audio_file(audio)
            sample_audio_path = str(path) if path else None
            params["sample_audio_path"] = sample_audio_path

        print(f"Model: {model} | Text: {text} | Params: {params}")

        req = TTSRequest(
            model=model,
            text=text,
            language=language,
            params=params
        )
        job = await service.create_job(req)
        return {
            "job_id": job.job_id, 
            "status": job.status
        }

    @router.get("/jobs/{job_id}", response_model=JobStatusResponse)
    def get_job(job_id: str):
        job = service.get_job(job_id)
        if not job:
            raise HTTPException(404)
        return {
            "job_id": job.job_id,
            "status": job.status,
            "progress": job.progress,
            "result": job.result.__dict__ if job.result else None,
            "error": job.error,
        }

    @router.get("/models/config/{model_name}", response_model=ModelConfigResponse)
    def get_model_config(model_name: str):
        config = service.get_model_config(model_name)
        if not config:
            raise HTTPException(404, detail=f"Model '{model_name}' not found")
        return {"model": model_name, "parameters": config}

    return router
