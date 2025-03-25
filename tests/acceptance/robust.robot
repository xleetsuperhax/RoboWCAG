*** Settings ***
Documentation     Test for WCAG 2.1 Robust criteria (Guideline 4.1 - Compatible)

Library    Browser
Library    RoboWCAG.robust.compatible

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A or AA))
${COMPLIANCE_LEVEL}=    AA
${CLAUDE_API_KEY}=    ${EMPTY}  # Set this to your API key if available

*** Test Cases ***
Verify Compatibility Compliance
    Run Keyword And Continue On Failure    Test Compatible Level A Compliance
    Run Keyword And Continue On Failure    Test Compatible Level AA Compliance
    Generate Compatible Compliance Report

# Specific Compatibility Tests
Test Parsing
    ${issues}=    Check4_1_1_Parsing    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Parsing issues found

Test Name Role Value
    ${issues}=    Check4_1_2_NameRoleValue    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Name, Role, Value issues found

Test Status Messages
    ${issues}=    Check4_1_3_StatusMessages    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Status Messages issues found

*** Keywords ***
Test Compatible Level A Compliance
    ${compliance}=    VerifyGuideline4_1_ComplianceA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Compatible Level AA Compliance
    ${compliance}=    VerifyGuideline4_1_ComplianceAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Compatible Compliance Report
    ${report}=    Generate4_1_ComplianceReport    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}