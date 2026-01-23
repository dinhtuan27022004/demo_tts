import streamlit as st
from api.client import get_model_config

def fetch_and_store_config(model_name):
    """Fetch model config and store it in session state."""
    with st.sidebar:
        with st.spinner(f"Đang tải cấu hình {model_name}..."):
            config = get_model_config(model_name)
            if config:
                st.session_state.model_config = config.get("parameters", {})
            else:
                st.session_state.model_config = {}
                st.sidebar.error(f"Không thể tải cấu hình cho {model_name}")
