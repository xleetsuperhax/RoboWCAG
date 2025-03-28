import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.understandable.readable import (
    check_language_of_page,
    check_language_of_parts,
    check_unusual_words,
    check_abbreviations,
    check_reading_level,
    check_pronunciation,
    analyze_readable_accessibility,
    generate_readable_accessibility_report,
    check_readable_accessibility_level_a,
    check_readable_accessibility_level_aa,
    check_readable_accessibility_level_aaa,
    generate_readable_accessibility_compliance_report,
    ReadableChecker
)

class TestReadable(unittest.TestCase):
    def setUp(self):
        """Set up test cases with sample HTML content."""
        self.sample_html = """
        <html lang="en">
            <head>
                <title>Test Page</title>
            </head>
            <body>
                <h1>Welcome to the Test Page</h1>
                <p>This is a sample paragraph with some text.</p>
                <div lang="fr">
                    <p>Ceci est un paragraphe en français.</p>
                </div>
                <div lang="es">
                    <p>Este es un párrafo en español.</p>
                </div>
                <p>Here's an <abbr title="World Health Organization">WHO</abbr> abbreviation.</p>
                <p>This is a complex paragraph with technical terminology that might be difficult to understand.</p>
            </body>
        </html>
        """
        self.url = "http://example.com"
        self.api_key = "test_api_key"
        self.checker = ReadableChecker(self.sample_html, self.url, self.api_key)

    def test_check_language_of_page(self):
        """Test the check_language_of_page function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_language_of_page(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_language_of_parts(self):
        """Test the check_language_of_parts function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_language_of_parts(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_unusual_words(self):
        """Test the check_unusual_words function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_unusual_words(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_abbreviations(self):
        """Test the check_abbreviations function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_abbreviations(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_reading_level(self):
        """Test the check_reading_level function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_reading_level(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_pronunciation(self):
        """Test the check_pronunciation function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_pronunciation(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_analyze_readable_accessibility(self):
        """Test the analyze_readable_accessibility function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = analyze_readable_accessibility(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('3.1.1_Language_of_Page', result)
            self.assertIn('3.1.2_Language_of_Parts', result)
            self.assertIn('3.1.3_Unusual_Words', result)
            self.assertIn('3.1.4_Abbreviations', result)
            self.assertIn('3.1.5_Reading_Level', result)
            self.assertIn('3.1.6_Pronunciation', result)

    def test_generate_accessibility_report(self):
        """Test the generate_accessibility_report function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = generate_readable_accessibility_report(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, str)
            self.assertIn('Readable Accessibility Report', result)

    def test_check_readable_accessibility_level_a(self):
        """Test the check_readable_accessibility_level_a function."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_readable_accessibility_level_a(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('3.1.1_Language_of_Page', result)
            self.assertIn('overall_pass', result)

    def test_readable_checker_class(self):
        """Test the ReadableChecker class methods."""
        # Test set_content
        new_html = "<html lang='en'><body><p>New content</p></body></html>"
        self.checker.set_content(new_html, "http://new-example.com")
        self.assertEqual(self.checker.html_content, new_html)
        self.assertEqual(self.checker.url, "http://new-example.com")

        # Test run_all_checks
        results = self.checker.run_all_checks()
        self.assertIsInstance(results, dict)
        self.assertIn('3.1.1_Language_of_Page', results)
        self.assertIn('3.1.2_Language_of_Parts', results)
        self.assertIn('3.1.3_Unusual_Words', results)
        self.assertIn('3.1.4_Abbreviations', results)
        self.assertIn('3.1.5_Reading_Level', results)
        self.assertIn('3.1.6_Pronunciation', results)

        # Test check_compliance_level
        level_a_results = self.checker.check_compliance_level('A')
        self.assertIsInstance(level_a_results, dict)
        self.assertIn('overall_pass', level_a_results)

    def test_error_handling(self):
        """Test error handling in various functions."""
        with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
            
            # Test error handling in check_language_of_page
            result = check_language_of_page(html_content="")
            self.assertIsInstance(result, list)
            self.assertIn('error', result[0])

            # Test error handling in analyze_readable_accessibility
            result = analyze_readable_accessibility(html_content="")
            self.assertIsInstance(result, dict)
            self.assertIn('error', result)

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test with malformed HTML
        malformed_html = "<html><body><div>Unclosed div"
        checker = ReadableChecker(malformed_html)
        results = checker.check_language_of_page()
        self.assertIsInstance(results, list)

        # Test with empty HTML
        empty_html = ""
        checker = ReadableChecker(empty_html)
        results = checker.check_language_of_page()
        self.assertIsInstance(results, list)

if __name__ == '__main__':
    unittest.main() 