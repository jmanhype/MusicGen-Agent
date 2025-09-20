#!/usr/bin/env python3
"""
Test file for score_batch_demo function from score_batch_tool.py

This test verifies the score_batch_demo function which demonstrates
the MCP tool functionality with exact tutorial parameters.

Based on tutorial execution data showing:
- Tool name: "score_batch"
- Description: "Batch variant scoring using AlphaGenome"
- Parameters: vcf_file="variants.vcf", organism="human", scorers=["rna_seq", "atac", "dnase"]
- Expected results: status="success", variants_processed=4, total_scores=132
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock
import time

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../src'))

try:
    from tools.score_batch_tool import score_batch_demo
except ImportError as e:
    print(f"Import error: {e}")
    print("Current working directory:", os.getcwd())
    print("Python path:", sys.path)
    raise


class TestScoreBatchDemo(unittest.TestCase):
    """Test cases for score_batch_demo function"""

    def setUp(self):
        """Set up test fixtures"""
        self.maxDiff = None  # Show full diff on assertion failures

    def test_score_batch_demo_basic_execution(self):
        """Test basic execution of score_batch_demo function"""
        result = score_batch_demo()

        # Verify return type
        self.assertIsInstance(result, str)

        # Verify the result is not empty
        self.assertTrue(len(result) > 0)

        # Verify it doesn't return an error message
        self.assertNotIn("Error in score batch demo", result)

    def test_score_batch_demo_content_verification(self):
        """Test that demo returns expected content from tutorial"""
        result = score_batch_demo()

        # Expected content based on tutorial execution
        expected_strings = [
            "Score Batch MCP Tool Demo",
            "Tool Name: score_batch",
            "Description: Batch variant scoring using AlphaGenome",
            "VCF file: variants.vcf",
            "Organism: human",
            "rna_seq", "atac", "dnase",  # Scorer types from tutorial
            "status: success",
            "variants_processed: 4",
            "total_scores: 132",
            "results_file: variant_scores.csv",
            "MCP tool demonstration completed!"
        ]

        for expected in expected_strings:
            with self.subTest(expected=expected):
                self.assertIn(expected, result, f"Expected '{expected}' not found in result")

    def test_score_batch_demo_execution_parameters(self):
        """Test that demo uses exact tutorial parameters"""
        result = score_batch_demo()

        # Verify exact tutorial parameters are present
        self.assertIn("VCF file: variants.vcf", result)
        self.assertIn("Organism: human", result)
        self.assertIn("['rna_seq', 'atac', 'dnase']", result)

    def test_score_batch_demo_tool_metadata(self):
        """Test that demo includes correct tool metadata"""
        result = score_batch_demo()

        # Verify tool metadata matches tutorial
        self.assertIn("Tool Name: score_batch", result)
        self.assertIn("Description: Batch variant scoring using AlphaGenome", result)

    def test_score_batch_demo_execution_results(self):
        """Test that demo includes expected execution results"""
        result = score_batch_demo()

        # Verify execution results match tutorial expectations
        execution_results = [
            "status: success",
            "results_file: variant_scores.csv",
            "variants_processed: 4",
            "total_scores: 132"
        ]

        for expected_result in execution_results:
            with self.subTest(result=expected_result):
                self.assertIn(expected_result, result)

    @patch('time.sleep')
    def test_score_batch_demo_mock_execution_timing(self, mock_sleep):
        """Test that demo includes timing simulation"""
        result = score_batch_demo()

        # Verify sleep was called (simulating execution time)
        mock_sleep.assert_called_once_with(1)

        # Verify result is still correct
        self.assertIn("MCP tool demonstration completed!", result)

    def test_score_batch_demo_error_handling(self):
        """Test error handling in demo function"""
        # This test verifies the error handling exists
        # Since the function has a try-except block, we test that it exists
        with patch('tools.score_batch_tool.time.sleep', side_effect=Exception("Test error")):
            result = score_batch_demo()
            self.assertIn("Error in score batch demo", result)

    def test_score_batch_demo_structure_validation(self):
        """Test that demo output has expected structure"""
        result = score_batch_demo()

        # Verify structural elements
        self.assertIn("Score Batch MCP Tool Demo", result)
        self.assertIn("=" * 30, result)  # Header separator
        self.assertIn("Execution Parameters:", result)
        self.assertIn("Tool execution result:", result)

    def test_score_batch_demo_no_external_dependencies(self):
        """Test that demo runs without external API calls"""
        # This should complete quickly since it's a mock
        start_time = time.time()
        result = score_batch_demo()
        end_time = time.time()

        # Should complete in reasonable time (allowing for 1 second sleep + overhead)
        self.assertLess(end_time - start_time, 3.0)
        self.assertIn("MCP tool demonstration completed!", result)

    def test_score_batch_demo_tutorial_fidelity(self):
        """Test that demo maintains exact tutorial fidelity"""
        result = score_batch_demo()

        # Verify all tutorial-specific elements are present
        tutorial_elements = [
            "Score Batch MCP Tool Demo",
            "score_batch",
            "Batch variant scoring using AlphaGenome",
            "variants.vcf",
            "human",
            "rna_seq",
            "atac",
            "dnase",
            "variant_scores.csv",
            "4",  # variants_processed
            "132"  # total_scores
        ]

        for element in tutorial_elements:
            with self.subTest(element=element):
                self.assertIn(element, result)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)