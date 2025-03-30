import pytest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.perceivable.text_alternatives import (
    check_non_text_content,
    analyze_text_alternatives,
    generate_text_alternatives_report,
    check_text_alternatives_level_a,
    check_text_alternatives_level_aa,
    check_text_alternatives_level_aaa,
    check_image_alt_text,
    check_multimedia_alternatives,
    check_iframe_alternatives,
    check_captcha_alternatives,
    TextAlternativesChecker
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
    """Fixture providing TextAlternativesChecker instance."""
    return TextAlternativesChecker(sample_html, url, api_key)

@pytest.fixture
def mock_validate_response():
    """Fixture providing mock validate_alt_text response."""
    return {'is_filename': False, 'is_placeholder': False}

@pytest.fixture
def mock_extract_response(sample_html, url):
    """Fixture providing mock extract_and_parse response."""
    return {'status': 'success', 'html': sample_html, 'url': url}

def test_check_non_text_content(checker, mock_extract_response, mock_validate_response):
    """Test the check_non_text_content function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
         patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
        mock_extract.return_value = mock_extract_response
        mock_validate.return_value = mock_validate_response
        
        result = check_non_text_content(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_image_alt_text(checker, mock_extract_response, mock_validate_response):
    """Test the check_image_alt_text function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
         patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
        mock_extract.return_value = mock_extract_response
        mock_validate.return_value = mock_validate_response
        
        result = check_image_alt_text(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_multimedia_alternatives(checker, mock_extract_response):
    """Test the check_multimedia_alternatives function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        
        result = check_multimedia_alternatives(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_iframe_alternatives(checker, mock_extract_response):
    """Test the check_iframe_alternatives function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        
        result = check_iframe_alternatives(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_check_captcha_alternatives(checker, mock_extract_response):
    """Test the check_captcha_alternatives function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
        mock_extract.return_value = mock_extract_response
        
        result = check_captcha_alternatives(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, list)
        if result:
            assert 'error' not in result[0]

def test_analyze_text_alternatives(checker, mock_extract_response, mock_validate_response):
    """Test the analyze_text_alternatives function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
         patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
        mock_extract.return_value = mock_extract_response
        mock_validate.return_value = mock_validate_response
        
        result = analyze_text_alternatives(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, dict)
        assert '1.1.1_Non_Text_Content' in result
        assert isinstance(result['1.1.1_Non_Text_Content'], list)
        
        # Verify that the list contains issues for different types of content
        issues = result['1.1.1_Non_Text_Content']
        has_image_issue = any('Image missing alt attribute' in issue['issue'] for issue in issues)
        has_multimedia_issue = any('Audio element without apparent transcript' in issue['issue'] for issue in issues)
        has_iframe_issue = any('Iframe missing title attribute' in issue['issue'] for issue in issues)
        has_captcha_issue = any('CAPTCHA found without apparent alternative methods' in issue['issue'] for issue in issues)
        
        assert has_image_issue, "No image-related issues found"
        assert has_multimedia_issue, "No multimedia-related issues found"
        assert has_iframe_issue, "No iframe-related issues found"
        assert has_captcha_issue, "No CAPTCHA-related issues found"

def test_generate_text_alternatives_report(checker, mock_extract_response, mock_validate_response):
    """Test the generate_text_alternatives_report function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
         patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
        mock_extract.return_value = mock_extract_response
        mock_validate.return_value = mock_validate_response
        
        result = generate_text_alternatives_report(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, str)
        assert 'Text Alternatives Accessibility Report' in result

def test_check_text_alternatives_level_a(checker, mock_extract_response, mock_validate_response):
    """Test the check_text_alternatives_level_a function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
         patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
        mock_extract.return_value = mock_extract_response
        mock_validate.return_value = mock_validate_response
        
        result = check_text_alternatives_level_a(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, dict)
        assert '1.1.1_Non_Text_Content' in result
        assert 'overall_pass' in result

def test_check_text_alternatives_level_aa(checker, mock_extract_response, mock_validate_response):
    """Test the check_text_alternatives_level_aa function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
         patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
        mock_extract.return_value = mock_extract_response
        mock_validate.return_value = mock_validate_response
        
        result = check_text_alternatives_level_aa(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, dict)
        assert 'overall_pass' in result

def test_check_text_alternatives_level_aaa(checker, mock_extract_response, mock_validate_response):
    """Test the check_text_alternatives_level_aaa function."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract, \
         patch('RoboWCAG.perceivable.text_alternatives.validate_alt_text') as mock_validate:
        mock_extract.return_value = mock_extract_response
        mock_validate.return_value = mock_validate_response
        
        result = check_text_alternatives_level_aaa(html_content=checker.html_content, url=checker.url, api_key=checker.api_key)
        assert isinstance(result, dict)
        assert 'overall_pass' in result

def test_text_alternatives_checker_class(checker):
    """Test the TextAlternativesChecker class methods."""
    # Test set_content
    new_html = "<html><body><h1>New Content</h1></body></html>"
    checker.set_content(new_html, "http://new-example.com")
    assert checker.html_content == new_html
    assert checker.url == "http://new-example.com"

    # Test run_all_checks
    results = checker.run_all_checks()
    assert isinstance(results, dict)
    assert '1.1.1_Non_Text_Content' in results
    assert isinstance(results['1.1.1_Non_Text_Content'], list)

    # Test check_compliance_level
    level_a_results = checker.check_compliance_level('A')
    assert isinstance(level_a_results, dict)
    assert 'overall_pass' in level_a_results

def test_error_handling():
    """Test error handling in various functions."""
    with patch('RoboWCAG.perceivable.text_alternatives.extract_and_parse') as mock_extract:
        mock_extract.return_value = {'status': 'error', 'message': 'Test error'}
        
        # Test error handling in check_non_text_content
        result = check_non_text_content(html_content="")
        assert isinstance(result, list)
        if result:
            assert 'error' in result[0]

        # Test error handling in analyze_text_alternatives
        result = analyze_text_alternatives(html_content="")
        assert isinstance(result, dict)
        assert 'error' in result

def test_html_parsing():
    """Test HTML parsing functionality."""
    # Test with malformed HTML
    malformed_html = "<html><body><div>Unclosed div"
    checker = TextAlternativesChecker(malformed_html)
    results = checker.check_non_text_content()
    assert isinstance(results, list)

    # Test with empty HTML
    empty_html = ""
    checker = TextAlternativesChecker(empty_html)
    results = checker.check_non_text_content()
    assert isinstance(results, list) 