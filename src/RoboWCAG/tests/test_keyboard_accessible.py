import pytest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.operable.keyboard_accessible import (
    check_keyboard_operable,
    check_no_keyboard_trap,
    check_keyboard_no_exception,
    check_character_key_shortcuts,
    analyze_keyboard_accessibility,
    check_keyboard_accessibility_level_a,
    check_keyboard_accessibility_level_aa,
    check_keyboard_accessibility_level_aaa,
    KeyboardAccessibilityChecker
)

@pytest.fixture
def sample_html():
    """Fixture providing sample HTML content for testing."""
    return """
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

@pytest.fixture
def url():
    """Fixture providing URL for testing."""
    return "http://example.com"

@pytest.fixture
def checker(sample_html, url):
    """Fixture providing KeyboardAccessibilityChecker instance."""
    return KeyboardAccessibilityChecker(sample_html, url)

def test_check_keyboard_operable(sample_html, url):
    """Test the check_keyboard_operable function."""
    with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_keyboard_operable(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_no_keyboard_trap(sample_html, url):
    """Test the check_no_keyboard_trap function."""
    with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_no_keyboard_trap(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_keyboard_no_exception(sample_html, url):
    """Test the check_keyboard_no_exception function."""
    with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_keyboard_no_exception(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_check_character_key_shortcuts(sample_html, url):
    """Test the check_character_key_shortcuts function."""
    with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_character_key_shortcuts(html_content=sample_html, url=url)
        assert isinstance(result, list)
        assert 'error' not in (result[0] if result else {})

def test_analyze_keyboard_accessibility(sample_html, url):
    """Test the analyze_keyboard_accessibility function."""
    with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = analyze_keyboard_accessibility(html_content=sample_html, url=url)
        assert isinstance(result, dict)
        assert '2.1.1_Keyboard' in result
        assert '2.1.2_No_Keyboard_Trap' in result
        assert '2.1.3_Keyboard_No_Exception' in result
        assert '2.1.4_Character_Key_Shortcuts' in result

def test_check_keyboard_accessibility_level_a(sample_html, url):
    """Test the check_keyboard_accessibility_level_a function."""
    with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': sample_html, 'url': url}
        
        result = check_keyboard_accessibility_level_a(html_content=sample_html, url=url)
        assert isinstance(result, dict)
        assert '2.1.1_Keyboard' in result
        assert '2.1.2_No_Keyboard_Trap' in result
        assert '2.1.4_Character_Key_Shortcuts' in result
        assert 'overall_pass' in result

def test_keyboard_accessibility_checker_class(checker):
    """Test the KeyboardAccessibilityChecker class methods."""
    # Test set_content
    new_html = "<html><body><button>New button</button></body></html>"
    checker.set_content(new_html, "http://new-example.com")
    assert checker.html_content == new_html
    assert checker.url == "http://new-example.com"

    # Test run_all_checks
    results = checker.run_all_checks()
    assert isinstance(results, dict)
    assert '2.1.1_Keyboard' in results
    assert '2.1.2_No_Keyboard_Trap' in results
    assert '2.1.3_Keyboard_No_Exception' in results
    assert '2.1.4_Character_Key_Shortcuts' in results

    # Test check_compliance_level
    level_a_results = checker.check_compliance_level('A')
    assert isinstance(level_a_results, dict)
    assert 'overall_pass' in level_a_results

def test_error_handling():
    """Test error handling in various functions."""
    with patch('RoboWCAG.operable.keyboard_accessible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
        
        # Test error handling in check_keyboard_operable
        result = check_keyboard_operable(html_content="")
        assert isinstance(result, list)
        assert 'error' in result[0]

        # Test error handling in analyze_keyboard_accessibility
        result = analyze_keyboard_accessibility(html_content="")
        assert isinstance(result, dict)
        assert 'error' in result

def test_html_parsing():
    """Test HTML parsing functionality."""
    # Test with malformed HTML
    malformed_html = "<html><body><div>Unclosed div"
    checker = KeyboardAccessibilityChecker(malformed_html)
    results = checker.check_keyboard_operable()
    assert isinstance(results, list)

    # Test with empty HTML
    empty_html = ""
    checker = KeyboardAccessibilityChecker(empty_html)
    results = checker.check_keyboard_operable()
    assert isinstance(results, list) 