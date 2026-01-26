import streamlit as st
from api.client import get_model_config

def render_sidebar():
    st.sidebar.title("⚙️ CONFIG")
    models = ["VieNeu-TTS", "F5-TTS", "Viet-TTS", "Piper", "XTTS-v2"]
    
    current = st.session_state.selected_model
    selected = st.sidebar.selectbox("Chọn Model", models, index=models.index(current) if current in models else 0)
    
    if selected != current or not st.session_state.model_config:
        st.session_state.selected_model = selected
        with st.sidebar.spinner(f"Đang tải cấu hình {selected}..."):
            cfg = get_model_config(selected)
            st.session_state.model_config = cfg.get("parameters", {}) if cfg else {}

    return selected, _render_params(st.session_state.model_config)

def _render_params(config):
    params = {}
    if not config: return params
    
    st.sidebar.subheader("Tham số:")
    
    # Cloning logic
    if "sample_audio_path" in config:
        if st.sidebar.toggle("Sử dụng Voice Cloning", key="use_cloning"):
            params["audio"] = st.sidebar.file_uploader("Upload Audio Sample", type=["wav"])
            if params["audio"]:
                st.sidebar.audio(params["audio"])
            if "sample_text" in config:
                params["sample_text"] = st.sidebar.text_area("Sample Text", value=config["sample_text"].get("default", ""))

    for key, meta in config.items():
        if key in ["sample_text", "sample_audio_path"]: continue
        if key == "preset_voice" and st.session_state.get("use_cloning"): continue
        
        label = str(meta.get("label") or key.replace("_", " ").title())
        p_type = meta.get("type", "str")
        default = meta.get("default")

        if p_type in ["float", "int"]:
            v_type = float if p_type == "float" else int
            params[key] = st.sidebar.slider(
                label, 
                min_value=v_type(meta.get("min", 0)), 
                max_value=v_type(meta.get("max", 100)),
                value=v_type(default if default is not None else meta.get("min", 0)),
                step=v_type(meta.get("step", 0.1 if p_type == "float" else 1)),
                key=f"p_{key}"
            )
        elif p_type == "select":
            opts = meta.get("options")
            if isinstance(opts, list) and len(opts) > 0:
                params[key] = st.sidebar.selectbox(label, opts, index=opts.index(default) if default in opts else 0, key=f"p_{key}")
        elif p_type in ["bool", "boolean"]:
            params[key] = st.sidebar.toggle(label, value=bool(default), key=f"p_{key}")
            
    return params
