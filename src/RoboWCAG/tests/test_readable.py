import pytest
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
    ReadableChecker
)

@pytest.fixture
def sample_html():
    """Fixture providing sample HTML content for testing."""
    return """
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

@pytest.fixture
def url():
    """Fixture providing URL for testing."""
    return "http://example.com"

@pytest.fixture
def api_key():
    """Fixture providing API key for testing."""
    return "test_api_key"

@pytest.fixture
def checker(sample_html, url, api_key):
    """Fixture providing ReadableChecker instance."""
    return ReadableChecker(sample_html, url, api_key)

@pytest.fixture
def mock_extract_response(sample_html, url):
    """Fixture providing mock extract_and_parse response."""
    return {'status': 'success', 'html': sample_html, 'url': url}

def test_check_language_of_page(checker, mock_extract_response):
    """Test the check_language_of_page function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_language_of_page(html_content=checker.html_content, url=checker.url)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_language_of_parts(checker, mock_extract_response):
    """Test the check_language_of_parts function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_language_of_parts(html_content=checker.html_content, url=checker.url)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_unusual_words(checker, mock_extract_response, api_key):
    """Test the check_unusual_words function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_unusual_words(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_abbreviations(checker, mock_extract_response, api_key):
    """Test the check_abbreviations function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_abbreviations(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_reading_level(checker, mock_extract_response, api_key):
    """Test the check_reading_level function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_reading_level(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_pronunciation(checker, mock_extract_response, api_key):
    """Test the check_pronunciation function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_pronunciation(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_analyze_readable_accessibility(checker, mock_extract_response, api_key):
    """Test the analyze_readable_accessibility function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = analyze_readable_accessibility(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, dict)
        assert '3.1.1_Language_of_Page' in result
        assert '3.1.2_Language_of_Parts' in result
        assert '3.1.3_Unusual_Words' in result
        assert '3.1.4_Abbreviations' in result
        assert '3.1.5_Reading_Level' in result
        assert '3.1.6_Pronunciation' in result

def test_generate_accessibility_report(checker, mock_extract_response, api_key):
    """Test the generate_accessibility_report function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = generate_readable_accessibility_report(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, str)
        assert 'Readable Accessibility Report' in result

def test_check_readable_accessibility_level_a(checker, mock_extract_response, api_key):
    """Test the check_readable_accessibility_level_a function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_readable_accessibility_level_a(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, dict)
        assert '3.1.1_Language_of_Page' in result
        assert 'overall_pass' in result

def test_check_readable_accessibility_level_aa(checker, mock_extract_response, api_key):
    """Test the check_readable_accessibility_level_aa function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_readable_accessibility_level_aa(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, dict)
        # Level AA includes Level A criteria plus:
        assert '3.1.1_Language_of_Page' in result
        assert '3.1.2_Language_of_Parts' in result
        assert 'overall_pass' in result

def test_check_readable_accessibility_level_aaa(checker, mock_extract_response, api_key):
    """Test the check_readable_accessibility_level_aaa function."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        result = check_readable_accessibility_level_aaa(html_content=checker.html_content, url=checker.url, api_key=api_key)
        assert isinstance(result, dict)
        # Level AAA includes Level AA criteria plus:
        assert '3.1.1_Language_of_Page' in result
        assert '3.1.2_Language_of_Parts' in result
        assert '3.1.3_Unusual_Words' in result
        assert '3.1.4_Abbreviations' in result
        assert '3.1.5_Reading_Level' in result
        assert '3.1.6_Pronunciation' in result
        assert 'overall_pass' in result

def test_readable_checker_class(checker):
    """Test the ReadableChecker class methods."""
    # Test set_content
    new_html = "<html lang='en'><body><p>New content</p></body></html>"
    checker.set_content(new_html, "http://new-example.com")
    assert checker.html_content == new_html
    assert checker.url == "http://new-example.com"

    # Test run_all_checks
    results = checker.run_all_checks()
    assert isinstance(results, dict)
    assert '3.1.1_Language_of_Page' in results
    assert '3.1.2_Language_of_Parts' in results
    assert '3.1.3_Unusual_Words' in results
    assert '3.1.4_Abbreviations' in results
    assert '3.1.5_Reading_Level' in results
    assert '3.1.6_Pronunciation' in results

    # Test check_compliance_level
    level_a_results = checker.check_compliance_level('A')
    assert isinstance(level_a_results, dict)
    assert 'overall_pass' in level_a_results

def test_error_handling():
    """Test error handling in various functions."""
    with patch('RoboWCAG.understandable.readable.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
        
        # Test error handling in check_language_of_page
        result = check_language_of_page(html_content="")
        assert isinstance(result, list)
        if result:
            assert 'error' in result[0]

        # Test error handling in analyze_readable_accessibility
        result = analyze_readable_accessibility(html_content="")
        assert isinstance(result, dict)
        assert 'error' in result

def test_html_parsing():
    """Test HTML parsing functionality."""
    # Test with malformed HTML
    malformed_html = "<html><body><div>Unclosed div"
    checker = ReadableChecker(malformed_html)
    results = checker.check_language_of_page()
    assert isinstance(results, list)

    # Test with empty HTML
    empty_html = ""
    checker = ReadableChecker(empty_html)
    results = checker.check_language_of_page()
    assert isinstance(results, list) 