import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.operable.navigable import (
    check_bypass_blocks,
    check_page_titled,
    check_focus_order,
    check_link_purpose_in_context,
    check_multiple_ways,
    check_headings_and_labels,
    check_focus_visible,
    check_location,
    check_link_purpose_link_only,
    check_section_headings,
    analyze_navigable_accessibility,
    generate_navigable_accessibility_report,
    check_navigable_accessibility_level_a,
    check_navigable_accessibility_level_aa,
    check_navigable_accessibility_level_aaa,
    generate_navigable_accessibility_compliance_report,
    NavigableChecker
)

class TestNavigable(unittest.TestCase):
    def setUp(self):
        """Set up test cases with sample HTML content."""
        self.sample_html = """
        <html>
            <head>
                <title>Sample Page Title</title>
            </head>
            <body>
                <a href="#main-content" class="skip-link">Skip to main content</a>
                <header>
                    <nav>
                        <a href="#">Home</a>
                        <a href="#">About</a>
                        <a href="#">Contact</a>
                    </nav>
                </header>
                <main id="main-content">
                    <h1>Main Heading</h1>
                    <h2>Subheading</h2>
                    <p>This is a paragraph with a <a href="#">clear link purpose</a>.</p>
                    <form>
                        <label for="name">Name:</label>
                        <input type="text" id="name" name="name">
                        <button type="submit">Submit</button>
                    </form>
                </main>
                <footer>
                    <p>Footer content</p>
                </footer>
            </body>
        </html>
        """
        self.url = "http://example.com"
        self.checker = NavigableChecker(self.sample_html, self.url)

    def test_check_bypass_blocks(self):
        """Test the check_bypass_blocks function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_bypass_blocks(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_page_titled(self):
        """Test the check_page_titled function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_page_titled(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_focus_order(self):
        """Test the check_focus_order function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_focus_order(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_link_purpose_in_context(self):
        """Test the check_link_purpose_in_context function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_link_purpose_in_context(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_multiple_ways(self):
        """Test the check_multiple_ways function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_multiple_ways(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_headings_and_labels(self):
        """Test the check_headings_and_labels function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_headings_and_labels(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_focus_visible(self):
        """Test the check_focus_visible function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_focus_visible(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_location(self):
        """Test the check_location function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_location(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_link_purpose_link_only(self):
        """Test the check_link_purpose_link_only function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_link_purpose_link_only(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_section_headings(self):
        """Test the check_section_headings function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_section_headings(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_analyze_navigable_accessibility(self):
        """Test the analyze_navigable_accessibility function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = analyze_navigable_accessibility(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('2.4.1_Bypass_Blocks', result)
            self.assertIn('2.4.2_Page_Titled', result)
            self.assertIn('2.4.3_Focus_Order', result)
            self.assertIn('2.4.4_Link_Purpose_In_Context', result)
            self.assertIn('2.4.5_Multiple_Ways', result)
            self.assertIn('2.4.6_Headings_and_Labels', result)
            self.assertIn('2.4.7_Focus_Visible', result)
            self.assertIn('2.4.8_Location', result)
            self.assertIn('2.4.9_Link_Purpose_Link_Only', result)
            self.assertIn('2.4.10_Section_Headings', result)

    def test_generate_navigable_accessibility_report(self):
        """Test the generate_navigable_accessibility_report function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = generate_navigable_accessibility_report(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, str)
            self.assertIn('Navigable Accessibility Report', result)

    def test_check_navigable_accessibility_level_a(self):
        """Test the check_navigable_accessibility_level_a function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_navigable_accessibility_level_a(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('2.4.1_Bypass_Blocks', result)
            self.assertIn('2.4.2_Page_Titled', result)
            self.assertIn('2.4.3_Focus_Order', result)
            self.assertIn('2.4.4_Link_Purpose_In_Context', result)
            self.assertIn('overall_pass', result)

    def test_check_navigable_accessibility_level_aa(self):
        """Test the check_navigable_accessibility_level_aa function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_navigable_accessibility_level_aa(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('2.4.5_Multiple_Ways', result)
            self.assertIn('2.4.6_Headings_and_Labels', result)
            self.assertIn('2.4.7_Focus_Visible', result)
            self.assertIn('overall_pass', result)

    def test_check_navigable_accessibility_level_aaa(self):
        """Test the check_navigable_accessibility_level_aaa function."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_navigable_accessibility_level_aaa(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('2.4.8_Location', result)
            self.assertIn('2.4.9_Link_Purpose_Link_Only', result)
            self.assertIn('2.4.10_Section_Headings', result)
            self.assertIn('overall_pass', result)

    def test_navigable_checker_class(self):
        """Test the NavigableChecker class methods."""
        # Test set_content
        new_html = "<html><body><h1>New Content</h1></body></html>"
        self.checker.set_content(new_html, "http://new-example.com")
        self.assertEqual(self.checker.html_content, new_html)
        self.assertEqual(self.checker.url, "http://new-example.com")

        # Test run_all_checks
        results = self.checker.run_all_checks()
        self.assertIsInstance(results, dict)
        self.assertIn('2.4.1_Bypass_Blocks', results)
        self.assertIn('2.4.2_Page_Titled', results)
        self.assertIn('2.4.3_Focus_Order', results)
        self.assertIn('2.4.4_Link_Purpose_In_Context', results)
        self.assertIn('2.4.5_Multiple_Ways', results)
        self.assertIn('2.4.6_Headings_and_Labels', results)
        self.assertIn('2.4.7_Focus_Visible', results)
        self.assertIn('2.4.8_Location', results)
        self.assertIn('2.4.9_Link_Purpose_Link_Only', results)
        self.assertIn('2.4.10_Section_Headings', results)

        # Test check_compliance_level
        level_a_results = self.checker.check_compliance_level('A')
        self.assertIsInstance(level_a_results, dict)
        self.assertIn('overall_pass', level_a_results)

    def test_error_handling(self):
        """Test error handling in various functions."""
        with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
            
            # Test error handling in check_bypass_blocks
            result = check_bypass_blocks(html_content="")
            self.assertIsInstance(result, list)
            self.assertIn('error', result[0])

            # Test error handling in analyze_navigable_accessibility
            result = analyze_navigable_accessibility(html_content="")
            self.assertIsInstance(result, dict)
            self.assertIn('error', result)

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test with malformed HTML
        malformed_html = "<html><body><div>Unclosed div"
        checker = NavigableChecker(malformed_html)
        results = checker.check_bypass_blocks()
        self.assertIsInstance(results, list)

        # Test with empty HTML
        empty_html = ""
        checker = NavigableChecker(empty_html)
        results = checker.check_bypass_blocks()
        self.assertIsInstance(results, list)

if __name__ == '__main__':
    unittest.main() 