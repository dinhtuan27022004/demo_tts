import streamlit as st
from .terminal import render_terminal_log, update_job_display
from .player import render_audio_player

def render_log_panel(job_id=None):
    """Main log panel entry point."""
    render_terminal_log(st.session_state.logs)
    
    # If a job is finished, we can show the player for it
    # We might need to store the job_id of the last successful job
    if not job_id and st.session_state.last_result:
        # Fallback or logic to get the relevant job_id
        pass
        
    render_audio_player(job_id, st.session_state.last_result)
