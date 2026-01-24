import streamlit as st
import time
from state.session import init_state, add_log, clear_logs
from ui.sidebar import render_sidebar
from ui.input import render_input
from ui.log import render_log_panel, update_job_display
from api.client import create_job, get_job_status
from services.tts_service import TTSService

# Basic Page Config
st.set_page_config(
    page_title="VieNeu-TTS Demo",
    page_icon="🎙️",
    layout="wide"
)

# Initialize Session State
init_state()

# Header
st.title("Demo TTS")
st.markdown("---")

# Layout
col_left, col_right = st.columns([2, 3], gap="large")

# Sidebar
model, params = render_sidebar()

# Main Area (Left Column)
with col_left:
    text, run_btn, clear_btn = render_input()
    
    if clear_btn:
        clear_logs()
        st.rerun()

    if run_btn:
        TTSService.run_tts_job(model, text, params)

# Status/Results (Right Column)
with col_right:
    # Use either the current polling job or the last successful one
    display_job_id = st.session_state.current_job_id or st.session_state.get("last_job_id")
    render_log_panel(display_job_id)

# Polling Logic (Background simulation)
# Polling Logic via Service
TTSService.handle_polling()
