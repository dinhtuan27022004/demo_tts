import streamlit as st
from .terminal import render_terminal_log, update_job_display
from .player import render_audio_player

def render_log_panel():
    """Main log panel entry point."""
    render_terminal_log(st.session_state.logs)
    render_audio_player(st.session_state.last_result)
