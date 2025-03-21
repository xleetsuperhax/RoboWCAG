*** Settings ***
Documentation     Test for WCAG 2.1 Robust criteria (Guideline 3.1 - Understandable)

Library    Browser
Library    RequestsLibrary
Library    ../../src/RoboWCAG/understandable/readable.py

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A or AA))
${COMPLIANCE_LEVEL}=    AAA
${API_KEY}    your_claude_api_key_here


*** Test Cases ***
Verify Readability Compliance
    Run Keyword And Continue On Failure    Test Readability Level A Compliance
    Run Keyword And Continue On Failure    Test Readability Level AA Compliance
    Run Keyword And Continue On Failure    Test Readability Level AAA Compliance
    Generate Readability Compliance Report

*** Keywords ***
Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}

Test Readability Level A Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Readable Accessibility Level A    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Readability Level AA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Readable Accessibility Level AA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Readability Level AAA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Readable Accessibility Level AAA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Readability Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Readable Accessibility Compliance Report    ${html}    ${URL}    ${COMPLIANCE_LEVEL}
    Log    ${report}

##               ##
##    Readable   ##
##               ##

Test Language of Page
    ${html}=    Get HTML Content    ${URL}
    ${issues}=    Check Language of Page    ${html}    ${URL}    ${API_KEY}
    Should Be Empty    ${issues}    Page should have proper language specified

Test Unusual Words AAA Criterion
    ${html}=    Get HTML Content    ${URL}
    ${issues}=    Check Unusual Words    ${html}    ${URL}    ${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Page should properly define unusual terms

Test All Readability at AAA Level
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Readable Accessibility Level AAA    ${html}    ${URL}    ${API_KEY}
    Should Be True    ${compliance}[overall_pass]    Page should meet AAA readability requirements