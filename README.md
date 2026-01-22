# demo_tts

conda create -n tts python=3.10 -y
conda activate tts

pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install vieneu
pip install fastapi uvicorn
pip install huggingface_hub
pip install numpy
pip install wave