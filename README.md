# TinyMusician - Lightweight Music Generation Model

TinyMusician is a distilled music generation model that achieves 93% of MusicGen's performance while being 55% smaller. Optimized for edge deployment and Apple Silicon.

## Features

- **1.2B parameters** - Runs on consumer hardware
- **ONNX optimized** - Cross-platform deployment
- **Apple Silicon support** - Uses CoreML and Metal Performance Shaders
- **Low latency** - Real-time music generation
- **Multiple styles** - Supports various musical genres and instruments

## Model Architecture

- **Teacher Model**: MusicGen-Large (3.3B parameters)
- **Distillation Method**: Stage-mixed Bidirectional KL-Divergence
- **Compression**: Mixed-precision quantization (INT8/FP16)
- **Audio Codec**: Encodec 24kHz

## Requirements

- Apple M1/M2 Mac with 8GB+ RAM (32GB recommended)
- Python 3.8+
- ONNX Runtime with CoreML provider

## Installation

```bash
pip install -r requirements.txt
```

## Download Model

Download the ONNX model files from HuggingFace:
```bash
python download_model.py
```

Or manually from: https://huggingface.co/itsmax/TinyMusician

## Usage

### Basic Generation

```python
from run_onnx import TinyMusicianONNX

# Initialize model
model = TinyMusicianONNX()

# Generate music from text prompt
audio = model.generate_music("A cheerful piano melody in C major")

# Save to file
model.save_audio(audio, "output.wav")
```

### Command Line

```bash
python run_onnx.py --prompt "Jazz fusion with saxophone" --output jazz.wav
```

## Performance

On Apple M2 (32GB):
- Initialization: ~2 seconds
- Generation (30s audio): ~5 seconds
- Memory usage: ~5GB peak

## Supported Prompts

- **Instruments**: Piano, guitar, drums, saxophone, violin, etc.
- **Genres**: Classical, jazz, electronic, ambient, rock, etc.
- **Moods**: Cheerful, melancholic, energetic, calm, etc.
- **Technical**: Key signatures, tempo, time signatures

## Examples

```python
prompts = [
    "Melancholic violin solo in D minor",
    "Upbeat electronic dance music at 128 BPM",
    "Smooth jazz piano with walking bassline",
    "Cinematic orchestral piece with strings",
    "Lo-fi hip hop beat for studying"
]
```

## Model Card

- **Model**: itsmax/TinyMusician
- **Paper**: [TinyMusician: Distilling MusicGen for Edge Deployment](https://arxiv.org/example)
- **License**: MIT
- **Training Data**: MusicCaps, MTG-Jamendo, FMA

## Citation

```bibtex
@article{tinymusician2024,
  title={TinyMusician: Efficient Music Generation through Knowledge Distillation},
  author={Author et al.},
  journal={arXiv preprint},
  year={2024}
}
```

## Acknowledgments

Based on Meta's MusicGen and Encodec models. Optimized for Apple Silicon by the community.