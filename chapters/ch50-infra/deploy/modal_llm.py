"""An open-weights model behind an OpenAI-compatible endpoint on Modal's
serverless GPUs, following Modal's vLLM example (December 2026). Needs a
Modal account: `modal deploy deploy/modal_llm.py`. Not run by the tests.
Spoke points its `fast` model at the URL Modal prints."""

import subprocess

import modal

MODEL = "Qwen/Qwen3-8B"
image = (
    modal.Image.from_registry("nvidia/cuda:12.9.0-devel-ubuntu22.04", add_python="3.12")
    .entrypoint([])
    .uv_pip_install("vllm==0.21.0")
)
app = modal.App("spoke-llm")


# --8<-- [start:modal]
@app.server(
    image=image,
    gpu="H100",
    port=8000,
    scaledown_window=5 * 60,  # (1) stay warm 5 minutes after the last request
    startup_timeout=10 * 60,  # (2) pulling weights is most of a cold start
    target_concurrency=64,  # (3) set from a load test, not a guess
)
class Server:
    @modal.enter()
    def start(self):
        cmd = ["vllm", "serve", MODEL, "--served-model-name", "fast", "--port", "8000"]
        self.process = subprocess.Popen([*cmd, "--host", "0.0.0.0"])

    @modal.exit()
    def stop(self):
        self.process.terminate()
# --8<-- [end:modal]
