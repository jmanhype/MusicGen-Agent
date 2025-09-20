#!/usr/bin/env python3
"""
Test file for predict_genomic_effects() function from alphapop_mcp.py

Tests the genomic effect prediction functionality with proper validation.
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock
import time

# Add the src directory to the path to import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../src'))

# Mock the MCP server components that might not be available
class MockMCPServer:
    def __init__(self, name):
        self.name = name
        self._tools = {}

    def tool(self):
        def decorator(func):
            self._tools[func.__name__] = func
            return func
        return decorator

# Mock the mcp module structure
mock_mcp = MagicMock()
mock_mcp.server.stdio.Server = MockMCPServer
mock_mcp.types = MagicMock()

# Apply the mock before importing
sys.modules['mcp'] = mock_mcp
sys.modules['mcp.server'] = mock_mcp.server
sys.modules['mcp.server.stdio'] = mock_mcp.server.stdio
sys.modules['mcp.types'] = mock_mcp.types

try:
    from tools.alphapop_mcp import predict_genomic_effects
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)


class TestPredictGenomicEffects(unittest.TestCase):
    """Test cases for predict_genomic_effects function."""

    def test_genomic_prediction_success_with_valid_inputs(self):
        """Test successful genomic prediction with valid inputs."""
        sequence = "ATCGATCGATCGATCGATCGATCG"
        model = "AlphaPOP-v2"

        result = predict_genomic_effects(sequence, model)

        # Verify result is a string
        self.assertIsInstance(result, str)

        # Verify key components are present
        self.assertIn("AlphaPOP Genomic Effect Prediction", result)
        self.assertIn(f"Sequence Length: {len(sequence)} bp", result)
        self.assertIn(f"Model: {model}", result)

    def test_genomic_prediction_process_indicators(self):
        """Test that genomic prediction shows processing indicators."""
        result = predict_genomic_effects("ATCGATCG", "AlphaPOP-v1")

        # Verify processing indicators
        self.assertIn("Predicting genomic effects...", result)
        self.assertIn("✓ Processed sequence data", result)
        self.assertIn("✓ Applied predictive models", result)
        self.assertIn("✓ Generated effect predictions", result)

    def test_genomic_prediction_results_content(self):
        """Test that genomic prediction includes expected results."""
        result = predict_genomic_effects("ATCGATCGATCGATCG", "AlphaPOP-v2")

        # Verify prediction results are present
        self.assertIn("Prediction Results:", result)
        self.assertIn("Regulatory Impact:", result)
        self.assertIn("Splicing Effect:", result)
        self.assertIn("Protein Function:", result)
        self.assertIn("Expression Change:", result)
        self.assertIn("Confidence Score:", result)

    def test_genomic_prediction_specific_values(self):
        """Test that genomic prediction returns specific expected values."""
        result = predict_genomic_effects("ATCGATCGATCGATCGATCG", "test_model")

        # Verify specific values from mock implementation
        self.assertIn("Regulatory Impact: 0.72 (Moderate)", result)
        self.assertIn("Splicing Effect: 0.15 (Low)", result)
        self.assertIn("Protein Function: 0.89 (High impact)", result)
        self.assertIn("Expression Change: +2.3 fold", result)
        self.assertIn("Confidence Score: 0.84", result)

    def test_genomic_prediction_format_structure(self):
        """Test the format structure of genomic prediction output."""
        result = predict_genomic_effects("ATCGATCG", "format_test")

        # Verify header format
        self.assertIn("=" * 35, result)

        # Verify structured sections
        lines = result.split('\n')
        self.assertGreater(len(lines), 10)  # Should have multiple lines

        # Verify checkmarks are present
        self.assertIn("✓", result)

    def test_genomic_prediction_timing(self):
        """Test that genomic prediction includes simulated delay."""
        start_time = time.time()
        result = predict_genomic_effects("ATCGATCGATCGATCG", "timing_test")
        end_time = time.time()

        # Should take at least 0.25 seconds due to sleep in function
        self.assertGreaterEqual(end_time - start_time, 0.20)  # Allow some tolerance

        # Verify result is still valid
        self.assertIsInstance(result, str)
        self.assertIn("AlphaPOP Genomic Effect Prediction", result)

    def test_genomic_prediction_sequence_length_calculation(self):
        """Test that sequence length is calculated correctly."""
        sequences = [
            "ATCG",
            "ATCGATCGATCGATCG",
            "ATCGATCGATCGATCGATCGATCGATCGATCGATCGATCGATCGATCGATCGATCG"
        ]

        for sequence in sequences:
            result = predict_genomic_effects(sequence, "length_test")
            expected_length = len(sequence)
            self.assertIn(f"Sequence Length: {expected_length} bp", result)

    def test_genomic_prediction_invalid_sequence_parameter(self):
        """Test error handling for invalid sequence parameter."""
        # Test with None
        result = predict_genomic_effects(None, "test_model")
        self.assertIn("Error: sequence parameter is required and must be a string", result)

        # Test with empty string
        result = predict_genomic_effects("", "test_model")
        self.assertIn("Error: sequence parameter is required and must be a string", result)

        # Test with non-string type
        result = predict_genomic_effects(123, "test_model")
        self.assertIn("Error: sequence parameter is required and must be a string", result)

    def test_genomic_prediction_invalid_model_parameter(self):
        """Test error handling for invalid model parameter."""
        # Test with None
        result = predict_genomic_effects("ATCGATCG", None)
        self.assertIn("Error: model parameter is required and must be a string", result)

        # Test with empty string
        result = predict_genomic_effects("ATCGATCG", "")
        self.assertIn("Error: model parameter is required and must be a string", result)

        # Test with non-string type
        result = predict_genomic_effects("ATCGATCG", 456)
        self.assertIn("Error: model parameter is required and must be a string", result)

    def test_genomic_prediction_different_models(self):
        """Test genomic prediction with different model types."""
        sequence = "ATCGATCGATCGATCGATCG"
        models = ["AlphaPOP-v1", "AlphaPOP-v2", "AlphaPOP-experimental", "custom_model"]

        for model in models:
            result = predict_genomic_effects(sequence, model)
            self.assertIsInstance(result, str)
            self.assertIn(f"Model: {model}", result)
            self.assertIn("AlphaPOP Genomic Effect Prediction", result)

    def test_genomic_prediction_different_sequence_types(self):
        """Test genomic prediction with different DNA sequences."""
        model = "AlphaPOP-v2"
        sequences = [
            "ATCGATCGATCGATCG",  # Simple repeat
            "AAAAAAAAAAAAAAA",   # Homopolymer
            "ATGCTAGCTAGCATGC",  # Mixed bases
            "TTTTTTTTTTTTTTTT",  # T homopolymer
            "GCGCGCGCGCGCGCGC"   # GC repeat
        ]

        for sequence in sequences:
            result = predict_genomic_effects(sequence, model)
            self.assertIsInstance(result, str)
            self.assertIn(f"Sequence Length: {len(sequence)} bp", result)
            self.assertIn("AlphaPOP Genomic Effect Prediction", result)

    @patch('tools.alphapop_mcp.time.sleep', side_effect=Exception("Mock error"))
    def test_genomic_prediction_error_handling(self, mock_sleep):
        """Test error handling during genomic prediction process."""
        result = predict_genomic_effects("ATCGATCG", "test_model")

        # Should return error message
        self.assertIsInstance(result, str)
        self.assertIn("Error in genomic effect prediction", result)
        self.assertIn("Mock error", result)

    def test_genomic_prediction_output_consistency(self):
        """Test that multiple calls with same parameters produce consistent output."""
        sequence = "ATCGATCGATCGATCGATCG"
        model = "AlphaPOP-v2"

        result1 = predict_genomic_effects(sequence, model)
        result2 = predict_genomic_effects(sequence, model)

        # Both should be strings with same key components
        self.assertIsInstance(result1, str)
        self.assertIsInstance(result2, str)

        # Key components should be identical
        key_phrases = [
            "AlphaPOP Genomic Effect Prediction",
            f"Sequence Length: {len(sequence)} bp",
            f"Model: {model}",
            "Regulatory Impact: 0.72"
        ]

        for phrase in key_phrases:
            self.assertIn(phrase, result1)
            self.assertIn(phrase, result2)

    def test_genomic_prediction_comprehensive_coverage(self):
        """Test comprehensive coverage of all prediction components."""
        result = predict_genomic_effects("ATCGATCGATCGATCGATCGATCGATCG", "comprehensive_test")

        # Verify all expected sections are present
        expected_sections = [
            "AlphaPOP Genomic Effect Prediction",
            "Predicting genomic effects...",
            "Prediction Results:",
            "Regulatory Impact:",
            "Splicing Effect:",
            "Protein Function:",
            "Expression Change:",
            "Confidence Score:"
        ]

        for section in expected_sections:
            self.assertIn(section, result, f"Missing section: {section}")

        # Verify all prediction components have values
        prediction_components = [
            "0.72 (Moderate)",  # Regulatory Impact
            "0.15 (Low)",       # Splicing Effect
            "0.89 (High impact)", # Protein Function
            "+2.3 fold",        # Expression Change
            "0.84"              # Confidence Score
        ]

        for component in prediction_components:
            self.assertIn(component, result, f"Missing prediction component: {component}")


if __name__ == '__main__':
    # Set up test environment
    print("=" * 60)
    print("TESTING: predict_genomic_effects() function")
    print("=" * 60)

    # Run tests
    unittest.main(verbosity=2)