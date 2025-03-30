import pytest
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
    DistinguishableChecker
)

# Mock API responses
MOCK_CONTRAST_ANALYSIS_RESPONSE = {
    "has_sufficient_contrast": True,
    "reason": "The text has a contrast ratio above 4.5:1",
    "recommendation": None
}

MOCK_VISION_ANALYSIS_RESPONSE = {
    "has_issues": False,
    "reason": "No contrast issues found in the image",
    "recommendation": None
}

MOCK_API_ERROR_RESPONSE = {
    "error": "API request failed",
    "status": "error",
    "message": "Mock API error"
}

@pytest.fixture
def sample_html():
    """Fixture providing sample HTML content for testing."""
    return """
        <html>
            <head>
            <title>Test Page</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            </head>
            <body>
            <div style="color: #000000; background-color: #ffffff;">
                <h1>Good Contrast Heading</h1>
                <p>This text has good contrast.</p>
            </div>
            
            <div style="color: #cccccc; background-color: #ffffff;">
                <h2>Bad Contrast Heading</h2>
                <p>This text has poor contrast.</p>
            </div>
            
            <div class="fixed-size" style="font-size: 12px;">
                <p>This text has fixed size.</p>
            </div>
            
            <div style="font-size: 1em;">
                <p>This text has responsive size.</p>
            </div>
            
            <div class="justified-text" style="text-align: justify;">
                <p>This text is justified.</p>
            </div>
            
            <div class="good-spacing" style="line-height: 1.5;">
                <p>This text has good line spacing.</p>
            </div>
            
            <div class="bad-spacing" style="line-height: 1.2;">
                <p>This text has poor line spacing.</p>
            </div>
            
            <div class="tooltip" role="tooltip">
                <p>This is a tooltip</p>
            </div>
            
            <div class="dropdown" role="menu">
                <p>This is a dropdown menu</p>
            </div>
            
            <div class="modal" role="dialog">
                <p>This is a modal dialog</p>
            </div>
            
            <audio controls>
                <source src="test.mp3" type="audio/mpeg">
                Your browser does not support the audio element.
            </audio>
        </body>
    </html>
    """

@pytest.fixture
def url():
    """Fixture providing URL for testing."""
    return "http://example.com"

@pytest.fixture
def checker(sample_html, url):
    """Fixture providing DistinguishableChecker instance."""
    return DistinguishableChecker(sample_html, url, "mock-api-key")

# Core Functionality Tests
def test_check_use_of_color(checker):
    """Test color usage checking."""
    result = checker.check_use_of_color()
    assert isinstance(result, list)
    # Check for color-dependent elements
    color_elements = checker.soup.select('[style*="color"]')
    assert len(color_elements) > 0
    # The test should pass if there are no issues (empty list) since our sample HTML has proper color usage
    assert len(result) == 0

def test_check_audio_control(checker):
    """Test audio control checking."""
    result = checker.check_audio_control()
    assert isinstance(result, list)
    # Check for audio elements
    audio_elements = checker.soup.find_all('audio')
    assert len(audio_elements) > 0
    # The test should pass if there are no issues (empty list) since our sample HTML has proper audio controls
    assert len(result) == 0

def test_check_contrast_minimum_without_api(checker):
    """Test contrast checking without using the API."""
    result = checker.check_contrast_minimum()
    assert isinstance(result, list)
    # Check for elements with explicit colors
    color_elements = checker.soup.select('[style*="color"]')
    assert len(color_elements) > 0
    # We expect issues for elements with explicit colors that need contrast checking
    assert len(result) == 3
    # Verify the issues are properly formatted
    for issue in result:
        assert 'criterion' in issue
        assert 'criterion_name' in issue
        assert 'element_info' in issue
        assert 'issue' in issue
        assert issue['criterion'] == '1.4.3'
        assert issue['criterion_name'] == 'Contrast (Minimum)'

@pytest.mark.parametrize("api_response,expected_result", [
    (MOCK_CONTRAST_ANALYSIS_RESPONSE, True),
    (MOCK_API_ERROR_RESPONSE, False)
])
def test_contrast_minimum_with_api(checker, api_response, expected_result):
    """Test contrast checking using the mocked API."""
    with patch.object(checker, 'call_claude_api') as mock_call:
        mock_call.return_value = api_response
        result = checker._analyze_contrast_with_vision("mock-screenshot", "1.4.3", "4.5:1", "3:1")
        if expected_result:
            assert result == []
        else:
            assert isinstance(result, list)

def test_check_resize_text(checker):
    """Test text resize checking."""
    result = checker.check_resize_text()
    assert isinstance(result, list)
    # Check for fixed font sizes
    fixed_size_elements = checker.soup.select('.fixed-size')
    assert len(fixed_size_elements) > 0
    # We expect one issue for the fixed-size element
    assert len(result) == 1
    issue = result[0]
    assert issue['criterion'] == '1.4.4'
    assert issue['criterion_name'] == 'Resize Text'
    assert 'fixed pixel size' in issue['issue'].lower()

def test_check_visual_presentation(checker):
    """Test visual presentation checking."""
    result = checker.check_visual_presentation()
    assert isinstance(result, list)
    
    # Check for justified text
    justified_elements = checker.soup.select('.justified-text')
    assert len(justified_elements) > 0
    
    # We expect three issues:
    # 1. Justified text
    # 2. Poor line spacing
    # 3. No color selection mechanism
    assert len(result) == 3
    
    # Verify each expected issue is present
    issues = [issue['issue'].lower() for issue in result]
    assert any('justified' in issue for issue in issues)
    assert any('line spacing' in issue for issue in issues)
    assert any('color' in issue for issue in issues)
    
    # Verify all issues have the correct criterion
    for issue in result:
        assert issue['criterion'] == '1.4.8'
        assert issue['criterion_name'] == 'Visual Presentation'

def test_check_reflow(checker):
    """Test reflow checking."""
    result = checker.check_reflow()
    assert isinstance(result, list)
    # Check for viewport meta tag
    viewport = checker.soup.find('meta', attrs={'name': 'viewport'})
    assert viewport is not None
    # The test should pass if there are no issues (empty list) since our sample HTML has proper reflow
    assert len(result) == 0

def test_check_text_spacing(checker):
    """Test text spacing checking."""
    result = checker.check_text_spacing()
    assert isinstance(result, list)
    # Check for elements with line spacing
    spacing_elements = checker.soup.select('.good-spacing, .bad-spacing')
    assert len(spacing_elements) > 0
    # The test should pass if there are no issues (empty list) since our sample HTML has proper text spacing
    assert len(result) == 0

def test_check_content_on_hover_or_focus(checker):
    """Test content on hover or focus checking."""
    result = checker.check_content_on_hover_or_focus()
    assert isinstance(result, list)
    
    # Check for tooltip-like elements
    tooltip_elements = checker.soup.select('[role="tooltip"]')
    assert len(tooltip_elements) > 0
    
    # Verify that issues were found for each type of hover/focus content
    assert len(result) == 3  # We expect 3 issues: tooltip, dropdown, and modal
    
    # Verify the structure of each issue
    for issue in result:
        assert isinstance(issue, dict)
        assert 'criterion' in issue
        assert 'criterion_name' in issue
        assert 'element_info' in issue
        assert 'issue' in issue
        assert issue['criterion'] == '1.4.13'
        assert issue['criterion_name'] == 'Content on Hover or Focus'
    
    # Verify specific issues were found
    issues_text = [issue['issue'] for issue in result]
    assert any('tooltip' in issue.lower() for issue in issues_text)
    assert any('dropdown' in issue.lower() for issue in issues_text)
    assert any('modal' in issue.lower() for issue in issues_text)

def test_api_error_handling(checker):
    """Test handling of API errors."""
    with patch.object(checker, 'call_claude_api') as mock_call:
        mock_call.return_value = MOCK_API_ERROR_RESPONSE
        result = checker._analyze_contrast_with_vision("mock-screenshot", "1.4.3", "4.5:1", "3:1")
        assert isinstance(result, list)

def test_missing_api_key():
    """Test behavior when API key is missing."""
    checker = DistinguishableChecker("<html></html>", "http://example.com")
    result = checker._analyze_contrast_with_vision("mock-screenshot", "1.4.3", "4.5:1", "3:1")
    assert isinstance(result, list)

def test_full_analysis_with_mocked_api():
    """Test the full analysis function with mocked API calls."""
    html = "<div class='good-contrast'>Good contrast text</div>"
    
    with patch('RoboWCAG.perceivable.distinguishable.DistinguishableChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_compliance_level.return_value = {
            "1.4.1_Use_of_Color": [],
            "1.4.2_Audio_Control": [],
            "1.4.3_Contrast_Minimum": [],
            "1.4.4_Resize_Text": [],
            "1.4.5_Images_of_Text": [],
            "1.4.6_Contrast_Enhanced": [],
            "1.4.8_Visual_Presentation": [],
            "1.4.9_Images_of_Text_No_Exception": [],
            "1.4.10_Reflow": [],
            "1.4.11_Non_Text_Contrast": [],
            "1.4.12_Text_Spacing": [],
            "1.4.13_Content_on_Hover_or_Focus": [],
            "overall_pass": True
        }
        
        result = check_distinguishable_level_aa(
            html_content=html,
            url="http://example.com",
            api_key="mock-key"
        )
        
        assert isinstance(result, dict)
        assert "overall_pass" in result
        MockChecker.assert_called_once()
        instance.check_compliance_level.assert_called_once_with('AA', None)

def test_check_compliance_levels(checker):
    """Test compliance level checking."""
    # Test Level A compliance
    level_a = checker.check_compliance_level('A')
    assert isinstance(level_a, dict)
    assert '1.4.1_Use_of_Color' in level_a
    assert '1.4.2_Audio_Control' in level_a
    assert 'overall_pass' in level_a

    # Test Level AA compliance
    level_aa = checker.check_compliance_level('AA')
    assert isinstance(level_aa, dict)
    assert '1.4.3_Contrast_Minimum' in level_aa
    assert '1.4.4_Resize_Text' in level_aa
    assert 'overall_pass' in level_aa

    # Test Level AAA compliance
    level_aaa = checker.check_compliance_level('AAA')
    assert isinstance(level_aaa, dict)
    assert '1.4.6_Contrast_Enhanced' in level_aaa
    assert '1.4.8_Visual_Presentation' in level_aaa
    assert 'overall_pass' in level_aaa

# Robot Framework Keyword Tests
def test_check_distinguishable_level_a_keyword(sample_html):
    """Test the check_distinguishable_level_a Robot Framework keyword."""
    with patch('RoboWCAG.perceivable.distinguishable.DistinguishableChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_compliance_level.return_value = {
            '1.4.1_Use_of_Color': True,
            '1.4.2_Audio_Control': True,
            'overall_pass': True
        }
        
        result = check_distinguishable_level_a(
            html_content=sample_html,
            url="http://example.com",
            api_key="mock-key"
        )
        
        assert isinstance(result, dict)
        assert "overall_pass" in result
        MockChecker.assert_called_once()
        instance.check_compliance_level.assert_called_once_with('A', None)

def test_check_distinguishable_level_aa_keyword(sample_html):
    """Test the check_distinguishable_level_aa Robot Framework keyword."""
    with patch('RoboWCAG.perceivable.distinguishable.DistinguishableChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_compliance_level.return_value = {
            '1.4.1_Use_of_Color': True,
            '1.4.2_Audio_Control': True,
            '1.4.3_Contrast_Minimum': True,
            '1.4.4_Resize_Text': True,
            '1.4.5_Images_of_Text': True,
            '1.4.10_Reflow': True,
            '1.4.11_Non_Text_Contrast': True,
            '1.4.12_Text_Spacing': True,
            '1.4.13_Content_on_Hover_or_Focus': True,
            'overall_pass': True
        }
        
        result = check_distinguishable_level_aa(
            html_content=sample_html,
            url="http://example.com",
            api_key="mock-key"
        )
        
        assert isinstance(result, dict)
        assert "overall_pass" in result
        MockChecker.assert_called_once()
        instance.check_compliance_level.assert_called_once_with('AA', None)

def test_check_distinguishable_level_aaa_keyword(sample_html):
    """Test the check_distinguishable_level_aaa Robot Framework keyword."""
    with patch('RoboWCAG.perceivable.distinguishable.DistinguishableChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_compliance_level.return_value = {
            '1.4.1_Use_of_Color': True,
            '1.4.2_Audio_Control': True,
            '1.4.3_Contrast_Minimum': True,
            '1.4.4_Resize_Text': True,
            '1.4.5_Images_of_Text': True,
            '1.4.6_Contrast_Enhanced': True,
            '1.4.8_Visual_Presentation': True,
            '1.4.9_Images_of_Text_No_Exception': True,
            '1.4.10_Reflow': True,
            '1.4.11_Non_Text_Contrast': True,
            '1.4.12_Text_Spacing': True,
            '1.4.13_Content_on_Hover_or_Focus': True,
            'overall_pass': True
        }
        
        result = check_distinguishable_level_aaa(
            html_content=sample_html,
            url="http://example.com",
            api_key="mock-key"
        )
        
        assert isinstance(result, dict)
        assert "overall_pass" in result
        MockChecker.assert_called_once()
        instance.check_compliance_level.assert_called_once_with('AAA', None) 