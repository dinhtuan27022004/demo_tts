import streamlit as st
import requests
from api.client import get_audio_url

def render_log_panel(job_id=None):
    st.markdown("### 📟 Trạng thái công việc")
    with st.container(border=True):
        if not st.session_state.logs:
            st.info("Chưa có công việc nào được thực hiện.")
        else:
            st.code("\n".join(st.session_state.logs), language="text")
    
    if (job_id or st.session_state.last_result) and st.session_state.last_result:
        _render_player(job_id or st.session_state.last_job_id)

def _render_player(job_id):
    if not job_id: return
    st.markdown("### 🔊 Kết quả Audio")
    url = get_audio_url(job_id)
    if url:
        try:
            resp = requests.get(url)
            if resp.status_code == 200:
                audio_bytes = resp.content
                st.audio(audio_bytes, format="audio/wav")
                st.download_button("📥 Download Audio", audio_bytes, f"tts_{job_id}.wav", "audio/wav")
            else:
                st.error(f"Không thể tải file audio (Status: {resp.status_code})")
        except Exception as e:
            st.error(f"Lỗi kết nối tới file audio: {e}")

def update_job_display(job_id, status, runtime=None, error=None):
    msg = f"[{job_id}] Trạng thái: {status}"
    if runtime is not None:
        msg += f"\n Thời gian chạy: {runtime:.2f}s"
    if error:
        msg += f"\n Lỗi: {error}" 
    return msg
