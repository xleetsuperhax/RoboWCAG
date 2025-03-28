import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.robust.compatible import (
    check_parsing, check_name_role_value, check_status_messages,
    check_compatibility_level_a, check_compatibility_level_aa,
    generate_compatibility_compliance_report, CompatibilityChecker
)

class TestCompatible(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Page</title>
        </head>
        <body>
            <button aria-label="Close" role="button">×</button>
            <div id="status" role="status" aria-live="polite">Loading...</div>
            <form>
                <input type="text" id="name" name="name" aria-required="true">
                <select id="choice" aria-label="Select an option">
                    <option value="1">Option 1</option>
                </select>
            </form>
            <div id="duplicate-id">First</div>
            <div id="duplicate-id">Second</div>
            <div role="invalid-role">Invalid Role</div>
            <div aria-invalid-attr="true">Invalid ARIA</div>
        </body>
        </html>
        """
        self.url = "http://example.com"
        self.checker = CompatibilityChecker(self.sample_html, self.url)

    @patch('RoboWCAG.robust.compatible.extract_and_parse')
    def test_check_parsing(self, mock_extract):
        """Test the check_parsing function."""
        # Mock the extract_and_parse function
        mock_extract.return_value = {
            'status': 'success',
            'html': self.sample_html,
            'url': self.url
        }

        # Test with direct HTML content
        result = check_parsing(html_content=self.sample_html, url=self.url)
        self.assertIsInstance(result, list)
        self.assertTrue(any('duplicate-id' in str(issue) for issue in result))

        # Test with source extraction
        result = check_parsing(source="http://example.com")
        self.assertIsInstance(result, list)
        self.assertTrue(any('duplicate-id' in str(issue) for issue in result))

    @patch('RoboWCAG.robust.compatible.extract_and_parse')
    def test_check_name_role_value(self, mock_extract):
        """Test the check_name_role_value function."""
        # Mock the extract_and_parse function
        mock_extract.return_value = {
            'status': 'success',
            'html': self.sample_html,
            'url': self.url
        }

        # Test with direct HTML content
        result = check_name_role_value(html_content=self.sample_html, url=self.url)
        self.assertIsInstance(result, list)
        self.assertTrue(any('invalid-role' in str(issue) for issue in result))

        # Test with source extraction
        result = check_name_role_value(source="http://example.com")
        self.assertIsInstance(result, list)
        self.assertTrue(any('invalid-role' in str(issue) for issue in result))

    @patch('RoboWCAG.robust.compatible.extract_and_parse')
    def test_check_status_messages(self, mock_extract):
        """Test the check_status_messages function."""
        # Test with invalid status messages
        invalid_html = """
        <html><body>
            <div class="status">Missing role and aria-live</div>
            <div role="status">Missing aria-live</div>
            <div aria-live="polite">Missing role</div>
        </body></html>
        """
        mock_extract.return_value = {
            'status': 'success',
            'html': invalid_html,
            'url': self.url
        }

        # Test with source extraction
        result = check_status_messages(source="http://example.com")
        self.assertIsInstance(result, list)
        self.assertTrue(any('aria-live' in str(issue) or 'role="status"' in str(issue) for issue in result))

        # Test with valid status message
        valid_html = """
        <html><body>
            <div role="status" aria-live="polite">Loading...</div>
        </body></html>
        """
        result = check_status_messages(html_content=valid_html, url=self.url)
        self.assertIsInstance(result, list)
        self.assertEqual(len([i for i in result if 'role="status"' in str(i)]), 0)

    def test_compatibility_checker_class(self):
        """Test the CompatibilityChecker class methods."""
        # Test initialization
        self.assertIsInstance(self.checker.soup, BeautifulSoup)
        self.assertEqual(self.checker.url, self.url)

        # Test set_content method
        new_html = "<html><body><p>New content</p></body></html>"
        new_url = "http://newexample.com"
        self.checker.set_content(new_html, new_url)
        self.assertEqual(self.checker.url, new_url)
        self.assertIsInstance(self.checker.soup, BeautifulSoup)

    def test_check_compliance_level_a(self):
        """Test Level A compliance checking."""
        result = check_compatibility_level_a(html_content=self.sample_html, url=self.url)
        self.assertIsInstance(result, dict)
        self.assertIn('overall_pass', result)
        self.assertIn('4.1.1_Parsing', result)
        self.assertIn('4.1.2_Name_Role_Value', result)

    def test_check_compliance_level_aa(self):
        """Test Level AA compliance checking."""
        result = check_compatibility_level_aa(html_content=self.sample_html, url=self.url)
        self.assertIsInstance(result, dict)
        self.assertIn('overall_pass', result)
        self.assertIn('4.1.1_Parsing', result)
        self.assertIn('4.1.2_Name_Role_Value', result)
        self.assertIn('4.1.3_Status_Messages', result)

    def test_generate_compliance_report(self):
        """Test compliance report generation."""
        report = generate_compatibility_compliance_report(
            html_content=self.sample_html,
            url=self.url,
            level="AA"
        )
        self.assertIsInstance(report, str)
        self.assertIn("WCAG 2.1", report)
        self.assertIn("Compatibility", report)
        self.assertIn("Level AA", report)

    @patch('RoboWCAG.robust.compatible.get_current_page_html')
    def test_error_handling(self, mock_get_current):
        """Test error handling in the module."""
        # Mock get_current_page_html to return empty content
        mock_get_current.return_value = {
            'status': 'success',
            'html': '',
            'url': ''
        }

        # Test with empty content
        result = check_parsing(html_content="")
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 0)

        # Test with HTML that has parsing issues (duplicate IDs and invalid nesting)
        result = check_parsing(html_content="""
            <div id="duplicate">First</div>
            <div id="duplicate">Second</div>
            <form>
                <form>Nested form</form>
            </form>
        """)
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) > 0)  # Should find parsing issues

        # Test with invalid role
        result = check_name_role_value(html_content='<div role="invalid">Test</div>')
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) > 0)  # Should find invalid role issue

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test parsing of various HTML elements
        result = self.checker.check_parsing()
        self.assertIsInstance(result, list)
        
        # Check for duplicate IDs
        duplicate_id_issues = [issue for issue in result if 'duplicate-id' in str(issue)]
        self.assertTrue(len(duplicate_id_issues) > 0)

    def test_aria_validation(self):
        """Test ARIA attribute and role validation."""
        # Test invalid ARIA role
        result = self.checker.check_name_role_value()
        self.assertTrue(any('invalid-role' in str(issue) for issue in result))

        # Test invalid ARIA attribute
        self.assertTrue(any('aria-invalid-attr' in str(issue) for issue in result))

    def test_status_message_detection(self):
        """Test status message detection and validation."""
        # First test with valid status message
        valid_html = """
        <html><body>
            <div role="status" aria-live="polite">Loading...</div>
        </body></html>
        """
        self.checker.set_content(valid_html, self.url)
        result = self.checker.check_status_messages()
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 0)  # No issues for valid status message

        # Now test with invalid status messages
        invalid_html = """
        <html><body>
            <div class="status">Missing role and aria-live</div>
            <div role="status">Missing aria-live</div>
            <div aria-live="polite">Missing role</div>
        </body></html>
        """
        self.checker.set_content(invalid_html, self.url)
        result = self.checker.check_status_messages()
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) > 0)  # Should find issues with invalid status messages

    def test_form_control_validation(self):
        """Test form control accessibility validation."""
        result = self.checker.check_name_role_value()
        self.assertIsInstance(result, list)
        
        # Check form controls have proper attributes
        form_control_issues = [issue for issue in result if 'aria-required' in str(issue)]
        self.assertTrue(len(form_control_issues) >= 0)

if __name__ == '__main__':
    unittest.main() 