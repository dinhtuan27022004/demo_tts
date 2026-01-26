import streamlit as st
import time
from api.client import create_job, get_job_status
from state.session import add_log, clear_logs
from ui.log import update_job_display

class TTSService:
    @staticmethod
    def run_tts_job(model: str, text: str, params: dict):
        if not text.strip():
            return st.warning("Vui lòng nhập văn bản!")

        # Clear previous job logs and status
        clear_logs()

        payload = {"model": model, "text": text}
        p_copy = params.copy()
        audio_file = p_copy.pop("audio", None)
        payload.update(p_copy)

        with st.spinner("Đang tạo job..."):
            resp = create_job(payload, audio_file)
            if resp and "job_id" in resp:
                job_id = resp["job_id"]
                st.session_state.current_job_id = job_id
                add_log(f"🚀 Job [{job_id}] đã được tạo")
                return job_id
            st.error("Không thể tạo job. Vui lòng kiểm tra lại backend.")

    @staticmethod
    def handle_polling():
        if not st.session_state.current_job_id:
            return

        job_id = st.session_state.current_job_id
        res = get_job_status(job_id)
        if not res: return

        status = res.get("status", "").lower()
        msg = update_job_display(job_id, status, res.get("runtime"), res.get("error"))
        
        if not st.session_state.logs or st.session_state.logs[-1] != msg:
            add_log(msg)
            
        if status in ["done", "failed"]:
            st.session_state.update({
                "last_result": res.get("result") if status == "done" else None,
                "last_job_id": job_id,
                "current_job_id": None
            })
            if status == "done": add_log(f"✅ Job [{job_id}] đã hoàn thành trong {res.get('runtime'):.2f}s")
            else: add_log(f"❌ Job [{job_id}] thất bại: {res.get('error')}")
            st.rerun()
        else:
            time.sleep(2)
            st.rerun()
