import streamlit as st
import requests
import os
from api.client import get_audio_url

def render_audio_player(result):
    """Component to show audio player and download button."""
    if not result:
        return

    st.markdown("### 🔊 Kết quả Audio")
    audio_path = result.get("audio_path") or result.get("file_path")
    
    if audio_path:
        audio_url = get_audio_url(audio_path)
        if audio_url:
            st.audio(audio_url)
            try:
                st.download_button(
                    label="📥 Download Audio",
                    data=requests.get(audio_url).content,
                    file_name=os.path.basename(audio_path),
                    mime="audio/wav"
                )
            except Exception as e:
                st.error(f"Lỗi khi tải file: {e}")
        else:
            st.warning(f"Không thể tạo URL cho file: {audio_path}")
    else:
        st.success("Công việc hoàn thành nhưng không tìm thấy file audio.")
        st.json(result)
