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
        st.audio(url)
        try:
            st.download_button("📥 Download Audio", requests.get(url).content, f"tts_{job_id}.wav", "audio/wav")
        except Exception as e:
            st.error(f"Lỗi tải file: {e}")

def update_job_display(job_id, status, progress, error=None):
    msg = f"[{job_id}] Trạng thái: {status} | Tiến độ: {progress*100:.1f}%"
    return msg + f" | Lỗi: {error}" if error else msg
