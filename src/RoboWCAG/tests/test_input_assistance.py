import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.understandable.input_assistance import (
    check_error_identification,
    check_labels_or_instructions,
    check_error_suggestion,
    check_error_prevention_legal,
    check_help,
    check_error_prevention_all,
    analyze_input_assistance_accessibility,
    generate_input_assistance_report,
    check_input_assistance_level_a,
    check_input_assistance_level_aa,
    check_input_assistance_level_aaa,
    generate_input_assistance_compliance_report,
    InputAssistanceChecker
)

class TestInputAssistance(unittest.TestCase):
    def setUp(self):
        """Set up test cases with sample HTML content."""
        self.sample_html = """
        <html lang="en">
            <head>
                <title>Test Form</title>
            </head>
            <body>
                <form id="test-form">
                    <div class="form-group">
                        <label for="name">Name:</label>
                        <input type="text" id="name" name="name" required>
                        <div class="error-message" id="name-error">Please enter your name</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="email">Email:</label>
                        <input type="email" id="email" name="email" required>
                        <div class="error-message" id="email-error">Please enter a valid email address</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="password">Password:</label>
                        <input type="password" id="password" name="password" required>
                        <div class="help-text">Password must be at least 8 characters long</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="confirm-password">Confirm Password:</label>
                        <input type="password" id="confirm-password" name="confirm-password" required>
                        <div class="error-message" id="confirm-password-error">Passwords do not match</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="payment">Payment Amount:</label>
                        <input type="number" id="payment" name="payment" required>
                        <div class="help-text">Enter amount in USD</div>
                    </div>
                    
                    <button type="submit">Submit</button>
                </form>
                
                <div class="help-section">
                    <h3>Need Help?</h3>
                    <p>Contact our support team at support@example.com</p>
                </div>
            </body>
        </html>
        """
        self.url = "http://example.com"
        self.api_key = "test_api_key"
        self.checker = InputAssistanceChecker(self.sample_html, self.url, self.api_key)

    def test_check_error_identification(self):
        """Test the check_error_identification function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_error_identification(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_labels_or_instructions(self):
        """Test the check_labels_or_instructions function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_labels_or_instructions(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_error_suggestion(self):
        """Test the check_error_suggestion function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_error_suggestion(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_error_prevention_legal(self):
        """Test the check_error_prevention_legal function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_error_prevention_legal(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_help(self):
        """Test the check_help function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_help(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_error_prevention_all(self):
        """Test the check_error_prevention_all function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_error_prevention_all(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_analyze_input_assistance_accessibility(self):
        """Test the analyze_input_assistance_accessibility function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = analyze_input_assistance_accessibility(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('3.3.1_Error_Identification', result)
            self.assertIn('3.3.2_Labels_or_Instructions', result)
            self.assertIn('3.3.3_Error_Suggestion', result)
            self.assertIn('3.3.4_Error_Prevention_Legal', result)
            self.assertIn('3.3.5_Help', result)
            self.assertIn('3.3.6_Error_Prevention_All', result)

    def test_generate_accessibility_report(self):
        """Test the generate_accessibility_report function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = generate_input_assistance_report(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, str)
            self.assertIn('Input Assistance Accessibility Report', result)

    def test_check_input_assistance_level_a(self):
        """Test the check_input_assistance_level_a function."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_input_assistance_level_a(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('3.3.1_Error_Identification', result)
            self.assertIn('3.3.2_Labels_or_Instructions', result)
            self.assertIn('overall_pass', result)

    def test_input_assistance_checker_class(self):
        """Test the InputAssistanceChecker class methods."""
        # Test set_content
        new_html = "<html><body><form><input type='text'></form></body></html>"
        self.checker.set_content(new_html, "http://new-example.com")
        self.assertEqual(self.checker.html_content, new_html)
        self.assertEqual(self.checker.url, "http://new-example.com")

        # Test run_all_checks
        results = self.checker.run_all_checks()
        self.assertIsInstance(results, dict)
        self.assertIn('3.3.1_Error_Identification', results)
        self.assertIn('3.3.2_Labels_or_Instructions', results)
        self.assertIn('3.3.3_Error_Suggestion', results)
        self.assertIn('3.3.4_Error_Prevention_Legal', results)
        self.assertIn('3.3.5_Help', results)
        self.assertIn('3.3.6_Error_Prevention_All', results)

        # Test check_compliance_level
        level_a_results = self.checker.check_compliance_level('A')
        self.assertIsInstance(level_a_results, dict)
        self.assertIn('overall_pass', level_a_results)

    def test_error_handling(self):
        """Test error handling in various functions."""
        with patch('RoboWCAG.understandable.input_assistance.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
            
            # Test error handling in check_error_identification
            result = check_error_identification(html_content="")
            self.assertIsInstance(result, list)
            self.assertIn('error', result[0])

            # Test error handling in analyze_input_assistance_accessibility
            result = analyze_input_assistance_accessibility(html_content="")
            self.assertIsInstance(result, dict)
            self.assertIn('error', result)

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test with malformed HTML
        malformed_html = "<html><body><form><input>Unclosed form"
        checker = InputAssistanceChecker(malformed_html)
        results = checker.check_error_identification()
        self.assertIsInstance(results, list)

        # Test with empty HTML
        empty_html = ""
        checker = InputAssistanceChecker(empty_html)
        results = checker.check_error_identification()
        self.assertIsInstance(results, list)

    def test_find_error_messages(self):
        """Test the _find_error_messages helper method."""
        # Create a test HTML with various error messages
        test_html = """
        <form>
            <div class="error">Invalid input</div>
            <div class="error-message">Required field</div>
            <div class="validation-error">Invalid format</div>
            <div class="alert">Warning message</div>
        </form>
        """
        checker = InputAssistanceChecker(test_html)
        error_messages = checker._find_error_messages()
        self.assertIsInstance(error_messages, list)
        self.assertGreater(len(error_messages), 0)

    def test_find_associated_input(self):
        """Test the _find_associated_input helper method."""
        # Create a test HTML with error messages and associated inputs
        test_html = """
        <form>
            <div class="form-group">
                <input type="text" id="name" aria-errormessage="name-error">
                <div id="name-error" class="error">Name is required</div>
            </div>
            
            <div class="form-group">
                <label for="email">Email:</label>
                <input type="email" id="email">
                <div class="error">Please enter a valid email</div>
            </div>
        </form>
        """
        checker = InputAssistanceChecker(test_html)
        
        # Test finding input by aria-errormessage
        error_element = checker.soup.find(id="name-error")
        associated_input = checker._find_associated_input(error_element)
        self.assertIsNotNone(associated_input)
        self.assertEqual(associated_input.get('id'), 'name')
        
        # Test finding input within the same form group
        error_element = checker.soup.find(class_="error", string="Please enter a valid email")
        associated_input = checker._find_associated_input(error_element)
        self.assertIsNotNone(associated_input)
        self.assertEqual(associated_input.get('id'), 'email')

if __name__ == '__main__':
    unittest.main() 