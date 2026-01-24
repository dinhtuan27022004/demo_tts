import streamlit as st
from .selector import render_model_selector
from .params import render_dynamic_params
from .config_handler import fetch_and_store_config

def render_sidebar():
    """Main sidebar entry point."""
    st.sidebar.title("⚙️ CONFIG")
    
    models = ["VieNeu-TTS", "F5-TTS", "Viet-TTS", "Piper", "XTTS-v2"]
    
    selected_model = render_model_selector(models, st.session_state.selected_model)
    
    if selected_model != st.session_state.selected_model or not st.session_state.model_config:
        st.session_state.selected_model = selected_model
        fetch_and_store_config(selected_model)

    params = render_dynamic_params(st.session_state.model_config)
    
    return selected_model, params
