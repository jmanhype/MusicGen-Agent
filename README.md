# MusicGen-Agent

Text-to-music generation using Facebook MusicGen-Small (300M parameters), wrapped in a FastMCP server so it can be called as a tool from MCP-compatible clients.

Tested on Apple Silicon with MPS acceleration. Should work on CUDA, but MPS is the primary target.

## Status

Functional but rough. The MCP server mounts 8 sub-servers, most of which are unrelated to music generation (AlphaPOP genomics tools, notebook image extraction). Those were pulled in during automated pipeline runs and are not relevant to the core use case.

## What it does

1. Downloads `facebook/musicgen-small` from HuggingFace on first run (~1.2 GB).
2. Accepts a text prompt (e.g., "80s pop track with bassy drums and synth").
3. Generates audio using the MusicGen autoregressive decoder + Encodec at 32 kHz.
4. Saves the result as a WAV file.

## Performance

| Metric | Value |
|---|---|
| Model | facebook/musicgen-small, 300M params |
| Audio codec | Encodec, 32 kHz |
| Generation speed (M2 Pro, MPS) | ~2-3 s per second of audio |
| Memory during generation | ~4-6 GB |
| Output format | WAV, 32 kHz, 16-bit |

## Requirements

| Requirement | Notes |
|---|---|
| Python | 3.8+ |
| PyTorch | With MPS support (macOS 12.3+) or CUDA |
| RAM | 16 GB minimum, 32 GB recommended |
| Disk | ~1.2 GB for model weights |

## Install

```bash
pip install -r requirements.txt
```

Key dependencies: `transformers`, `torch`, `torchaudio`, `fastmcp`, `soundfile`, `librosa`.

## Usage

### Direct Python

```python
from transformers import AutoProcessor, MusicgenForConditionalGeneration
import torch
import numpy as np
import scipy.io.wavfile

# Initialize model
processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
model = MusicgenForConditionalGeneration.from_pretrained("facebook/musicgen-small")

# Use MPS if available (Apple Silicon)
device = "mps" if torch.backends.mps.is_available() else "cpu"
model = model.to(device)

# Generate music
prompt = "Upbeat electronic dance music"
inputs = processor(text=[prompt], padding=True, return_tensors="pt").to(device)

with torch.no_grad():
    audio_values = model.generate(**inputs, max_new_tokens=250, do_sample=True, guidance_scale=3.0)

# Convert to numpy and normalize
audio = audio_values.cpu().numpy()[0, 0]
audio = audio / np.abs(audio).max() * 0.95

# Save audio
scipy.io.wavfile.write("output.wav", 32000, audio)
```

### MCP Tool Usage

You can also use the MCP tools for simpler integration:

```python
from src.tools.run_onnx import MusicGenSmall

model = MusicGenSmall()
audio = model.generate_music("Upbeat electronic dance music", duration=5.0)
model.save_audio(audio, "output.wav")
```

### MCP server

```bash
python src/MusicGen_Agent_mcp.py
```

Relevant MCP tools: `initialize_musicgen`, `generate_music_from_prompt`, `save_generated_audio`.

The other mounted tools (`alphapop_mcp`, `score_batch`, `score_batch_test`, `score_batch_tool`, `extract_notebook_images`) are leftovers from an automated pipeline and are not part of the music generation workflow.

## Project structure

```
src/
  MusicGen_Agent_mcp.py   FastMCP server (entry point)
  tools/
    run_onnx.py           Core music generation logic
    download_model.py     Model download + verification
    readme.py             MCP tool wrappers for generation
    alphapop_mcp.py       Unrelated (genomics)
    score_batch*.py       Unrelated (genomics)
    extract_notebook_images.py  Utility
notebooks/                Jupyter notebooks from automated runs
assets/                   Tokenizer configs, generation configs
```

## Model comparison

| Model | Parameters | Relative quality | Speed (MPS) | Memory |
|---|---|---|---|---|
| MusicGen-Small | 300M | Baseline | Fast | ~6 GB |
| MusicGen-Medium | 1.5B | Better | Slower | ~10 GB |
| MusicGen-Large | 3.3B | Best | Slowest | ~16 GB |

This repo uses MusicGen-Small. Swapping to medium or large requires only changing the model name in the code and having enough memory.

## Limitations

- The MCP server bundles unrelated genomics tools that should be factored out.
- No streaming generation; the full clip must finish before output is available.
- No ONNX runtime path despite the file name `run_onnx.py` (it uses standard PyTorch).
- No automated tests.
- Duration is capped by available memory.

## Citation

```bibtex
@article{copet2023musicgen,
  title={Simple and Controllable Music Generation},
  author={Copet, Jade and Kreuk, Felix and Gat, Itai and others},
  journal={arXiv preprint arXiv:2306.05284},
  year={2023}
}
```

## License

Uses Facebook MusicGen-Small model weights. See the [model card](https://huggingface.co/facebook/musicgen-small) for license terms.
