import streamlit as st

def render_input():
    st.markdown("### 📝 Văn bản đầu vào")
    text = st.text_area("Nhập nội dung cần chuyển sang giọng nói:", 
                       placeholder="Ví dụ: Xin chào, tôi là trợ lý ảo của bạn.", 
                       height=200, key="input_text")
    
    col1, col2 = st.columns(2)
    with col1:
        run_btn = st.button("🚀 Bắt đầu Synthesis", use_container_width=True, type="primary")
    with col2:
        clear_btn = st.button("🗑️ Xóa Log & Kết quả", use_container_width=True)
        
    return text, run_btn, clear_btn
