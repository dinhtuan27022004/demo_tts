import streamlit as st
from state.session import init_state, clear_logs
from ui.sidebar import render_sidebar
from ui.input import render_input
from ui.log import render_log_panel
from services.tts_service import TTSService

st.set_page_config(page_title="VieNeu-TTS Demo", page_icon="🎙️", layout="wide")
init_state()

st.title("Demo TTS")
st.markdown("---")

col_left, col_right = st.columns([2, 3], gap="large")

model, params = render_sidebar()

with col_left:
    text, run_btn, clear_btn = render_input()
    if clear_btn:
        clear_logs()
        st.rerun()
    if run_btn:
        print("params", params)
        TTSService.run_tts_job(model, text, params)
      

with col_right:
    render_log_panel(st.session_state.current_job_id or st.session_state.get("last_job_id"))

TTSService.handle_polling()
