import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.perceivable.distinguishable import (
    check_use_of_color,
    check_audio_control,
    check_contrast_minimum,
    check_resize_text,
    check_images_of_text,
    check_contrast_enhanced,
    check_visual_presentation,
    check_images_of_text_no_exception,
    check_reflow,
    check_non_text_contrast,
    check_text_spacing,
    check_content_on_hover_or_focus,
    analyze_distinguishable_accessibility,
    generate_distinguishable_accessibility_report,
    check_distinguishable_level_a,
    check_distinguishable_level_aa,
    check_distinguishable_level_aaa,
    generate_distinguishable_compliance_report,
    DistinguishableChecker
)

class TestDistinguishable(unittest.TestCase):
    def setUp(self):
        """Set up test cases with sample HTML content."""
        self.sample_html = """
        <html>
            <head>
                <title>Sample Page Title</title>
                <style>
                    .text { color: #000000; }
                    .large-text { font-size: 24px; }
                    .hover-content { display: none; }
                    .element:hover .hover-content { display: block; }
                </style>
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
                    <form>
                        <label for="name">Name:</label>
                        <input type="text" id="name" name="name">
                        <label for="email">Email:</label>
                        <input type="email" id="email" name="email">
                        <button type="submit">Submit</button>
                    </form>
                    <div class="element">
                        <button>Hover me</button>
                        <div class="hover-content">Hidden content</div>
                    </div>
                    <audio controls>
                        <source src="sample.mp3" type="audio/mpeg">
                    </audio>
                    <img src="sample.jpg" alt="Sample image">
                </main>
                <footer>
                    <p>Footer content</p>
                </footer>
            </body>
        </html>
        """
        self.url = "http://example.com"
        self.api_key = "test_api_key"
        self.checker = DistinguishableChecker(self.sample_html, self.url, self.api_key)

    def test_check_use_of_color(self):
        """Test the check_use_of_color function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_use_of_color(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_audio_control(self):
        """Test the check_audio_control function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_audio_control(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_contrast_minimum(self):
        """Test the check_contrast_minimum function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_contrast_minimum(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_resize_text(self):
        """Test the check_resize_text function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_resize_text(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_images_of_text(self):
        """Test the check_images_of_text function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_images_of_text(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_contrast_enhanced(self):
        """Test the check_contrast_enhanced function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_contrast_enhanced(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_visual_presentation(self):
        """Test the check_visual_presentation function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_visual_presentation(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_images_of_text_no_exception(self):
        """Test the check_images_of_text_no_exception function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_images_of_text_no_exception(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_reflow(self):
        """Test the check_reflow function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_reflow(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_non_text_contrast(self):
        """Test the check_non_text_contrast function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_non_text_contrast(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_text_spacing(self):
        """Test the check_text_spacing function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_text_spacing(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_content_on_hover_or_focus(self):
        """Test the check_content_on_hover_or_focus function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_content_on_hover_or_focus(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_analyze_distinguishable_accessibility(self):
        """Test the analyze_distinguishable_accessibility function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = analyze_distinguishable_accessibility(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('1.4.1_Use_of_Color', result)
            self.assertIn('1.4.2_Audio_Control', result)
            self.assertIn('1.4.3_Contrast_Minimum', result)
            self.assertIn('1.4.4_Resize_Text', result)
            self.assertIn('1.4.5_Images_of_Text', result)

    def test_generate_distinguishable_accessibility_report(self):
        """Test the generate_distinguishable_accessibility_report function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = generate_distinguishable_accessibility_report(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, str)
            self.assertIn('Distinguishable Accessibility Report', result)

    def test_check_distinguishable_level_a(self):
        """Test the check_distinguishable_level_a function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_distinguishable_level_a(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('1.4.1_Use_of_Color', result)
            self.assertIn('1.4.2_Audio_Control', result)
            self.assertIn('overall_pass', result)

    def test_check_distinguishable_level_aa(self):
        """Test the check_distinguishable_level_aa function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_distinguishable_level_aa(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('1.4.3_Contrast_Minimum', result)
            self.assertIn('1.4.4_Resize_Text', result)
            self.assertIn('1.4.5_Images_of_Text', result)
            self.assertIn('overall_pass', result)

    def test_check_distinguishable_level_aaa(self):
        """Test the check_distinguishable_level_aaa function."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_distinguishable_level_aaa(html_content=self.sample_html, url=self.url, api_key=self.api_key)
            self.assertIsInstance(result, dict)
            self.assertIn('1.4.6_Contrast_Enhanced', result)
            self.assertIn('1.4.8_Visual_Presentation', result)
            self.assertIn('1.4.9_Images_of_Text_No_Exception', result)
            self.assertIn('overall_pass', result)

    def test_distinguishable_checker_class(self):
        """Test the DistinguishableChecker class methods."""
        # Test set_content
        new_html = "<html><body><h1>New Content</h1></body></html>"
        self.checker.set_content(new_html, "http://new-example.com")
        self.assertEqual(self.checker.html_content, new_html)
        self.assertEqual(self.checker.url, "http://new-example.com")

        # Test run_all_checks
        results = self.checker.run_all_checks()
        self.assertIsInstance(results, dict)
        self.assertIn('1.4.1_Use_of_Color', results)
        self.assertIn('1.4.2_Audio_Control', results)
        self.assertIn('1.4.3_Contrast_Minimum', results)
        self.assertIn('1.4.4_Resize_Text', results)
        self.assertIn('1.4.5_Images_of_Text', results)

        # Test check_compliance_level
        level_a_results = self.checker.check_compliance_level('A')
        self.assertIsInstance(level_a_results, dict)
        self.assertIn('overall_pass', level_a_results)

    def test_error_handling(self):
        """Test error handling in various functions."""
        with patch('RoboWCAG.perceivable.distinguishable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
            
            # Test error handling in check_use_of_color
            result = check_use_of_color(html_content="")
            self.assertIsInstance(result, list)
            self.assertIn('error', result[0])

            # Test error handling in analyze_distinguishable_accessibility
            result = analyze_distinguishable_accessibility(html_content="")
            self.assertIsInstance(result, dict)
            self.assertIn('error', result)

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test with malformed HTML
        malformed_html = "<html><body><div>Unclosed div"
        checker = DistinguishableChecker(malformed_html)
        results = checker.check_use_of_color()
        self.assertIsInstance(results, list)

        # Test with empty HTML
        empty_html = ""
        checker = DistinguishableChecker(empty_html)
        results = checker.check_use_of_color()
        self.assertIsInstance(results, list)

if __name__ == '__main__':
    unittest.main() 