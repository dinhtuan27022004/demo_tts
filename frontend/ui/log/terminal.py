import streamlit as st

def render_terminal_log(logs):
    """Component to show text logs."""
    st.markdown("### 📟 Trạng thái công việc")
    log_container = st.container(border=True)
    with log_container:
        if not logs:
            st.info("Chưa có công việc nào được thực hiện.")
        else:
            log_text = "\n".join(logs)
            st.code(log_text, language="text")

def update_job_display(job_id, status, progress, error=None):
    """Utility to format log messages."""
    msg = f"[{job_id}] Trạng thái: {status} | Tiến độ: {progress*100:.1f}%"
    if error:
        msg += f" | Lỗi: {error}"
    return msg
