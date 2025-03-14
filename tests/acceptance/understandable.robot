*** Settings ***
Documentation     Test file for WCAG 2.1 Robust criteria (Guideline 4.1 - Compatible)

Library    Browser
Library    RequestsLibrary
Library    ../../src/WCAGLibrary/understandable/readable.py

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A or AA))
${COMPLIANCE_LEVEL}=    AAA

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