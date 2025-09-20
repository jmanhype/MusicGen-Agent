#!/usr/bin/env python3
"""
Test file for execute_score_batch function from score_batch_tool.py

This test verifies the execute_score_batch function which provides
parametrized execution of the score batch tool with validation.

Based on tutorial execution data showing:
- Required parameter: vcf_file (string)
- Optional parameters: organism (default: "human"), scorers (default: None)
- Input validation for vcf_file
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
    from tools.score_batch_tool import execute_score_batch
except ImportError as e:
    print(f"Import error: {e}")
    print("Current working directory:", os.getcwd())
    print("Python path:", sys.path)
    raise


class TestExecuteScoreBatch(unittest.TestCase):
    """Test cases for execute_score_batch function"""

    def setUp(self):
        """Set up test fixtures"""
        self.maxDiff = None  # Show full diff on assertion failures

    def test_execute_score_batch_basic_execution(self):
        """Test basic execution with minimal parameters"""
        result = execute_score_batch("test.vcf")

        # Verify return type
        self.assertIsInstance(result, str)

        # Verify the result is not empty
        self.assertTrue(len(result) > 0)

        # Verify it doesn't return an error message
        self.assertNotIn("Error executing score batch", result)

    def test_execute_score_batch_with_tutorial_parameters(self):
        """Test execution with exact tutorial parameters"""
        result = execute_score_batch(
            vcf_file="variants.vcf",
            organism="human",
            scorers=["rna_seq", "atac", "dnase"]
        )

        # Verify expected content based on tutorial
        expected_strings = [
            "Score Batch Tool Execution",
            "VCF file: variants.vcf",
            "Organism: human",
            "Scorers: ['rna_seq', 'atac', 'dnase']",
            "status: success",
            "variants_processed: 4",
            "total_scores: 132",
            "results_file: variant_scores.csv"
        ]

        for expected in expected_strings:
            with self.subTest(expected=expected):
                self.assertIn(expected, result, f"Expected '{expected}' not found in result")

    def test_execute_score_batch_default_parameters(self):
        """Test execution with default parameters"""
        result = execute_score_batch("test.vcf")

        # Verify default values are applied
        self.assertIn("VCF file: test.vcf", result)
        self.assertIn("Organism: human", result)  # Default organism
        self.assertIn("Scorers: default", result)  # Default scorers (None becomes 'default')

    def test_execute_score_batch_custom_organism(self):
        """Test execution with custom organism"""
        result = execute_score_batch("test.vcf", organism="mouse")

        self.assertIn("VCF file: test.vcf", result)
        self.assertIn("Organism: mouse", result)
        self.assertIn("Scorers: default", result)

    def test_execute_score_batch_custom_scorers(self):
        """Test execution with custom scorers"""
        custom_scorers = ["custom_scorer1", "custom_scorer2"]
        result = execute_score_batch("test.vcf", scorers=custom_scorers)

        self.assertIn("VCF file: test.vcf", result)
        self.assertIn("Organism: human", result)  # Default organism
        self.assertIn("['custom_scorer1', 'custom_scorer2']", result)

    def test_execute_score_batch_all_custom_parameters(self):
        """Test execution with all custom parameters"""
        result = execute_score_batch(
            vcf_file="custom.vcf",
            organism="zebrafish",
            scorers=["scorer1", "scorer2", "scorer3"]
        )

        self.assertIn("VCF file: custom.vcf", result)
        self.assertIn("Organism: zebrafish", result)
        self.assertIn("['scorer1', 'scorer2', 'scorer3']", result)

    def test_execute_score_batch_input_validation_empty_vcf(self):
        """Test input validation for empty vcf_file"""
        result = execute_score_batch("")

        self.assertIn("Error: vcf_file parameter is required", result)

    def test_execute_score_batch_input_validation_none_vcf(self):
        """Test input validation for None vcf_file"""
        result = execute_score_batch(None)

        self.assertIn("Error: vcf_file parameter is required", result)

    def test_execute_score_batch_input_validation_non_string_vcf(self):
        """Test input validation for non-string vcf_file"""
        result = execute_score_batch(123)

        self.assertIn("Error: vcf_file must be a string", result)

    def test_execute_score_batch_input_validation_list_vcf(self):
        """Test input validation for list vcf_file"""
        result = execute_score_batch(["test.vcf"])

        self.assertIn("Error: vcf_file must be a string", result)

    def test_execute_score_batch_execution_results(self):
        """Test that execution includes expected results"""
        result = execute_score_batch("test.vcf")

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
    def test_execute_score_batch_mock_execution_timing(self, mock_sleep):
        """Test that execution includes timing simulation"""
        result = execute_score_batch("test.vcf")

        # Verify sleep was called (simulating execution time)
        mock_sleep.assert_called_once_with(1)

        # Verify result is still correct
        self.assertIn("Execution Results:", result)

    def test_execute_score_batch_error_handling(self):
        """Test error handling in execute function"""
        # Test with exception during execution
        with patch('tools.score_batch_tool.time.sleep', side_effect=Exception("Test error")):
            result = execute_score_batch("test.vcf")
            self.assertIn("Error executing score batch", result)

    def test_execute_score_batch_structure_validation(self):
        """Test that execution output has expected structure"""
        result = execute_score_batch("test.vcf")

        # Verify structural elements
        self.assertIn("Score Batch Tool Execution", result)
        self.assertIn("VCF file:", result)
        self.assertIn("Organism:", result)
        self.assertIn("Scorers:", result)
        self.assertIn("Execution Results:", result)

    def test_execute_score_batch_no_external_dependencies(self):
        """Test that execution runs without external API calls"""
        # This should complete quickly since it's a mock
        start_time = time.time()
        result = execute_score_batch("test.vcf")
        end_time = time.time()

        # Should complete in reasonable time (allowing for 1 second sleep + overhead)
        self.assertLess(end_time - start_time, 3.0)
        self.assertIn("Execution Results:", result)

    def test_execute_score_batch_edge_cases(self):
        """Test edge cases for scorers parameter"""
        # Test with empty list (should become 'default' due to `scorers or 'default'`)
        result = execute_score_batch("test.vcf", scorers=[])
        self.assertIn("Scorers: default", result)

        # Test with single scorer
        result = execute_score_batch("test.vcf", scorers=["single_scorer"])
        self.assertIn("['single_scorer']", result)

    def test_execute_score_batch_tutorial_fidelity(self):
        """Test that function maintains exact tutorial fidelity"""
        # Test with exact tutorial parameters
        result = execute_score_batch(
            vcf_file="variants.vcf",
            organism="human",
            scorers=["rna_seq", "atac", "dnase"]
        )

        # Verify all tutorial-specific elements are present
        tutorial_elements = [
            "variants.vcf",
            "human",
            "rna_seq",
            "atac",
            "dnase",
            "variant_scores.csv",
            "4",  # variants_processed
            "132",  # total_scores
            "success"
        ]

        for element in tutorial_elements:
            with self.subTest(element=element):
                self.assertIn(element, result)

    def test_execute_score_batch_parameter_types(self):
        """Test parameter type handling"""
        # String parameters should work
        result = execute_score_batch("test.vcf", organism="human")
        self.assertNotIn("Error", result)

        # List parameters should work for scorers
        result = execute_score_batch("test.vcf", scorers=["test"])
        self.assertNotIn("Error", result)

    def test_execute_score_batch_long_filenames(self):
        """Test with long filename to ensure no truncation issues"""
        long_filename = "very_long_filename_" + "x" * 50 + ".vcf"
        result = execute_score_batch(long_filename)

        self.assertIn(long_filename, result)
        self.assertIn("Execution Results:", result)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)