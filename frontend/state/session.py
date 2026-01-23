import streamlit as st

def init_state():
    """Initialize session state variables."""
    if "logs" not in st.session_state:
        st.session_state.logs = []
    
    if "current_job_id" not in st.session_state:
        st.session_state.current_job_id = None
        
    if "job_status" not in st.session_state:
        st.session_state.job_status = None
        
    if "last_result" not in st.session_state:
        st.session_state.last_result = None

    if "model_config" not in st.session_state:
        st.session_state.model_config = {}

    if "selected_model" not in st.session_state:
        st.session_state.selected_model = "VieNeu-TTS"

def add_log(message: str):
    """Add a message to the session logs."""
    st.session_state.logs.append(message)
    # Keep only last 100 logs
    if len(st.session_state.logs) > 100:
        st.session_state.logs = st.session_state.logs[-100:]

def clear_logs():
    """Clear all logs."""
    st.session_state.logs = []
    st.session_state.last_result = None
    st.session_state.current_job_id = None
    st.session_state.job_status = None
