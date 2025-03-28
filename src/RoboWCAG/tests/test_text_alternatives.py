import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.perceivable.text_alternatives import (
    check_non_text_content,
    analyze_text_alternatives,
    generate_text_alternatives_report,
    check_text_alternatives_level_a,
    check_text_alternatives_level_aa,
    check_text_alternatives_level_aaa,
    generate_text_alternatives_compliance_report,
    check_image_alt_text,
    check_multimedia_alternatives,
    check_iframe_alternatives,
    check_captcha_alternatives,
    TextAlternativesChecker
)

class TestTextAlternatives(unittest.TestCase):
    def setUp(self):
        """Set up test cases with sample HTML content."""
        self.sample_html = """
        <html>
            <head>
                <title>Sample Page Title</title>
            </head>
            <body>
                <header>
                    <nav>
                        <a href="#">Home</a>
                        <a href="#">About</a>
                        <a href="#">Contact</a>
                    </nav>
                </header>
                <main>
                    <h1>Main Heading</h1>
                    <h2>Subheading</h2>
                    <p>This is a paragraph with <strong>important</strong> content.</p>
                    
                    <!-- Images with different alt text scenarios -->
                    <img src="sample.jpg" alt="Sample image with proper alt text">
                    <img src="decorative.jpg" alt="">
                    <img src="missing-alt.jpg">
                    
                    <!-- Multimedia content -->
                    <video controls>
                        <source src="sample.mp4" type="video/mp4">
                        <track kind="captions" src="captions.vtt" srclang="en" label="English" default>
                    </video>
                    <audio controls>
                        <source src="sample.mp3" type="audio/mpeg">
                        <track kind="captions" src="audio-captions.vtt" srclang="en" label="English" default>
                    </audio>
                    
                    <!-- Iframe content -->
                    <iframe src="https://example.com" title="Sample iframe with title"></iframe>
                    <iframe src="https://example.com"></iframe>
                    
                    <!-- CAPTCHA -->
                    <div class="captcha">
                        <img src="captcha.jpg" alt="CAPTCHA image">
                        <input type="text" name="captcha" placeholder="Enter CAPTCHA">
                    </div>
                    
                    <!-- ASCII art -->
                    <pre>
                        /\\___/\\
                       (  o o  )
                        \\  ^  /
                    </pre>
                    
                    <!-- Text in images -->
                    <img src="logo.png" alt="Company Logo">
                </main>
                <footer>
                    <p>Footer content</p>
                </footer>
            </body>
        </html>
        """
        self.url = "http://example.com"
        self.api_key = "test_api_key"
        self.checker = TextAlternativesChecker(self.sample_html, self.url, self.api_key)

    def test_check_non_text_content(self):
        """Test the check_non_text_content function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
             patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            mock_validate.return_value = {'is_filename': False, 'is_placeholder': False}
            
            result = check_non_text_content(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_image_alt_text(self):
        """Test the check_image_alt_text function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
             patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            mock_validate.return_value = {'is_filename': False, 'is_placeholder': False}
            
            result = check_image_alt_text(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_multimedia_alternatives(self):
        """Test the check_multimedia_alternatives function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_multimedia_alternatives(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_iframe_alternatives(self):
        """Test the check_iframe_alternatives function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_iframe_alternatives(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_captcha_alternatives(self):
        """Test the check_captcha_alternatives function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_captcha_alternatives(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_analyze_text_alternatives(self):
        """Test the analyze_text_alternatives function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
             patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            mock_validate.return_value = {'is_filename': False, 'is_placeholder': False}
            
            result = analyze_text_alternatives(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('1.1.1_Non_Text_Content', result)
            self.assertIsInstance(result['1.1.1_Non_Text_Content'], list)
            
            # Verify that the list contains issues for different types of content
            issues = result['1.1.1_Non_Text_Content']
            has_image_issue = any('Image missing alt attribute' in issue['issue'] for issue in issues)
            has_multimedia_issue = any('Audio element without apparent transcript' in issue['issue'] for issue in issues)
            has_iframe_issue = any('Iframe missing title attribute' in issue['issue'] for issue in issues)
            has_captcha_issue = any('CAPTCHA found without apparent alternative methods' in issue['issue'] for issue in issues)
            
            self.assertTrue(has_image_issue, "No image-related issues found")
            self.assertTrue(has_multimedia_issue, "No multimedia-related issues found")
            self.assertTrue(has_iframe_issue, "No iframe-related issues found")
            self.assertTrue(has_captcha_issue, "No CAPTCHA-related issues found")

    def test_generate_text_alternatives_report(self):
        """Test the generate_text_alternatives_report function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
             patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            mock_validate.return_value = {'is_filename': False, 'is_placeholder': False}
            
            result = generate_text_alternatives_report(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, str)
            self.assertIn('Text Alternatives Accessibility Report', result)

    def test_check_text_alternatives_level_a(self):
        """Test the check_text_alternatives_level_a function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
             patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            mock_validate.return_value = {'is_filename': False, 'is_placeholder': False}
            
            result = check_text_alternatives_level_a(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('1.1.1_Non_Text_Content', result)
            self.assertIn('overall_pass', result)

    def test_check_text_alternatives_level_aa(self):
        """Test the check_text_alternatives_level_aa function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
             patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            mock_validate.return_value = {'is_filename': False, 'is_placeholder': False}
            
            result = check_text_alternatives_level_aa(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('overall_pass', result)

    def test_check_text_alternatives_level_aaa(self):
        """Test the check_text_alternatives_level_aaa function."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
             patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            mock_validate.return_value = {'is_filename': False, 'is_placeholder': False}
            
            result = check_text_alternatives_level_aaa(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('overall_pass', result)

    def test_text_alternatives_checker_class(self):
        """Test the TextAlternativesChecker class methods."""
        # Test set_content
        new_html = "<html><body><h1>New Content</h1></body></html>"
        self.checker.set_content(new_html, "http://new-example.com")
        self.assertEqual(self.checker.html_content, new_html)
        self.assertEqual(self.checker.url, "http://new-example.com")

        # Test run_all_checks
        results = self.checker.run_all_checks()
        self.assertIsInstance(results, dict)
        self.assertIn('1.1.1_Non_Text_Content', results)
        self.assertIsInstance(results['1.1.1_Non_Text_Content'], list)

        # Test check_compliance_level
        level_a_results = self.checker.check_compliance_level('A')
        self.assertIsInstance(level_a_results, dict)
        self.assertIn('overall_pass', level_a_results)

    def test_error_handling(self):
        """Test error handling in various functions."""
        with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
            
            # Test error handling in check_non_text_content
            result = check_non_text_content(html_content="")
            self.assertIsInstance(result, list)
            self.assertIn('error', result[0])

            # Test error handling in analyze_text_alternatives
            result = analyze_text_alternatives(html_content="")
            self.assertIsInstance(result, dict)
            self.assertIn('error', result)

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test with malformed HTML
        malformed_html = "<html><body><div>Unclosed div"
        checker = TextAlternativesChecker(malformed_html)
        results = checker.check_non_text_content()
        self.assertIsInstance(results, list)

        # Test with empty HTML
        empty_html = ""
        checker = TextAlternativesChecker(empty_html)
        results = checker.check_non_text_content()
        self.assertIsInstance(results, list)

if __name__ == '__main__':
    unittest.main() 