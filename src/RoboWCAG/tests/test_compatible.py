import pytest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.robust.compatible import (
    check_parsing,
    check_name_role_value,
    check_status_messages,
    check_compatibility_level_a,
    check_compatibility_level_aa,
    CompatibilityChecker
)

@pytest.fixture
def valid_html():
    """Fixture providing valid HTML content for testing."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Page</title>
    </head>
    <body>
        <div id="unique1">Content 1</div>
        <div id="unique2">Content 2</div>
        <form>
            <label for="name">Name:</label>
            <input type="text" id="name" name="name">
        </form>
        <button aria-label="Submit">Submit</button>
        <div role="status" aria-live="polite">Operation completed</div>
    </body>
    </html>
    """

@pytest.fixture
def url():
    """Fixture providing URL for testing."""
    return "http://example.com"

@pytest.fixture
def checker(valid_html, url):
    """Fixture providing CompatibilityChecker instance."""
    return CompatibilityChecker(valid_html, url)

def test_check_parsing(valid_html, url):
    """Test the check_parsing function."""
    with patch('RoboWCAG.robust.compatible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': valid_html, 'url': url}
        
        result = check_parsing(html_content=valid_html, url=url)
        assert isinstance(result, list)
        assert len(result) == 0, "Valid HTML should not have parsing issues"

        # Test duplicate IDs
        html_with_duplicate_ids = """
        <html><body>
            <div id="same">First</div>
            <div id="same">Second</div>
        </body></html>
        """
        result = check_parsing(html_content=html_with_duplicate_ids, url=url)
        assert any('Duplicate ID' in i['issue'] for i in result)

        # Test duplicate attributes
        html_with_duplicate_attrs = """
        <html><body>
            <div class="test" class="test2">Content</div>
        </body></html>
        """
        result = check_parsing(html_content=html_with_duplicate_attrs, url=url)
        assert any('duplicate attributes' in i['issue'].lower() for i in result)

def test_check_name_role_value(valid_html, url):
    """Test the check_name_role_value function."""
    with patch('RoboWCAG.robust.compatible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': valid_html, 'url': url}
        
        result = check_name_role_value(html_content=valid_html, url=url)
        assert isinstance(result, list)
        assert len(result) == 0, "Valid HTML should not have name/role/value issues"

        # Test missing names
        html_without_names = """
        <html><body>
            <button></button>
            <input type="text">
            <div role="button"></div>
        </body></html>
        """
        result = check_name_role_value(html_content=html_without_names, url=url)
        assert any('no accessible name' in i['issue'].lower() for i in result)

        # Test invalid roles
        html_with_invalid_role = """
        <html><body>
            <div role="invalid-role">Content</div>
        </body></html>
        """
        result = check_name_role_value(html_content=html_with_invalid_role, url=url)
        assert any('Invalid ARIA role' in i['issue'] for i in result)

def test_check_status_messages(valid_html, url):
    """Test the check_status_messages function."""
    with patch('RoboWCAG.robust.compatible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': valid_html, 'url': url}
        
        result = check_status_messages(html_content=valid_html, url=url)
        assert isinstance(result, list)
        assert len(result) == 0, "Valid HTML should not have status message issues"

        # Test missing attributes
        html_without_attributes = """
        <html><body>
            <div>Operation completed</div>
            <div>Error occurred</div>
        </body></html>
        """
        result = check_status_messages(html_content=html_without_attributes, url=url)
        assert any('without appropriate ARIA role' in i['issue'] for i in result)

def test_check_compatibility_level_a(valid_html, url):
    """Test the check_compatibility_level_a function."""
    with patch('RoboWCAG.robust.compatible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': valid_html, 'url': url}
        
        result = check_compatibility_level_a(html_content=valid_html, url=url)
        assert isinstance(result, dict)
        assert '4.1.1_Parsing' in result
        assert '4.1.2_Name_Role_Value' in result
        assert 'overall_pass' in result

def test_check_compatibility_level_aa(valid_html, url):
    """Test the check_compatibility_level_aa function."""
    with patch('RoboWCAG.robust.compatible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'success', 'html': valid_html, 'url': url}
        
        result = check_compatibility_level_aa(html_content=valid_html, url=url)
        assert isinstance(result, dict)
        assert '4.1.3_Status_Messages' in result
        assert 'overall_pass' in result

def test_compatibility_checker_class(checker):
    """Test the CompatibilityChecker class methods."""
    # Test set_content
    new_html = "<html><body><div id='unique'>Content</div></body></html>"
    checker.set_content(new_html, "http://new-example.com")
    assert checker.html_content == new_html
    assert checker.url == "http://new-example.com"

    # Test run_all_checks
    results = checker.run_all_checks()
    assert isinstance(results, dict)
    assert '4.1.1_Parsing' in results
    assert '4.1.2_Name_Role_Value' in results
    assert '4.1.3_Status_Messages' in results

    # Test check_compliance_level
    level_a_results = checker.check_compliance_level('A')
    assert isinstance(level_a_results, dict)
    assert 'overall_pass' in level_a_results

def test_error_handling():
    """Test error handling in various functions."""
    with patch('RoboWCAG.robust.compatible.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
        
        # Test error handling in check_parsing
        result = check_parsing(html_content="")
        assert isinstance(result, list)
        assert 'error' in result[0]

        # Test error handling in check_compatibility_level_a
        result = check_compatibility_level_a(html_content="")
        assert isinstance(result, dict)
        assert 'error' in result

def test_html_parsing():
    """Test HTML parsing functionality."""
    # Test with malformed HTML
    malformed_html = "<html><body><div>Unclosed div"
    checker = CompatibilityChecker(malformed_html)
    results = checker.check_parsing()
    assert isinstance(results, list)

    # Test with empty HTML
    empty_html = ""
    checker = CompatibilityChecker(empty_html)
    results = checker.check_parsing()
    assert isinstance(results, list) 