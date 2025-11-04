# Contributing to MusicGen Agent

Thank you for your interest in contributing to MusicGen Agent! This document provides guidelines and instructions for contributing to the project.

## Code of Conduct

Be respectful, collaborative, and constructive in all interactions.

## Getting Started

### Prerequisites

- Python 3.8+
- Apple M1/M2/M3 Mac with 16GB+ RAM (for local testing)
- Git
- Basic understanding of music generation and transformers

### Setup Development Environment

1. Clone the repository:
```bash
git clone https://github.com/yourusername/MusicGen-Agent.git
cd MusicGen-Agent
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install development dependencies (if available):
```bash
pip install pytest pytest-cov black mypy ruff
```

## Development Guidelines

### Code Style

- Follow PEP 8 style guidelines
- Use type hints for all function parameters and return values
- Maximum line length: 100 characters
- Use meaningful variable and function names

Example:
```python
def generate_music(prompt: str, duration: float = 5.0) -> np.ndarray:
    """Generate music from text prompt."""
    # Implementation
```

### Type Hints

All new functions MUST include type hints:

```python
from typing import Annotated, List, Optional, Dict, Any
import numpy as np

def process_audio(
    audio_data: np.ndarray,
    sample_rate: int = 32000,
    normalize: bool = True
) -> Dict[str, Any]:
    """Process audio with optional normalization."""
    pass
```

### Documentation

- Add docstrings to all classes, methods, and functions
- Use Google-style docstrings
- Include examples where helpful

Example:
```python
def generate_music(prompt: str, duration: float = 5.0) -> np.ndarray:
    """
    Generate music from text prompt using MusicGen-Small.

    Args:
        prompt: Text description of desired music (e.g., "upbeat jazz piano")
        duration: Length of audio in seconds

    Returns:
        NumPy array containing generated audio samples

    Raises:
        ValueError: If prompt is empty or duration is invalid

    Example:
        >>> audio = generate_music("peaceful piano melody", duration=10.0)
        >>> audio.shape
        (320000,)
    """
    pass
```

### Testing

- Write tests for all new features
- Maintain or improve code coverage
- Run tests before submitting PR

```bash
pytest tests/
```

### Error Handling

Always include proper error handling:

```python
def process_file(filepath: str) -> dict:
    """Process audio file."""
    if not filepath:
        raise ValueError("Filepath cannot be empty")

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    try:
        # Process file
        result = do_something(filepath)
        return result
    except Exception as e:
        raise RuntimeError(f"Failed to process file: {e}") from e
```

## Pull Request Process

1. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Write clean, documented code
   - Add tests for new features
   - Update documentation as needed

3. **Test Your Changes**
   ```bash
   pytest tests/
   ```

4. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "Add feature: description of changes"
   ```

5. **Push to Your Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create Pull Request**
   - Provide clear description of changes
   - Reference related issues
   - Include testing details
   - Add before/after examples if applicable

### PR Requirements

All PRs must:
- ✅ Pass all existing tests
- ✅ Include type hints
- ✅ Include docstrings
- ✅ Follow code style guidelines
- ✅ Update documentation if needed
- ✅ Not break existing functionality
- ✅ Include a clear description

## Project Structure

```
MusicGen-Agent/
├── src/
│   ├── MusicGen_Agent_mcp.py  # Main MCP server
│   └── tools/                  # MCP tool implementations
│       ├── run_onnx.py        # Music generation tools
│       ├── download_model.py  # Model download utilities
│       └── readme.py          # Demo tools
├── tests/                      # Test files
├── README.md                   # Project documentation
├── CONTRIBUTING.md            # This file
├── CLAUDE.md                  # AI modification guidelines
└── requirements.txt           # Dependencies
```

## Types of Contributions

### Bug Fixes
- Fix errors in existing code
- Improve error handling
- Fix documentation errors

### Features
- New music generation capabilities
- Performance improvements
- Better MPS optimization
- Additional audio processing tools

### Documentation
- Improve README
- Add code examples
- Write tutorials
- Fix typos

### Tests
- Add test coverage
- Improve existing tests
- Add integration tests

## Reporting Issues

When reporting issues:

1. Check if issue already exists
2. Provide clear title and description
3. Include:
   - Python version
   - MacOS version (if relevant)
   - Full error message
   - Steps to reproduce
   - Expected vs actual behavior

Example:
```
**Bug**: Model fails to initialize on M1 Mac

**Environment**:
- Python 3.10.5
- MacOS 13.4 (M1)
- MusicGen Agent v1.0.0

**Steps to reproduce**:
1. Run `python src/MusicGen_Agent_mcp.py`
2. Call initialize_tinymusician_onnx tool

**Error**:
```
RuntimeError: MPS backend not available
```

**Expected**: Model should initialize with MPS support
```

## Questions?

- Open an issue for bugs
- Start a discussion for questions
- Check existing documentation first

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

---

Thank you for contributing to MusicGen Agent! 🎵
