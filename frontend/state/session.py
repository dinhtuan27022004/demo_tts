import streamlit as st

def init_state():
    """Initialize session state variables with defaults."""
    defaults = {
        "logs": [],
        "current_job_id": None,
        "job_status": None,
        "last_result": None,
        "model_config": {},
        "selected_model": "VieNeu-TTS"
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

def add_log(message: str):
    """Add a message to the session logs (keep last 100)."""
    st.session_state.logs.append(message)
    if len(st.session_state.logs) > 100:
        st.session_state.logs = st.session_state.logs[-100:]

def clear_logs():
    """Reset session state related to jobs and logs."""
    st.session_state.logs = []
    st.session_state.update({
        "last_result": None,
        "current_job_id": None,
        "job_status": None
    })
