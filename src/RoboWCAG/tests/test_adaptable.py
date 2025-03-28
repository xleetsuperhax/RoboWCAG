import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.perceivable.adaptable import (
    check_info_and_relationships,
    check_meaningful_sequence,
    check_sensory_characteristics,
    check_orientation,
    check_identify_input_purpose,
    check_identify_purpose,
    analyze_adaptable_accessibility,
    generate_adaptable_accessibility_report,
    check_adaptable_accessibility_level_a,
    check_adaptable_accessibility_level_aa,
    check_adaptable_accessibility_level_aaa,
    generate_adaptable_accessibility_compliance_report,
    AdaptableChecker
)

class TestAdaptable(unittest.TestCase):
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
                    <form>
                        <label for="name">Name:</label>
                        <input type="text" id="name" name="name" autocomplete="name">
                        <label for="email">Email:</label>
                        <input type="email" id="email" name="email" autocomplete="email">
                        <button type="submit">Submit</button>
                    </form>
                    <table>
                        <thead>
                            <tr>
                                <th>Header 1</th>
                                <th>Header 2</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Data 1</td>
                                <td>Data 2</td>
                            </tr>
                        </tbody>
                    </table>
                </main>
                <footer>
                    <p>Footer content</p>
                </footer>
            </body>
        </html>
        """
        self.url = "http://example.com"
        self.checker = AdaptableChecker(self.sample_html, self.url)

    def test_check_info_and_relationships(self):
        """Test the check_info_and_relationships function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_info_and_relationships(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_meaningful_sequence(self):
        """Test the check_meaningful_sequence function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_meaningful_sequence(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_sensory_characteristics(self):
        """Test the check_sensory_characteristics function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_sensory_characteristics(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_orientation(self):
        """Test the check_orientation function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_orientation(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_identify_input_purpose(self):
        """Test the check_identify_input_purpose function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_identify_input_purpose(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_check_identify_purpose(self):
        """Test the check_identify_purpose function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_identify_purpose(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, list)
            self.assertNotIn('error', result[0] if result else {})

    def test_analyze_adaptable_accessibility(self):
        """Test the analyze_adaptable_accessibility function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = analyze_adaptable_accessibility(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('1.3.1_Info_and_Relationships', result)
            self.assertIn('1.3.2_Meaningful_Sequence', result)
            self.assertIn('1.3.3_Sensory_Characteristics', result)
            self.assertIn('1.3.4_Orientation', result)
            self.assertIn('1.3.5_Identify_Input_Purpose', result)
            self.assertIn('1.3.6_Identify_Purpose', result)

    def test_generate_adaptable_accessibility_report(self):
        """Test the generate_adaptable_accessibility_report function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = generate_adaptable_accessibility_report(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, str)
            self.assertIn('Adaptable Accessibility Report', result)

    def test_check_adaptable_accessibility_level_a(self):
        """Test the check_adaptable_accessibility_level_a function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_adaptable_accessibility_level_a(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('1.3.1_Info_and_Relationships', result)
            self.assertIn('1.3.2_Meaningful_Sequence', result)
            self.assertIn('1.3.3_Sensory_Characteristics', result)
            self.assertIn('overall_pass', result)

    def test_check_adaptable_accessibility_level_aa(self):
        """Test the check_adaptable_accessibility_level_aa function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_adaptable_accessibility_level_aa(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('1.3.4_Orientation', result)
            self.assertIn('1.3.5_Identify_Input_Purpose', result)
            self.assertIn('overall_pass', result)

    def test_check_adaptable_accessibility_level_aaa(self):
        """Test the check_adaptable_accessibility_level_aaa function."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'success', 'html': self.sample_html, 'url': self.url}
            
            result = check_adaptable_accessibility_level_aaa(html_content=self.sample_html, url=self.url)
            self.assertIsInstance(result, dict)
            self.assertIn('1.3.6_Identify_Purpose', result)
            self.assertIn('overall_pass', result)

    def test_adaptable_checker_class(self):
        """Test the AdaptableChecker class methods."""
        # Test set_content
        new_html = "<html><body><h1>New Content</h1></body></html>"
        self.checker.set_content(new_html, "http://new-example.com")
        self.assertEqual(self.checker.html_content, new_html)
        self.assertEqual(self.checker.url, "http://new-example.com")

        # Test run_all_checks
        results = self.checker.run_all_checks()
        self.assertIsInstance(results, dict)
        self.assertIn('1.3.1_Info_and_Relationships', results)
        self.assertIn('1.3.2_Meaningful_Sequence', results)
        self.assertIn('1.3.3_Sensory_Characteristics', results)
        self.assertIn('1.3.4_Orientation', results)
        self.assertIn('1.3.5_Identify_Input_Purpose', results)
        self.assertIn('1.3.6_Identify_Purpose', results)

        # Test check_compliance_level
        level_a_results = self.checker.check_compliance_level('A')
        self.assertIsInstance(level_a_results, dict)
        self.assertIn('overall_pass', level_a_results)

    def test_error_handling(self):
        """Test error handling in various functions."""
        with patch('RoboWCAG.perceivable.adaptable.extract_and_parse') as mock_extract:
            mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
            
            # Test error handling in check_info_and_relationships
            result = check_info_and_relationships(html_content="")
            self.assertIsInstance(result, list)
            self.assertIn('error', result[0])

            # Test error handling in analyze_adaptable_accessibility
            result = analyze_adaptable_accessibility(html_content="")
            self.assertIsInstance(result, dict)
            self.assertIn('error', result)

    def test_html_parsing(self):
        """Test HTML parsing functionality."""
        # Test with malformed HTML
        malformed_html = "<html><body><div>Unclosed div"
        checker = AdaptableChecker(malformed_html)
        results = checker.check_info_and_relationships()
        self.assertIsInstance(results, list)

        # Test with empty HTML
        empty_html = ""
        checker = AdaptableChecker(empty_html)
        results = checker.check_info_and_relationships()
        self.assertIsInstance(results, list)

if __name__ == '__main__':
    unittest.main() 