*** Settings ***
Documentation     Test for WCAG 2.1 Understandable criteria (Guideline 3.1 - Readable)

Library    Browser
Library    RoboWCAG.understandable.readable

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A, AA or AAA))
${COMPLIANCE_LEVEL}=    AAA
${API_KEY}=    your_claude_api_key_here

*** Test Cases ***
Verify Readability Compliance
    Run Keyword And Continue On Failure    Test Readability Level A Compliance
    Run Keyword And Continue On Failure    Test Readability Level AA Compliance
    Run Keyword And Continue On Failure    Test Readability Level AAA Compliance
    Generate Readability Compliance Report

# Specific Readability Tests
Test Language of Page
    ${issues}=    Check3_1_1_LanguageOfPage    source=${URL}    api_key=${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Page should have proper language specified

Test Language of Parts
    ${issues}=    Check3_1_2_LanguageOfParts    source=${URL}    api_key=${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Language of parts issues found

Test Unusual Words
    ${issues}=    Check3_1_3_UnusualWords    source=${URL}    api_key=${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Unusual words issues found

Test Abbreviations
    ${issues}=    Check3_1_4_Abbreviations    source=${URL}    api_key=${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Abbreviations issues found

Test Reading Level
    ${issues}=    Check3_1_5_ReadingLevel    source=${URL}    api_key=${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Reading level issues found

Test Pronunciation
    ${issues}=    Check3_1_6_Pronunciation    source=${URL}    api_key=${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Pronunciation issues found

*** Keywords ***
##               ##
##    Readable   ##
##               ##

Test Readability Level A Compliance
    ${compliance}=    VerifyGuideline3_1_ComplianceA    source=${URL}    api_key=${API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Readability Level AA Compliance
    ${compliance}=    VerifyGuideline3_1_ComplianceAA    source=${URL}    api_key=${API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Readability Level AAA Compliance
    ${compliance}=    VerifyGuideline3_1_ComplianceAAA    source=${URL}    api_key=${API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Readability Compliance Report
    ${report}=    Generate3_1_ComplianceReport    source=${URL}    api_key=${API_KEY}    level=${COMPLIANCE_LEVEL}
    Log    ${report}