import streamlit as st

def render_action_buttons():
    """Component for Generate and Clear buttons."""
    col1, col2 = st.columns([1, 1])
    with col1:
        run_btn = st.button("🚀 Bắt đầu Synthesis", use_container_width=True, type="primary")
    with col2:
        clear_btn = st.button("🗑️ Xóa Log & Kết quả", use_container_width=True)
    return run_btn, clear_btn
