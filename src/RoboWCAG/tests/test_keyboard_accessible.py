import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.operable.keyboard_accessible import (
    check_keyboard_operable,
    check_no_keyboard_trap,
    check_keyboard_no_exception,
    check_character_key_shortcuts,
    analyze_keyboard_accessibility,
    generate_accessibility_report,
    check_keyboard_accessibility_level_a,
    check_keyboard_accessibility_level_aa,
    check_keyboard_accessibility_level_aaa,
    generate_keyboard_accessibility_compliance_report,
    KeyboardAccessibilityChecker
)

class TestKeyboardAccessible(unittest.TestCase):
    def setUp(self):
        """Set up test cases with sample HTML content."""
        self.sample_html = """
        <html>
            <body>
                <button>Click me</button>
                <a href="#">Link</a>
                <input type="text" />
                <div role="button" tabindex="0">Custom button</div>
                <div role="link" tabindex="0">Custom link</div>
                <div role="textbox" tabindex="0">Custom textbox</div>
            </body>
        </html>
        """
        self.url = "http://example.com"
        self.checker = KeyboardAccessibilityChecker(self.sample_html, self.url)

    def test_check_keyboard_operable(self):
        """Test the check_keyboard_operable function."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_keyboard_operable(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_no_keyboard_trap(self):
        """Test the check_no_keyboard_trap function."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_no_keyboard_trap(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_keyboard_no_exception(self):
        """Test the check_keyboard_no_exception function."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_keyboard_no_exception(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_character_key_shortcuts(self):
        """Test the check_character_key_shortcuts function."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_character_key_shortcuts(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_analyze_keyboard_accessibility(self):
        """Test the analyze_keyboard_accessibility function."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = analyze_keyboard_accessibility(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('2.1.1_Keyboard', result)
            self.assertIn('2.1.2_No_Keyboard_Trap', result)
            self.assertIn('2.1.3_Keyboard_No_Exception', result)
            self.assertIn('2.1.4_Character_Key_Shortcuts', result)

    def test_generate_accessibility_report(self):
        """Test the generate_accessibility_report function."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = generate_accessibility_report(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, str)
            self.assertIn('Keyboard Accessibility Report', result)

    def test_check_keyboard_accessibility_level_a(self):
        """Test the check_keyboard_accessibility_level_a function."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_keyboard_accessibility_level_a(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('2.1.1_Keyboard', result)
            self.assertIn('2.1.2_No_Keyboard_Trap', result)
            self.assertIn('2.1.4_Character_Key_Shortcuts', result)
            self.assertIn('overall_pass', result)

    def test_keyboard_accessibility_checker_class(self):
        """Test the KeyboardAccessibilityChecker class methods."""
        # Test set_content
        new_html = "<html><body><button>New button</button></body></html>"
        self.checker.set_content(new_html, "http://new-example.com")
        self.assertEqual(self.checker.html_content, new_html)
        self.assertEqual(self.checker.url, "http://new-example.com")

        # Test run_all_checks
        results = self.checker.run_all_checks()
        self.assertIsInstance(results, dict)
        self.assertIn('2.1.1_Keyboard', results)
        self.assertIn('2.1.2_No_Keyboard_Trap', results)
        self.assertIn('2.1.3_Keyboard_No_Exception', results)
        self.assertIn('2.1.4_Character_Key_Shortcuts', results)

        # Test check_compliance_level
        level_a_results = self.checker.check_compliance_level('A')
        self.assertIsInstance(level_a_results, dict)
        self.assertIn('overall_pass', level_a_results)

    def test_error_handling(self):
        """Test error handling in various functions."""
        with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
            
            # Test error handling in check_keyboard_operable
            result = check_keyboard_operable(html_content="")
            self.assertIsInstance(result, list)
            self.assertIn('error', result[0])

            # Test error handling in analyze_keyboard_accessibility
            result = analyze_keyboard_accessibility(html_content="")
            self.assertIsInstance(result, dict)
            self.assertIn('error', result)

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test with malformed HTML
        malformed_html = "<html><body><div>Unclosed div"
        checker = KeyboardAccessibilityChecker(malformed_html)
        results = checker.check_keyboard_operable()
        self.assertIsInstance(results, list)

        # Test with empty HTML
        empty_html = ""
        checker = KeyboardAccessibilityChecker(empty_html)
        results = checker.check_keyboard_operable()
        self.assertIsInstance(results, list)

if __name__ == '__main__':
    unittest.main() 