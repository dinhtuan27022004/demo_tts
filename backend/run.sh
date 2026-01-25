#!/bin/bash
# VENV_PATH="/home/lamquy/miniconda3/envs/api-tts/bin/python"
# ==========================================================
# ĐƯỜNG DẪN MÔI TRƯỜNG ẢO (VIRTUAL ENV)
# Bạn hãy thay đổi đường dẫn này cho đúng với máy của mình
# ==========================================================
VENV_PATH="/home/tuan/miniconda3/envs/tts/bin/python"

# Kiểm tra nếu venv tồn tại
if [ -f "$VENV_PATH" ]; then
    echo "Using python interpreter: $VENV_PATH"
    export PYTHONPATH=$PYTHONPATH:.
    "$VENV_PATH" -m app.main
elif [ -d "$VENV_PATH" ]; then
    echo "Using virtual environment directory: $VENV_PATH"
    export PYTHONPATH=$PYTHONPATH:.
    "$VENV_PATH/bin/python" -m app.main
else
    echo "Warning: Path not found at $VENV_PATH"
    echo "Attempting to use current python interpreter..."
    if command -v python3 &>/dev/null; then
        export PYTHONPATH=$PYTHONPATH:.
        python3 -m app.main
    elif command -v python &>/dev/null; then
        export PYTHONPATH=$PYTHONPATH:.
        python -m app.main
    else
        echo "Error: No python interpreter found."
        echo "Please edit 'run.sh' and update VENV_PATH variable."
        exit 1
    fi
fi
