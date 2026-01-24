#!/bin/bash

# ==========================================================
# ĐƯỜNG DẪN MÔI TRƯỜNG ẢO (VIRTUAL ENV)
# Bạn hãy thay đổi đường dẫn này cho đúng với máy của mình
# ==========================================================
VENV_PATH="/home/lamquy/miniconda3/envs/api-tts/bin/python"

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
    echo "Error: Path not found at $VENV_PATH"
    echo "Please edit 'run.sh' and update VENV_PATH variable to point to your venv folder or python executable."
    exit 1
fi
