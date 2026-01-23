import streamlit as st
import time
from state.session import init_state, add_log, clear_logs
from ui.sidebar import render_sidebar
from ui.input import render_input
from ui.log import render_log_panel, update_job_display
from api.client import create_job, get_job_status

# Basic Page Config
st.set_page_config(
    page_title="VieNeu-TTS Demo",
    page_icon="🎙️",
    layout="wide"
)

# Initialize Session State
init_state()

# Header
st.title("🎙️ VieNeu-TTS - Professional Speech Synthesis")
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
        if not text.strip():
            st.warning("Vui lòng nhập văn bản!")
        else:
            # Prepare payload
            # Backend expects parameters as Form fields
            payload = {
                "model": model,
                "text": text,
            }
            # Flatten params into payload
            # Some runners might expect specific names, but backend filters them
            payload.update(params)
            
            # Handle audio file for cloning
            audio_file = params.get("audio")
            
            with st.spinner("Đang tạo job..."):
                resp = create_job(payload, audio_file)
                if resp and "job_id" in resp:
                    job_id = resp["job_id"]
                    st.session_state.current_job_id = job_id
                    add_log(f"🚀 Job đã được tạo: {job_id}")
                else:
                    st.error("Không thể tạo job. Vui lòng kiểm tra lại backend.")

# Status/Results (Right Column)
with col_right:
    render_log_panel()

# Polling Logic (Background simulation)
if st.session_state.current_job_id:
    job_id = st.session_state.current_job_id
    
    # Simple Polling
    # Note: Streamlit reruns the whole script. 
    # To avoid infinite loop, we only poll if status is not DONE/FAILED
    
    status_resp = get_job_status(job_id)
    if status_resp:
        status = status_resp.get("status")
        progress = status_resp.get("progress", 0.0)
        error = status_resp.get("error")
        result = status_resp.get("result")
        
        # Log status update if changed
        current_msg = update_job_display(job_id, status, progress, error)
        if not st.session_state.logs or st.session_state.logs[-1] != current_msg:
            add_log(current_msg)
            
        if status in ["DONE", "SUCCESS"]:
            st.session_state.last_result = result
            st.session_state.current_job_id = None # Stop polling
            add_log(f"✅ Job {job_id} đã hoàn thành!")
            st.rerun()
        elif status == "FAILED":
            st.session_state.current_job_id = None # Stop polling
            add_log(f"❌ Job {job_id} thất bại: {error}")
            st.rerun()
        else:
            # Still running, wait a bit and rerun
            time.sleep(2)
            st.rerun()
