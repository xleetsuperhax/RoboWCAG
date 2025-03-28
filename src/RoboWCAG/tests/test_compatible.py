import pytest
from bs4 import BeautifulSoup
from RoboWCAG.robust.compatible import CompatibilityChecker

def test_4_1_1_parsing_valid():
    """Test that valid HTML passes parsing checks"""
    valid_html = """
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
    </body>
    </html>
    """
    checker = CompatibilityChecker(valid_html)
    issues = checker.check_parsing()
    assert len(issues) == 0, "Valid HTML should not have parsing issues"

def test_4_1_1_parsing_duplicate_ids():
    """Test detection of duplicate IDs"""
    html_with_duplicate_ids = """
    <!DOCTYPE html>
    <html>
    <body>
        <div id="same">First</div>
        <div id="same">Second</div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(html_with_duplicate_ids)
    issues = checker.check_parsing()
    
    # Verify duplicate ID issue is found
    duplicate_id_issues = [i for i in issues if 'Duplicate ID' in i['issue']]
    assert len(duplicate_id_issues) > 0, "Should detect duplicate IDs"
    assert any('same' in i['element_info'] for i in duplicate_id_issues), "Should identify the duplicate ID"

def test_4_1_1_parsing_duplicate_attributes():
    """Test detection of duplicate attributes"""
    html_with_duplicate_attrs = """
    <!DOCTYPE html>
    <html>
    <body>
        <div class="test" class="test2">Content</div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(html_with_duplicate_attrs)
    issues = checker.check_parsing()
    
    # Verify duplicate attribute issue is found
    duplicate_attr_issues = [i for i in issues if 'duplicate attributes' in i['issue'].lower()]
    assert len(duplicate_attr_issues) > 0, "Should detect duplicate attributes"

def test_4_1_2_name_role_value_valid():
    """Test that valid interactive elements pass name/role/value checks"""
    valid_html = """
    <!DOCTYPE html>
    <html>
    <body>
        <button aria-label="Submit">Submit</button>
        <input type="text" id="name" aria-label="Name">
        <label for="name">Name:</label>
        <div role="button" aria-label="Click me">Click me</div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(valid_html)
    issues = checker.check_name_role_value()
    assert len(issues) == 0, "Valid interactive elements should not have name/role/value issues"

def test_4_1_2_name_role_value_missing_name():
    """Test detection of interactive elements without accessible names"""
    html_without_names = """
    <!DOCTYPE html>
    <html>
    <body>
        <button></button>
        <input type="text">
        <div role="button"></div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(html_without_names)
    issues = checker.check_name_role_value()
    
    # Verify missing name issues are found
    missing_name_issues = [i for i in issues if 'no accessible name' in i['issue'].lower()]
    assert len(missing_name_issues) >= 3, "Should detect all elements without accessible names"

def test_4_1_2_name_role_value_invalid_role():
    """Test detection of invalid ARIA roles"""
    html_with_invalid_role = """
    <!DOCTYPE html>
    <html>
    <body>
        <div role="invalid-role">Content</div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(html_with_invalid_role)
    issues = checker.check_name_role_value()
    
    # Verify invalid role issue is found
    invalid_role_issues = [i for i in issues if 'Invalid ARIA role' in i['issue']]
    assert len(invalid_role_issues) > 0, "Should detect invalid ARIA roles"

def test_4_1_3_status_messages_valid():
    """Test that valid status messages pass checks"""
    valid_html = """
    <!DOCTYPE html>
    <html>
    <body>
        <div role="status" aria-live="polite">Operation completed</div>
        <div role="alert" aria-live="assertive">Error occurred</div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(valid_html)
    issues = checker.check_status_messages()
    assert len(issues) == 0, "Valid status messages should not have issues"

def test_4_1_3_status_messages_missing_attributes():
    """Test detection of status messages without required attributes"""
    html_without_attributes = """
    <!DOCTYPE html>
    <html>
    <body>
        <div>Operation completed</div>
        <div>Error occurred</div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(html_without_attributes)
    issues = checker.check_status_messages()
    
    # Verify missing attributes issues are found
    missing_attr_issues = [i for i in issues if 'without appropriate ARIA role' in i['issue']]
    assert len(missing_attr_issues) > 0, "Should detect status messages without required attributes"

def test_compliance_level_a():
    """Test overall Level A compliance checking"""
    compliant_html = """
    <!DOCTYPE html>
    <html>
    <body>
        <div id="unique1">Content 1</div>
        <button aria-label="Submit">Submit</button>
    </body>
    </html>
    """
    checker = CompatibilityChecker(compliant_html)
    compliance = checker.check_compliance_level('A')
    
    assert compliance['overall_pass'] == True, "Valid HTML should pass Level A compliance"
    assert compliance['4.1.1_Parsing'] == True, "Should pass parsing check"
    assert compliance['4.1.2_Name_Role_Value'] == True, "Should pass name/role/value check"

def test_compliance_level_aa():
    """Test overall Level AA compliance checking"""
    compliant_html = """
    <!DOCTYPE html>
    <html>
    <body>
        <div id="unique1">Content 1</div>
        <button aria-label="Submit">Submit</button>
        <div role="status" aria-live="polite">Operation completed</div>
    </body>
    </html>
    """
    checker = CompatibilityChecker(compliant_html)
    compliance = checker.check_compliance_level('AA')
    
    assert compliance['overall_pass'] == True, "Valid HTML should pass Level AA compliance"
    assert compliance['4.1.1_Parsing'] == True, "Should pass parsing check"
    assert compliance['4.1.2_Name_Role_Value'] == True, "Should pass name/role/value check"
    assert compliance['4.1.3_Status_Messages'] == True, "Should pass status messages check"

def test_report_generation():
    """Test report generation functionality"""
    html_with_issues = """
    <!DOCTYPE html>
    <html>
    <body>
        <div id="same">First</div>
        <div id="same">Second</div>
        <button></button>
    </body>
    </html>
    """
    checker = CompatibilityChecker(html_with_issues)
    report = checker.generate_compliance_report('A')
    
    assert "Compliance Report" in report, "Report should contain title"
    assert "FAIL" in report, "Report should indicate failure"
    assert "Duplicate ID" in report, "Report should mention duplicate ID issue"
    assert "no accessible name" in report, "Report should mention missing name issue"

def test_command_line_interface():
    """Test command line interface functionality"""
    import subprocess
    import sys
    import os
    
    # Create a temporary HTML file for testing
    test_html = """
    <!DOCTYPE html>
    <html>
    <body>
        <div id="unique1">Content 1</div>
        <button aria-label="Submit">Submit</button>
    </body>
    </html>
    """
    
    with open("test.html", "w") as f:
        f.write(test_html)
    
    try:
        # Get the absolute path to the script
        script_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                 "RoboWCAG", "robust", "compatible.py")
        
        # Test basic usage
        result = subprocess.run([sys.executable, script_path, "test.html"], 
                              capture_output=True, text=True)
        assert result.returncode == 0, "Command should execute successfully"
        
        # Test with level specification
        result = subprocess.run([sys.executable, script_path, "test.html", "--level", "A"], 
                              capture_output=True, text=True)
        assert result.returncode == 0, "Command should execute successfully with level specification"
        
    finally:
        # Clean up
        if os.path.exists("test.html"):
            os.remove("test.html") 