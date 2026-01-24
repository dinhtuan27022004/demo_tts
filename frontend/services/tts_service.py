import streamlit as st
import time
from api.client import create_job, get_job_status
from state.session import add_log
from ui.log import update_job_display

class TTSService:
    @staticmethod
    def run_tts_job(model: str, text: str, params: dict):
        """Prepare payload and trigger TTS job."""
        if not text.strip():
            st.warning("Vui lòng nhập văn bản!")
            return None

        # Prepare payload
        payload = {
            "model": model,
            "text": text,
        }
        # Copy params and handle special cases
        params_copy = params.copy()
        audio_file = params_copy.pop("audio", None)
        payload.update(params_copy)

        with st.spinner("Đang tạo job..."):
            resp = create_job(payload, audio_file)
            if resp and "job_id" in resp:
                job_id = resp["job_id"]
                st.session_state.current_job_id = job_id
                add_log(f"🚀 Job đã được tạo: {job_id}")
                return job_id
            else:
                st.error("Không thể tạo job. Vui lòng kiểm tra lại backend.")
                return None

    @staticmethod
    def handle_polling():
        """Handle status polling for the current active job."""
        if not st.session_state.current_job_id:
            return

        job_id = st.session_state.current_job_id
        status_resp = get_job_status(job_id)
        
        if status_resp:
            status = status_resp.get("status", "").lower()
            progress = status_resp.get("progress", 0.0)
            error = status_resp.get("error")
            result = status_resp.get("result")
            
            # Update UI display and log if changed
            current_msg = update_job_display(job_id, status, progress, error)
            if not st.session_state.logs or st.session_state.logs[-1] != current_msg:
                add_log(current_msg)
                
            if status in ["done"]:
                st.session_state.last_result = result
                st.session_state.last_job_id = job_id
                st.session_state.current_job_id = None
                add_log(f"✅ Job {job_id} đã hoàn thành!")
                st.rerun()
            elif status == "failed":
                st.session_state.current_job_id = None
                add_log(f"❌ Job {job_id} thất bại: {error}")
                st.rerun()
            else:
                # Still running, wait a bit and rerun
                time.sleep(2)
                st.rerun()
