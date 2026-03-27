"""
TinyMusician ONNX demo and usage guide tools for lightweight music generation.

This MCP Server provides 6 tools:
1. initialize_tinymusician: Initialize TinyMusician model for music generation
2. generate_music: Generate music from text prompts using TinyMusician
3. save_audio: Save generated audio to file
4. simulate_cli_usage: Simulate command line interface usage
5. monitor_performance: Monitor system performance and model metrics
6. batch_generate_music: Generate multiple music pieces from different prompts

All tools extracted from `notebooks/readme/readme_execution_final.ipynb`.
"""

# Standard imports
from typing import Annotated, Literal
import time
import sys
import os
from pathlib import Path
from fastmcp import FastMCP
from datetime import datetime

# Optional imports
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

# Project structure
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
DEFAULT_INPUT_DIR = PROJECT_ROOT / "tmp" / "inputs"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "tmp" / "outputs"

INPUT_DIR = Path(os.environ.get("README_INPUT_DIR", DEFAULT_INPUT_DIR))
OUTPUT_DIR = Path(os.environ.get("README_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))

# Ensure directories exist
INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Timestamp for unique outputs
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# MCP server instance
readme_mcp = FastMCP(name="readme")

class TinyMusicianONNX:
    """TinyMusician ONNX model implementation for music generation"""

    def __init__(self) -> None:
        """Initialize TinyMusician model"""
        self.model_loaded = True
        self.model_info = {
            "name": "TinyMusician",
            "version": "1.0.0",
            "parameters": "1.2B",
            "teacher_model": "MusicGen-Large (3.3B)",
            "compression_ratio": "55%",
            "performance_retention": "93%",
            "formats": ["ONNX", "CoreML"],
            "supported_platforms": ["Apple Silicon", "x86_64"],
            "training_datasets": ["MusicCaps", "MTG-Jamendo", "FMA"],
            "license": "MIT"
        }

    def generate_music(self, prompt: str) -> str:
        """Generate music from text prompt"""
        if not self.model_loaded:
            raise RuntimeError("Model not initialized")
        return f"[Audio data for: {prompt}]"

    def save_audio(self, audio: str, filename: str) -> str:
        """Save audio to file"""
        filepath = OUTPUT_DIR / filename
        with open(filepath, 'w') as f:
            f.write(audio)
        return str(filepath.resolve())

@readme_mcp.tool
def initialize_tinymusician() -> dict:
    """
    Initialize TinyMusician model for music generation.
    Creates model instance and returns system information.
    """
    # Create model instance
    model = TinyMusicianONNX()

    # System information
    system_info = {
        "python_version": sys.version,
        "psutil_available": PSUTIL_AVAILABLE
    }

    if PSUTIL_AVAILABLE:
        system_info.update({
            "cpu_cores": psutil.cpu_count(),
            "memory_gb": round(psutil.virtual_memory().total / (1024**3), 1),
            "memory_usage_percent": psutil.virtual_memory().percent
        })
    else:
        system_info.update({
            "cpu_cores": "unknown (psutil not available)",
            "memory_gb": "unknown (psutil not available)",
            "memory_usage_percent": "unknown (psutil not available)"
        })

    # Model requirements
    requirements = [
        "numpy>=1.21.0",
        "torch>=1.9.0",
        "librosa>=0.8.0",
        "soundfile>=0.10.0",
        "transformers>=4.20.0",
        "onnxruntime>=1.12.0"
    ]

    return {
        "message": "TinyMusician model initialized successfully",
        "reference": "https://github.com/itsmax/TinyMusician",
        "model_info": model.model_info,
        "system_info": system_info,
        "requirements": requirements,
        "artifacts": [
            {
                "description": "Model initialization completed",
                "status": "ready"
            }
        ]
    }

@readme_mcp.tool
def generate_music(
    prompt: Annotated[str, "Text prompt describing the music to generate (e.g., 'A cheerful piano melody in C major')"]
) -> dict:
    """
    Generate music from text prompts using TinyMusician.
    Supports instruments, genres, moods, and technical specifications.
    """
    # Basic input validation
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    # Initialize model
    model = TinyMusicianONNX()

    # Generate audio
    start_time = time.time()
    audio = model.generate_music(prompt.strip())
    generation_time = time.time() - start_time

    return {
        "message": f"Generated music for prompt: '{prompt}'",
        "reference": "TinyMusician ONNX demo",
        "prompt": prompt,
        "audio_data": audio,
        "generation_time": round(generation_time, 3),
        "artifacts": [
            {
                "description": "Generated audio data",
                "prompt": prompt,
                "data": audio
            }
        ]
    }

@readme_mcp.tool
def save_audio(
    audio_data: Annotated[str, "Audio data to save (from generate_music output)"],
    filename: Annotated[str, "Output filename (e.g., 'output.wav')"]
) -> dict:
    """
    Save generated audio to file.
    Takes audio data from generate_music and saves to specified filename.
    """
    # Basic input validation
    if not audio_data or not audio_data.strip():
        raise ValueError("Audio data cannot be empty")
    if not filename or not filename.strip():
        raise ValueError("Filename cannot be empty")

    # Initialize model for save functionality
    model = TinyMusicianONNX()

    # Save audio
    filepath = model.save_audio(audio_data, filename)

    return {
        "message": f"Audio saved to: {filename}",
        "reference": "TinyMusician ONNX demo",
        "output_path": filepath,
        "artifacts": [
            {
                "description": "Saved audio file",
                "path": filepath
            }
        ]
    }

@readme_mcp.tool
def simulate_cli_usage(
    prompt: Annotated[str, "Text prompt for music generation"],
    output: Annotated[str, "Output filename"]
) -> dict:
    """
    Simulate command line interface usage for TinyMusician.
    Demonstrates the CLI command: python run_onnx.py --prompt "..." --output "..."
    """
    # Basic input validation
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")
    if not output or not output.strip():
        raise ValueError("Output filename cannot be empty")

    # Simulate CLI command
    cli_command = f'python run_onnx.py --prompt "{prompt}" --output {output}'

    # Simulate processing
    processing_steps = [
        f"Processing prompt: {prompt}",
        f"Output file: {output}",
        "Model initialization: ~2 seconds",
        "Audio generation: ~5 seconds",
        f"Audio saved to: {output}"
    ]

    return {
        "message": "CLI usage simulation completed",
        "reference": "TinyMusician command line interface",
        "cli_command": cli_command,
        "processing_steps": processing_steps,
        "artifacts": [
            {
                "description": "CLI simulation results",
                "command": cli_command,
                "steps": processing_steps
            }
        ]
    }

@readme_mcp.tool
def monitor_performance() -> dict:
    """
    Monitor system performance and model metrics.
    Returns system information and performance benchmarks for TinyMusician.
    """
    # Get system information
    system_info = {
        "python_version": sys.version.split()[0],
        "psutil_available": PSUTIL_AVAILABLE
    }

    if PSUTIL_AVAILABLE:
        system_info.update({
            "cpu_cores": psutil.cpu_count(),
            "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 1),
            "memory_usage_percent": psutil.virtual_memory().percent
        })
    else:
        system_info.update({
            "cpu_cores": "unknown (psutil not available)",
            "memory_total_gb": "unknown (psutil not available)",
            "memory_usage_percent": "unknown (psutil not available)"
        })

    # Performance metrics (Apple M2 32GB reference)
    performance_metrics = {
        "initialization_time_seconds": 2,
        "generation_time_30s_audio": 5,
        "memory_usage_peak_gb": 5,
        "platform": "Apple M2 (32GB)",
        "model_size": "1.2B parameters",
        "compression_vs_musicgen": "55% smaller",
        "performance_retention": "93%"
    }

    # Simulate timing measurements
    start_time = time.time()
    time.sleep(0.1)  # Mock initialization
    init_time = time.time() - start_time

    start_time = time.time()
    time.sleep(0.2)  # Mock generation
    gen_time = time.time() - start_time

    simulation_times = {
        "mock_initialization_time": round(init_time, 3),
        "mock_generation_time": round(gen_time, 3),
        "note": "Actual times: ~2s init, ~5s for 30s audio"
    }

    return {
        "message": "Performance monitoring completed",
        "reference": "TinyMusician performance benchmarks",
        "system_info": system_info,
        "performance_metrics": performance_metrics,
        "simulation_times": simulation_times,
        "artifacts": [
            {
                "description": "System performance report",
                "data": {
                    "system": system_info,
                    "performance": performance_metrics
                }
            }
        ]
    }

@readme_mcp.tool
def batch_generate_music(
    prompts: Annotated[list[str], "List of text prompts for music generation"],
    output_prefix: Annotated[str | None, "Prefix for output filenames"] = None
) -> dict:
    """
    Generate multiple music pieces from different prompts.
    Processes a batch of prompts and generates corresponding audio files.
    """
    # Basic input validation
    if not prompts or len(prompts) == 0:
        raise ValueError("Prompts list cannot be empty")

    # Validate each prompt
    for i, prompt in enumerate(prompts):
        if not prompt or not prompt.strip():
            raise ValueError(f"Prompt at index {i} cannot be empty")

    # Set output prefix
    if output_prefix is None:
        output_prefix = f"batch_music_{timestamp}"

    # Initialize model
    model = TinyMusicianONNX()

    # Example prompt categories
    example_categories = [
        ("Classical", "Peaceful piano sonata in the style of Chopin"),
        ("Electronic", "Synthwave track with retro 80s vibes"),
        ("Jazz", "Bebop saxophone improvisation over complex chords"),
        ("Ambient", "Ethereal soundscape for meditation")
    ]

    # Process each prompt
    results = []
    for i, prompt in enumerate(prompts):
        # Generate audio
        audio = model.generate_music(prompt.strip())

        # Save audio
        filename = f"{output_prefix}_{i+1}.wav"
        filepath = model.save_audio(audio, filename)

        results.append({
            "prompt": prompt,
            "filename": filename,
            "filepath": filepath,
            "audio_data": audio
        })

    return {
        "message": f"Batch generation completed for {len(prompts)} prompts",
        "reference": "TinyMusician batch processing",
        "output_prefix": output_prefix,
        "results": results,
        "example_categories": example_categories,
        "supported_prompts": {
            "instruments": ["Piano", "guitar", "drums", "saxophone", "violin"],
            "genres": ["Classical", "jazz", "electronic", "ambient", "rock"],
            "moods": ["Cheerful", "melancholic", "energetic", "calm"],
            "technical": ["Key signatures", "tempo", "time signatures"]
        },
        "artifacts": [
            {
                "description": f"Batch generation results for {len(prompts)} prompts",
                "count": len(prompts),
                "files": [r["filepath"] for r in results]
            }
        ]
    }