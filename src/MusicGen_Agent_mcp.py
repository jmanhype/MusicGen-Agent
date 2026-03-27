"""
Model Context Protocol (MCP) for MusicGen_Agent.

MusicGen Agent provides high-quality music generation using Facebook's MusicGen-Small model
with Apple Silicon optimization. The project showcases state-of-the-art music generation
with Metal Performance Shaders acceleration and comprehensive testing frameworks for music
AI applications.

Key Features:
- Facebook MusicGen-Small (2.15B parameters) for high-quality audio
- MPS (Metal Performance Shaders) optimization for Apple Silicon
- Transformers library integration with HuggingFace ecosystem
- 32kHz sample rate with 16-bit depth
- Real-time and batch music generation
- Multiple musical styles and genres support

This MCP Server contains tools extracted from the following tutorial files:
1. alphapop_mcp
    - start_alphapop_server: Start AlphaPOP MCP server with available genomic analysis tools
    - list_alphapop_tools: List all available AlphaPOP tools registered with the MCP server
    - score_batch_variants: Perform batch variant scoring using AlphaPOP through MCP interface
    - analyze_single_variant: Perform individual variant analysis using AlphaPOP through MCP interface
    - predict_genomic_effects: Predict genomic effects using AlphaPOP models through MCP interface
    - demonstrate_mcp_orchestration: Demonstrate complete AlphaPOP MCP server orchestration workflow
2. readme
    - initialize_musicgen: Initialize MusicGen-Small model for music generation
    - generate_music: Generate music from text prompts using MusicGen-Small
    - save_audio: Save generated audio to file
    - simulate_cli_usage: Simulate command line interface usage
    - monitor_performance: Monitor system performance and model metrics
    - batch_generate_music: Generate multiple music pieces from different prompts
3. score_batch_test
    - setup_test_fixtures: Set up test fixtures for score_batch testing
    - test_vcf_validation: Test VCF file validation functionality
    - test_variant_scoring: Test variant scoring functionality
    - test_result_formatting: Test result formatting and output functionality
    - test_error_handling: Test error handling for edge cases and invalid inputs
    - run_test_suite: Execute the complete score_batch test suite
4. score_batch
    - load_vcf_variants: Load example VCF variant data for batch scoring demonstration
    - configure_scoring: Configure AlphaGenome scoring parameters for batch variant analysis
    - process_variants: Process variants through AlphaGenome batch scoring pipeline
    - filter_tcell_results: Filter scoring results for T-cell specific analysis
5. run_onnx
    - initialize_musicgen: Initialize MusicGen-Small model with Apple Silicon optimization
    - generate_music_from_prompt: Generate music from text prompt using ONNX inference
    - save_generated_audio: Save audio array to WAV file
6. download_model
    - download_model_files: Download MusicGen-Small models from HuggingFace with fallback
    - verify_model_files: Verify all required model files are present and validate integrity
    - check_existing_files: Check which files already exist and analyze file status
7. score_batch_tool
    - score_batch_demo: Demonstrate score batch MCP tool functionality
    - execute_score_batch: Execute score batch tool with specified parameters
    - get_tool_info: Get information about the score batch tool
8. extract_notebook_images
    - create_image_extractor: Create a NotebookImageExtractor instance
    - extract_images: Extract embedded images from Jupyter notebooks to output directory
"""

from fastmcp import FastMCP

# Import statements (alphabetical order)
from tools.alphapop_mcp import alphapop_mcp_mcp
from tools.download_model import download_model_mcp
from tools.extract_notebook_images import extract_notebook_images_mcp
from tools.readme import readme_mcp
from tools.run_onnx import run_onnx_mcp
from tools.score_batch import score_batch_mcp
from tools.score_batch_test import score_batch_test_mcp
from tools.score_batch_tool import score_batch_tool_mcp

# Server definition and mounting
mcp = FastMCP(name="MusicGen_Agent")
mcp.mount(alphapop_mcp_mcp)
mcp.mount(download_model_mcp)
mcp.mount(extract_notebook_images_mcp)
mcp.mount(readme_mcp)
mcp.mount(run_onnx_mcp)
mcp.mount(score_batch_mcp)
mcp.mount(score_batch_test_mcp)
mcp.mount(score_batch_tool_mcp)

if __name__ == "__main__":
    mcp.run()