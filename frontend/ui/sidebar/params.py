import streamlit as st

def render_dynamic_params(config):
    """Component for rendering parameters based on config."""
    params = {}
    if not config:
        return params

    st.sidebar.subheader("Tham số: ")
    
    # Check for cloning support and show toggle
    if "sample_audio_path" in config:
        use_cloning = st.sidebar.toggle("Sử dụng Voice Cloning", key="use_voice_cloning", value=False)
        if use_cloning:
            params["audio"] = st.sidebar.file_uploader(
                "Upload Audio Sample", 
                type=["wav"], 
                key="audio_sample"
            )
        
            if "sample_text" in config:
                params["sample_text"] = st.sidebar.text_area(
                    "Sample Text", 
                    value=config.get("sample_text").get("default"), 
                    key="sample_text", 
                    placeholder="Nhập văn bản match với giọng nói"
                )

    for key, meta in config.items():
        if key == "sample_text" or key == "sample_audio_path":
            continue
        
        # Hide preset_voice if cloning is enabled
        if key == "preset_voice" and use_cloning:
            continue

        # Ensure label is always a string
        label = str(meta.get("label") or key.replace("_", " ").title())
        p_type = meta.get("type", "str")
        default = meta.get("default")
        
        if p_type == "float" or p_type == "int":
            if p_type == "float":
                min_val = float(meta.get("min") if meta.get("min") is not None else 0.0)
                max_val = float(meta.get("max") if meta.get("max") is not None else 100.0)
                step = float(meta.get("step") if meta.get("step") is not None else 0.1)
                val = float(default) if default is not None else min_val
            else: # int
                min_val = int(meta.get("min") if meta.get("min") is not None else 0)
                max_val = int(meta.get("max") if meta.get("max") is not None else 100)
                step = int(meta.get("step") if meta.get("step") is not None else 1)
                val = int(default) if default is not None else min_val
                
            try:
                params[key] = st.sidebar.slider(
                    label,
                    min_value=min_val,
                    max_value=max_val,
                    value=val,
                    step=step,
                    key=f"param_{key}"
                )
            except Exception as e:
                st.sidebar.error(f"Lỗi slider {key}: {e}")
                params[key] = st.sidebar.text_input(label, value=str(val), key=f"param_err_{key}")
        elif p_type == "select" or "options" in meta:
            options = meta.get("options") or []
            if not isinstance(options, list):
                options = []
            
            try:
                # Handle empty options
                if not options:
                    params[key] = st.sidebar.text_input(label, value=str(default or ""), key=f"param_empty_{key}")
                else:
                    idx = 0
                    if default in options:
                        idx = options.index(default)
                    params[key] = st.sidebar.selectbox(
                        label,
                        options,
                        index=idx,
                        key=f"param_{key}"
                    )
            except Exception as e:
                st.sidebar.error(f"Lỗi selectbox {key}: {e}")
                params[key] = st.sidebar.text_input(label, value=str(default or ""), key=f"param_err_sel_{key}")
            
        elif p_type == "bool":
            params[key] = st.sidebar.toggle(
                label,
                value=bool(default),
                key=f"param_{key}"
            )
            

    return params
