import streamlit as st

def render_model_selector(models, current_model):
    """Component for selecting the TTS model."""
    selected = st.sidebar.selectbox(
        "Chọn Model",
        models,
        index=models.index(current_model) if current_model in models else 0,
        key="selected_model_box"
    )
    return selected
