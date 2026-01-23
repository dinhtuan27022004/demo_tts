import streamlit as st

def render_text_input():
    """Component for the text area input."""
    st.markdown("### 📝 Văn bản đầu vào")
    text = st.text_area(
        "Nhập nội dung cần chuyển sang giọng nói:",
        placeholder="Ví dụ: Xin chào, tôi là trợ lý ảo của bạn.",
        height=200,
        key="input_text"
    )
    return text
