"""
MusicGen-Small music generation using Transformers library for high-quality music generation.

This MCP Server provides 3 tools:
1. initialize_tinymusician_onnx: Initialize MusicGen-Small model with Apple Silicon optimization
2. generate_music_from_prompt: Generate music from text prompt using MusicGen-Small
3. save_generated_audio: Save audio array to WAV file

Using Facebook's MusicGen-Small for better quality than TinyMusician.
"""

# Standard imports
from typing import Annotated
import json
import numpy as np
import scipy.io.wavfile
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration
import os
import time
from pathlib import Path
from fastmcp import FastMCP
from datetime import datetime

# Configuration constants
MODEL_NAME = "facebook/musicgen-small"
SAMPLE_RATE = 32000
DEFAULT_DURATION = 5.0  # seconds

# Project structure
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "tmp" / "outputs"
OUTPUT_DIR = Path(os.environ.get("RUN_ONNX_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))

# Ensure directories exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Timestamp for unique outputs
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# MCP server instance
run_onnx_mcp = FastMCP(name="run_onnx")

# Global model instance for persistence
_model_instance = None


class MusicGenSmall:
    """MusicGen-Small model wrapper for high-quality music generation"""

    def __init__(self) -> None:
        self.processor = None
        self.model = None
        self.device = None
        self.setup_model()

    def setup_model(self) -> None:
        """Initialize MusicGen-Small model and processor"""
        print(f"Loading {MODEL_NAME}...")

        # Load processor and model
        self.processor = AutoProcessor.from_pretrained(MODEL_NAME)
        self.model = MusicgenForConditionalGeneration.from_pretrained(MODEL_NAME)

        # Use MPS if available (Apple Silicon), otherwise CPU
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.model = self.model.to(self.device)

        print(f"Model loaded on device: {self.device}")

    def generate_music(self, prompt: str, duration: float = DEFAULT_DURATION) -> np.ndarray:
        """Generate music from text prompt using MusicGen-Small"""
        print(f"Generating music for prompt: {prompt}")
        start_time = time.time()

        # Process the prompt
        inputs = self.processor(
            text=[prompt],
            padding=True,
            return_tensors="pt",
        ).to(self.device)

        # Calculate tokens needed for duration
        # MusicGen generates at ~50Hz, so tokens = duration * 50
        max_new_tokens = int(duration * 50)

        print(f"  Generating {duration}s of music ({max_new_tokens} tokens)...")

        # Generate audio with guidance scale for better prompt adherence
        with torch.no_grad():
            audio_values = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                guidance_scale=3.0,  # Higher = more faithful to prompt
            )

        # Move to CPU and convert to numpy
        audio_values = audio_values.cpu().numpy()[0, 0]

        # Normalize to prevent clipping
        max_val = np.abs(audio_values).max()
        if max_val > 0:
            audio_values = audio_values / max_val * 0.95

        elapsed = time.time() - start_time
        print(f"Generation completed in {elapsed:.2f} seconds")

        return audio_values

    def save_audio(self, audio_array: np.ndarray, filename: str = "output.wav") -> str:
        """Save audio to file"""
        scipy.io.wavfile.write(filename, SAMPLE_RATE, audio_array)
        print(f"Audio saved to {filename}")
        return filename


@run_onnx_mcp.tool
def initialize_tinymusician_onnx(
    model_name: Annotated[str, "Model name (default: facebook/musicgen-small)"] = MODEL_NAME
) -> dict:
    """
    Initialize MusicGen-Small model with Apple Silicon optimization.
    Uses Transformers library for high-quality music generation.
    """
    global _model_instance

    try:
        # Initialize model
        _model_instance = MusicGenSmall()

        device_info = "MPS (Apple Silicon)" if _model_instance.device == "mps" else "CPU"

        return {
            "message": f"MusicGen-Small model initialized successfully on {device_info}",
            "reference": "https://huggingface.co/facebook/musicgen-small",
            "model_configuration": {
                "model_name": MODEL_NAME,
                "sample_rate": SAMPLE_RATE,
                "device": _model_instance.device,
                "default_duration": DEFAULT_DURATION
            },
            "artifacts": []
        }
    except Exception as e:
        return {
            "error": str(e),
            "message": "Failed to initialize MusicGen-Small model"
        }


@run_onnx_mcp.tool
def generate_music_from_prompt(
    prompt: Annotated[str, "Text prompt describing the desired music"],
    duration: Annotated[float, "Duration in seconds"] = DEFAULT_DURATION
) -> dict:
    """
    Generate high-quality music from text prompt using MusicGen-Small.
    Produces significantly better quality than TinyMusician.
    """
    global _model_instance

    # Basic input validation
    if not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    if _model_instance is None:
        # Auto-initialize if not done yet
        print("Model not initialized, initializing now...")
        _model_instance = MusicGenSmall()

    # Generate music
    start_time = time.time()
    audio_array = _model_instance.generate_music(prompt, duration)
    generation_time = time.time() - start_time

    # Calculate audio duration
    audio_duration = len(audio_array) / SAMPLE_RATE

    return {
        "message": f"Generated {audio_duration:.1f}s of high-quality music in {generation_time:.2f}s",
        "reference": "https://huggingface.co/facebook/musicgen-small",
        "generation_stats": {
            "prompt": prompt,
            "audio_duration_seconds": audio_duration,
            "generation_time_seconds": generation_time,
            "real_time_factor": generation_time / audio_duration if audio_duration > 0 else 0,
            "sample_rate": SAMPLE_RATE,
            "audio_array_shape": audio_array.shape,
            "model": MODEL_NAME,
            "device": _model_instance.device
        },
        "audio_data": audio_array.tolist(),
        "artifacts": []
    }


@run_onnx_mcp.tool
def save_generated_audio(
    audio_data: Annotated[list, "Audio array data from generate_music_from_prompt"],
    filename: Annotated[str | None, "Output filename (with .wav extension)"] = None
) -> dict:
    """
    Save audio array to WAV file.
    High-quality output from MusicGen-Small model.
    """
    global _model_instance

    # Basic input validation
    if not audio_data:
        raise ValueError("Audio data cannot be empty")

    if _model_instance is None:
        # Auto-initialize if not done yet
        _model_instance = MusicGenSmall()

    # Convert to numpy array
    audio_array = np.array(audio_data, dtype=np.float32)

    # Set filename if not provided
    if filename is None:
        filename = f"musicgen_output_{timestamp}.wav"

    # Ensure .wav extension
    if not filename.endswith('.wav'):
        filename += '.wav'

    # Save to output directory
    output_path = OUTPUT_DIR / filename

    # Save audio
    saved_filename = _model_instance.save_audio(audio_array, str(output_path))

    # Calculate audio properties
    audio_duration = len(audio_array) / SAMPLE_RATE
    file_size = output_path.stat().st_size if output_path.exists() else 0

    return {
        "message": f"High-quality audio saved successfully to {filename}",
        "reference": "https://huggingface.co/facebook/musicgen-small",
        "audio_properties": {
            "duration_seconds": audio_duration,
            "sample_rate": SAMPLE_RATE,
            "file_size_bytes": file_size,
            "filename": filename,
            "quality": "High (MusicGen-Small)"
        },
        "artifacts": [
            {
                "description": "Generated high-quality music audio file",
                "path": str(output_path.resolve())
            }
        ]
    }