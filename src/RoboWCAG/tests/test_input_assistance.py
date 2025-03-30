import pytest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from RoboWCAG.understandable.input_assistance import (
    InputAssistanceChecker,
    analyze_input_assistance_accessibility,
    check_error_identification,
    check_labels_or_instructions,
    check_error_suggestion,
    check_error_prevention_legal,
    check_help,
    check_error_prevention_all
)

# Mock API responses based on actual implementation
MOCK_ERROR_ANALYSIS_RESPONSE = {
    "is_descriptive": True,
    "reason": "The error message clearly identifies the issue and provides specific guidance",
    "recommendation": None
}

MOCK_ERROR_SUGGESTION_RESPONSE = {
    "has_suggestion": True,
    "reason": "The error message includes specific steps to correct the input",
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
        <head><title>Test Form</title></head>
            <body>
                <form id="test-form">
                    <div class="form-group">
                        <label for="name">Name:</label>
                        <input type="text" id="name" name="name" required>
                        <div class="error-message" id="name-error">Please enter your name</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="email">Email:</label>
                        <input type="email" id="email" name="email" required>
                        <div class="error-message" id="email-error">Please enter a valid email address</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="password">Password:</label>
                        <input type="password" id="password" name="password" required>
                        <div class="help-text">Password must be at least 8 characters long</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="confirm-password">Confirm Password:</label>
                        <input type="password" id="confirm-password" name="confirm-password" required>
                        <div class="error-message" id="confirm-password-error">Passwords do not match</div>
                    </div>
                    
                    <div class="form-group">
                        <label for="payment">Payment Amount:</label>
                        <input type="number" id="payment" name="payment" required>
                        <div class="help-text">Enter amount in USD</div>
                    </div>
                    
                <div class="form-group">
                    <button type="submit" id="submit-btn" aria-label="Submit form">Submit</button>
                </div>
                </form>
                
                <div class="help-section">
                    <h3>Need Help?</h3>
                    <p>Contact our support team at support@example.com</p>
                </div>
            </body>
        </html>
        """

@pytest.fixture
def url():
    """Fixture providing URL for testing."""
    return "http://example.com"

@pytest.fixture
def checker(sample_html, url):
    """Fixture providing InputAssistanceChecker instance."""
    return InputAssistanceChecker(sample_html, url, "mock-api-key")

def test_check_error_identification_without_api(checker):
    """Test error identification without using the API."""
    result = checker.check_error_identification()
    assert isinstance(result, list)
    # Check for error messages in the HTML
    error_messages = checker._find_error_messages()
    assert len(error_messages) > 0
    # The test should pass if there are no issues (empty list) since our sample HTML has proper error messages
    assert len(result) == 0

@pytest.mark.parametrize("api_response,expected_result", [
    (MOCK_ERROR_ANALYSIS_RESPONSE, True),
    (MOCK_API_ERROR_RESPONSE, False)
])
def test_error_identification_with_api(checker, api_response, expected_result):
    """Test error identification using the mocked API."""
    with patch.object(checker, 'call_claude_api') as mock_call:
        mock_call.return_value = api_response
        result = checker._analyze_error_message("Invalid email format")
        if expected_result:
            assert result['is_descriptive'] is True
        else:
            assert result['is_descriptive'] is None

def test_check_labels_or_instructions(checker):
    """Test labels and instructions checking."""
    result = checker.check_labels_or_instructions()
    assert isinstance(result, list)
    # Check for form controls with labels
    form_controls = checker.soup.find_all(['input', 'select', 'textarea'])
    assert len(form_controls) > 0
    # The test should pass if there are no issues (empty list) since our sample HTML has proper labels
    assert len(result) == 0

def test_check_error_suggestion_without_api(checker):
    """Test error suggestion checking without using the API."""
    result = checker.check_error_suggestion()
    assert isinstance(result, list)
    # Check for error messages with suggestions
    error_messages = checker._find_error_messages()
    assert len(error_messages) > 0
    # The test should pass if there are no issues (empty list) since our sample HTML has proper error suggestions
    assert len(result) == 0

def test_check_error_suggestion_with_api(checker):
    """Test error suggestion checking using the mocked API."""
    with patch.object(checker, 'call_claude_api') as mock_call:
        mock_call.return_value = MOCK_ERROR_SUGGESTION_RESPONSE
        result = checker._analyze_error_suggestion("Please enter a valid email")
        assert result['has_suggestion'] is True

def test_check_error_prevention_legal(checker):
    """Test error prevention for legal/financial data."""
    result = checker.check_error_prevention_legal()
    assert isinstance(result, list)
    # Check for payment-related fields
    payment_fields = checker.soup.find_all(['input', 'select'], {'name': ['payment', 'amount', 'price']})
    assert len(payment_fields) > 0
    # The test should pass if there are no issues (empty list) since our sample HTML has proper error prevention
    assert len(result) == 0

def test_check_help(checker):
    """Test help availability checking."""
    result = checker.check_help()
    assert isinstance(result, list)
    # Check for help section
    help_section = checker.soup.find(class_="help-section")
    assert help_section is not None
    # The test should pass if there are no issues (empty list) since our sample HTML has proper help
    assert len(result) == 0

def test_check_error_prevention_all(checker):
    """Test error prevention for all forms."""
    result = checker.check_error_prevention_all()
    assert isinstance(result, list)
    # The test should pass if there are no issues (empty list) since our sample HTML has proper error prevention
    assert len(result) == 0

def test_api_error_handling(checker):
    """Test handling of API errors."""
    with patch.object(checker, 'call_claude_api') as mock_call:
        mock_call.return_value = MOCK_API_ERROR_RESPONSE
        result = checker._analyze_error_message("Test error")
        assert result['is_descriptive'] is None
        assert result['recommendation'] is None

def test_missing_api_key():
    """Test behavior when API key is missing."""
    checker = InputAssistanceChecker("<html></html>", "http://example.com")
    result = checker._analyze_error_message("Test error")
    assert result['is_descriptive'] is None
    assert result['recommendation'] is None

def test_full_analysis_with_mocked_api():
    """Test the full analysis function with mocked API calls."""
    html = "<form><div class='error'>Invalid input</div></form>"
    
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.run_all_checks.return_value = {
            "3.3.1_Error_Identification": [],
            "3.3.2_Labels_or_Instructions": [],
            "overall_pass": True
        }
        
        result = analyze_input_assistance_accessibility(
            html_content=html,
            url="http://example.com",
            api_key="mock-key"
        )
        
        assert isinstance(result, dict)
        assert "overall_pass" in result

def test_check_compliance_levels(checker):
    """Test compliance level checking."""
    # Test Level A compliance
    level_a = checker.check_compliance_level('A')
    assert isinstance(level_a, dict)
    assert '3.3.1_Error_Identification' in level_a
    assert '3.3.2_Labels_or_Instructions' in level_a
    assert 'overall_pass' in level_a

    # Test Level AA compliance
    level_aa = checker.check_compliance_level('AA')
    assert isinstance(level_aa, dict)
    assert '3.3.3_Error_Suggestion' in level_aa
    assert '3.3.4_Error_Prevention_Legal' in level_aa
    assert 'overall_pass' in level_aa

    # Test Level AAA compliance
    level_aaa = checker.check_compliance_level('AAA')
    assert isinstance(level_aaa, dict)
    assert '3.3.5_Help' in level_aaa
    assert '3.3.6_Error_Prevention_All' in level_aaa
    assert 'overall_pass' in level_aaa

def test_error_message_analysis_format(checker):
    """Test that error message analysis follows the expected format."""
    with patch.object(checker, 'call_claude_api') as mock_call:
        mock_call.return_value = {
            "is_descriptive": True,
            "reason": "Test reason",
            "recommendation": "Test recommendation"
        }
        result = checker._analyze_error_message("Test error")
        assert 'is_descriptive' in result
        assert 'reason' in result
        assert 'recommendation' in result

def test_error_suggestion_analysis_format(checker):
    """Test that error suggestion analysis follows the expected format."""
    with patch.object(checker, 'call_claude_api') as mock_call:
        mock_call.return_value = {
            "has_suggestion": True,
            "reason": "Test reason",
            "recommendation": "Test recommendation"
        }
        result = checker._analyze_error_suggestion("Test error")
        assert 'has_suggestion' in result
        assert 'reason' in result
        assert 'recommendation' in result

# New tests for Robot Framework keyword functions
def test_check_error_identification_keyword(sample_html):
    """Test the check_error_identification Robot Framework keyword."""
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_error_identification.return_value = []
        
        result = check_error_identification(html_content=sample_html)
        assert isinstance(result, list)
        MockChecker.assert_called_once()
        instance.check_error_identification.assert_called_once()

def test_check_labels_or_instructions_keyword(sample_html):
    """Test the check_labels_or_instructions Robot Framework keyword."""
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_labels_or_instructions.return_value = []
        
        result = check_labels_or_instructions(html_content=sample_html)
        assert isinstance(result, list)
        MockChecker.assert_called_once()
        instance.check_labels_or_instructions.assert_called_once()

def test_check_error_suggestion_keyword(sample_html):
    """Test the check_error_suggestion Robot Framework keyword."""
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_error_suggestion.return_value = []
        
        result = check_error_suggestion(html_content=sample_html)
        assert isinstance(result, list)
        MockChecker.assert_called_once()
        instance.check_error_suggestion.assert_called_once()

def test_check_error_prevention_legal_keyword(sample_html):
    """Test the check_error_prevention_legal Robot Framework keyword."""
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_error_prevention_legal.return_value = []
        
        result = check_error_prevention_legal(html_content=sample_html)
        assert isinstance(result, list)
        MockChecker.assert_called_once()
        instance.check_error_prevention_legal.assert_called_once()

def test_check_help_keyword(sample_html):
    """Test the check_help Robot Framework keyword."""
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_help.return_value = []
        
        result = check_help(html_content=sample_html)
        assert isinstance(result, list)
        MockChecker.assert_called_once()
        instance.check_help.assert_called_once()

def test_check_error_prevention_all_keyword(sample_html):
    """Test the check_error_prevention_all Robot Framework keyword."""
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.check_error_prevention_all.return_value = []
        
        result = check_error_prevention_all(html_content=sample_html)
        assert isinstance(result, list)
        MockChecker.assert_called_once()
        instance.check_error_prevention_all.assert_called_once()

def test_analyze_input_assistance_accessibility_keyword(sample_html):
    """Test the analyze_input_assistance_accessibility function."""
    with patch('RoboWCAG.understandable.input_assistance.InputAssistanceChecker') as MockChecker:
        instance = MockChecker.return_value
        instance.run_all_checks.return_value = {
            "3.3.1_Error_Identification": [],
            "3.3.2_Labels_or_Instructions": [],
            "3.3.3_Error_Suggestion": [],
            "3.3.4_Error_Prevention_Legal": [],
            "3.3.5_Help": [],
            "3.3.6_Error_Prevention_All": []
        }
        
        result = analyze_input_assistance_accessibility(
            html_content=sample_html,
            url="http://example.com",
            api_key="mock-key"
        )
        
        assert isinstance(result, dict)
        assert "3.3.1_Error_Identification" in result
        assert "3.3.2_Labels_or_Instructions" in result
        assert "3.3.3_Error_Suggestion" in result
        assert "3.3.4_Error_Prevention_Legal" in result
        assert "3.3.5_Help" in result
        assert "3.3.6_Error_Prevention_All" in result
        MockChecker.assert_called_once()
        instance.run_all_checks.assert_called_once() 