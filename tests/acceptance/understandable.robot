*** Settings ***
Documentation     Test for WCAG 2.1 Understandable criteria (3.1 Readable and 3.3 Input Assistance)

Library    Browser
Library    RoboWCAG.understandable.readable
Library    RoboWCAG.understandable.input_assistance

*** Variables ***
${URL}=    https://example.com
#https://www.example.com
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A, AA or AAA))
${COMPLIANCE_LEVEL}=    AA
${CLAUDE_API_KEY}=    ${EMPTY}  # Set this to your API key if available

*** Test Cases ***
# High-level Compliance Tests
Verify Readable Compliance
    Run Keyword And Continue On Failure    Test Readable Level A Compliance
    Run Keyword And Continue On Failure    Test Readable Level AA Compliance    
    Run Keyword And Continue On Failure    Test Readable Level AAA Compliance
    Generate Readable Compliance Report

Verify Input Assistance Compliance
    Run Keyword And Continue On Failure    Test Input Assistance Level A Compliance
    Run Keyword And Continue On Failure    Test Input Assistance Level AA Compliance
    Run Keyword And Continue On Failure    Test Input Assistance Level AAA Compliance
    Generate Input Assistance Compliance Report

# Specific Readable (3.1) Criteria Tests
Test Language Of Page
    ${issues}=    Check3_1_1_LanguageOfPage    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Language of page issues found

Test Language Of Parts
    ${issues}=    Check3_1_2_LanguageOfParts    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Language of parts issues found

Test Reading Level
    ${issues}=    Check3_1_5_ReadingLevel    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Reading level issues found

# Specific Input Assistance (3.3) Criteria Tests
Test Error Identification
    ${issues}=    Check3_3_1_ErrorIdentification    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Error identification issues found

Test Labels Or Instructions
    ${issues}=    Check3_3_2_LabelsOrInstructions    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Labels or instructions issues found

Test Error Suggestion
    ${issues}=    Check3_3_3_ErrorSuggestion    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Error suggestion issues found

Test Error Prevention Legal
    ${issues}=    Check3_3_4_ErrorPreventionLegal    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Error prevention legal issues found

*** Keywords ***
##                 ##
##    Readable     ##
##                 ##

Test Readable Level A Compliance
    ${compliance}=    VerifyGuideline3_1_ComplianceA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Readable Level AA Compliance
    ${compliance}=    VerifyGuideline3_1_ComplianceAA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Readable Level AAA Compliance
    ${compliance}=    VerifyGuideline3_1_ComplianceAAA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Readable Compliance Report
    ${report}=    Generate3_1_ComplianceReport    source=${URL}    api_key=${CLAUDE_API_KEY}    level=${COMPLIANCE_LEVEL}
    Log    ${report}

##                        ##
##    Input Assistance    ##
##                        ##

Test Input Assistance Level A Compliance
    ${compliance}=    VerifyGuideline3_3_ComplianceA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Input Assistance Level AA Compliance
    ${compliance}=    VerifyGuideline3_3_ComplianceAA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Input Assistance Level AAA Compliance
    ${compliance}=    VerifyGuideline3_3_ComplianceAAA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Input Assistance Compliance Report
    ${report}=    Generate3_3_ComplianceReport    source=${URL}    api_key=${CLAUDE_API_KEY}    level=${COMPLIANCE_LEVEL}
    Log    ${report}