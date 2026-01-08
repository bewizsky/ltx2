import modal
import subprocess

ltx2_video = (
    modal.Image.debian_slim()
    .apt_install("git")
    .apt_install("nano")
    .apt_install("curl")
    .apt_install("ffmpeg")  # For video processing
    .pip_install("comfy-cli")
    .run_commands(
        "comfy --skip-prompt install --nvidia",
    )
    .run_commands(
        # LTX2 Video Models
        # Main LTX2 Model (use dev-fp8 for better performance)
        "comfy --skip-prompt model download --url https://huggingface.co/Lightricks/LTX-2/resolve/main/ltx-2-19b-dev-fp8.safetensors --relative-path models/checkpoints",
        
        # Text Encoder
        "comfy --skip-prompt model download --url https://huggingface.co/Comfy-Org/ltx-2/resolve/main/split_files/text_encoders/gemma_3_12B_it.safetensors --relative-path models/text_encoders",
        
        # Spatial Upscaler
        "comfy --skip-prompt model download --url https://huggingface.co/Lightricks/LTX-2/resolve/main/ltx-2-spatial-upscaler-x2-1.0.safetensors --relative-path models/latent_upscale_models",
        
        # Camera Control LoRA
        "comfy --skip-prompt model download --url https://huggingface.co/Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Left/resolve/main/ltx-2-19b-lora-camera-control-dolly-left.safetensors --relative-path models/loras",
        
        # Distilled LoRA for faster generation
        "comfy --skip-prompt model download --url https://huggingface.co/Lightricks/LTX-2/resolve/main/ltx-2-19b-distilled-lora-384.safetensors --relative-path models/loras",
        
        # Download the LTX2 workflow
        "mkdir -p /root/comfy/ComfyUI/workflows",
        "curl -o /root/comfy/ComfyUI/workflows/video_ltx2_i2v.json https://raw.githubusercontent.com/your-repo/video_ltx2_i2v.json || echo 'Workflow already exists'",
    )
    .run_commands(
        # Install Custom Nodes for LTX2
        "cd /root/comfy/ComfyUI/custom_nodes",
        # ComfyUI-Manager
        "git clone https://github.com/ltdrdata/ComfyUI-Manager.git",
        # LTX2 Video custom nodes (if available)
        "git clone https://github.com/Lightricks/LTX-ComfyUI-nodes.git || echo 'LTX nodes may be built-in'",
        # Impact Pack for additional functionality
        "git clone https://github.com/ltdrdata/ComfyUI-Impact-Pack.git",
        # Video Helper Suite for video output
        "git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git",
    )
)

app = modal.App(name="ltx2-video-fixed", image=ltx2_video)

@app.function(
    max_containers=1,
    scaledown_window=300,
    timeout=3600,  # Longer timeout for video generation
    gpu="A100-40GB",
)
@modal.concurrent(max_inputs=10)
@modal.web_server(8000, startup_timeout=60)
def ui():
    subprocess.Popen("comfy launch -- --listen 0.0.0.0 --port 8000", shell=True)
