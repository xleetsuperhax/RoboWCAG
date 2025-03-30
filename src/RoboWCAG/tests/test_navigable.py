import pytest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.operable.navigable import (
    check_bypass_blocks,
    check_page_titled,
    check_link_purpose_in_context,
    check_multiple_ways,
    check_headings_and_labels,
    check_focus_visible,
    check_location,
    check_link_purpose_link_only,
    check_section_headings,
    analyze_navigable_accessibility,
    check_navigable_accessibility_level_a,
    check_navigable_accessibility_level_aa,
    check_navigable_accessibility_level_aaa,
    NavigableChecker
)

@pytest.fixture
def sample_html():
    """Fixture providing sample HTML content for testing."""
    return """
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

@pytest.fixture
def url():
    """Fixture providing URL for testing."""
    return "http://example.com"

@pytest.fixture
def checker(sample_html, url):
    """Fixture providing NavigableChecker instance."""
    return NavigableChecker(sample_html, url)

def test_check_bypass_blocks(sample_html, url):
    """Test the check_bypass_blocks function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_bypass_blocks(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_page_titled(sample_html, url):
    """Test the check_page_titled function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_page_titled(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_link_purpose_in_context(sample_html, url):
    """Test the check_link_purpose_in_context function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_link_purpose_in_context(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_multiple_ways(sample_html, url):
    """Test the check_multiple_ways function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_multiple_ways(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_headings_and_labels(sample_html, url):
    """Test the check_headings_and_labels function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_headings_and_labels(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_focus_visible(sample_html, url):
    """Test the check_focus_visible function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_focus_visible(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_location(sample_html, url):
    """Test the check_location function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_location(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_link_purpose_link_only(sample_html, url):
    """Test the check_link_purpose_link_only function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_link_purpose_link_only(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_section_headings(sample_html, url):
    """Test the check_section_headings function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_section_headings(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_analyze_navigable_accessibility(sample_html, url):
    """Test the analyze_navigable_accessibility function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = analyze_navigable_accessibility(html_content=sample_html, url=url)
        assert isinstance(result, dict)
        assert '2.4.1_Bypass_Blocks' in result
        assert '2.4.2_Page_Titled' in result
        assert '2.4.4_Link_Purpose_In_Context' in result
        assert '2.4.5_Multiple_Ways' in result
        assert '2.4.6_Headings_and_Labels' in result
        assert '2.4.7_Focus_Visible' in result
        assert '2.4.8_Location' in result
        assert '2.4.9_Link_Purpose_Link_Only' in result
        assert '2.4.10_Section_Headings' in result

def test_check_navigable_accessibility_level_a(sample_html, url):
    """Test the check_navigable_accessibility_level_a function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_navigable_accessibility_level_a(html_content=sample_html, url=url)
        assert isinstance(result, dict)
        assert '2.4.1_Bypass_Blocks' in result
        assert '2.4.2_Page_Titled' in result
        assert '2.4.4_Link_Purpose_In_Context' in result
        assert 'overall_pass' in result

def test_check_navigable_accessibility_level_aa(sample_html, url):
    """Test the check_navigable_accessibility_level_aa function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_navigable_accessibility_level_aa(html_content=sample_html, url=url)
        assert isinstance(result, dict)
        assert '2.4.5_Multiple_Ways' in result
        assert '2.4.6_Headings_and_Labels' in result
        assert '2.4.7_Focus_Visible' in result
        assert 'overall_pass' in result

def test_check_navigable_accessibility_level_aaa(sample_html, url):
    """Test the check_navigable_accessibility_level_aaa function."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_navigable_accessibility_level_aaa(html_content=sample_html, url=url)
        assert isinstance(result, dict)
        assert '2.4.8_Location' in result
        assert '2.4.9_Link_Purpose_Link_Only' in result
        assert '2.4.10_Section_Headings' in result
        assert 'overall_pass' in result

def test_navigable_checker_class(checker):
    """Test the NavigableChecker class methods."""
    # Test set_content
    new_html = "<html><body><h1>New Content</h1></body></html>"
    checker.set_content(new_html, "http://new-example.com")
    assert checker.html_content == new_html
    assert checker.url == "http://new-example.com"

    # Test run_all_checks
    results = checker.run_all_checks()
    assert isinstance(results, dict)
    assert '2.4.1_Bypass_Blocks' in results
    assert '2.4.2_Page_Titled' in results
    assert '2.4.4_Link_Purpose_In_Context' in results
    assert '2.4.5_Multiple_Ways' in results
    assert '2.4.6_Headings_and_Labels' in results
    assert '2.4.7_Focus_Visible' in results
    assert '2.4.8_Location' in results
    assert '2.4.9_Link_Purpose_Link_Only' in results
    assert '2.4.10_Section_Headings' in results

    # Test check_compliance_level
    level_a_results = checker.check_compliance_level('A')
    assert isinstance(level_a_results, dict)
    assert 'overall_pass' in level_a_results

def test_error_handling():
    """Test error handling in various functions."""
    with patch('RoboWCAG.operable.navigable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
        
        # Test error handling in check_bypass_blocks
        result = check_bypass_blocks(html_content="")
        assert isinstance(result, list)
        assert 'error' in result[0]

        # Test error handling in analyze_navigable_accessibility
        result = analyze_navigable_accessibility(html_content="")
        assert isinstance(result, dict)
        assert 'error' in result

def test_html_parsing():
    """Test HTML parsing functionality."""
    # Test with malformed HTML
    malformed_html = "<html><body><div>Unclosed div"
    checker = NavigableChecker(malformed_html)
    results = checker.check_bypass_blocks()
    assert isinstance(results, list)

    # Test with empty HTML
    empty_html = ""
    checker = NavigableChecker(empty_html)
    results = checker.check_bypass_blocks()
    assert isinstance(results, list) 