import streamlit as st
import requests
import os
from api.client import get_audio_url

def render_audio_player(job_id, result):
    """Component to show audio player and download button."""
    if not result or not job_id:
        return

    st.markdown("### 🔊 Kết quả Audio")
    
    audio_url = get_audio_url(job_id)
    if audio_url:
        st.audio(audio_url)
        try:
            st.download_button(
                label="📥 Download Audio",
                data=requests.get(audio_url).content,
                file_name=f"tts_{job_id}.wav",
                mime="audio/wav"
            )
        except Exception as e:
            st.error(f"Lỗi khi tải file: {e}")
    else:
        st.warning(f"Không thể tạo URL cho job: {job_id}")
