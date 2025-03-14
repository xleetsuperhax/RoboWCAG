*** Settings ***
Documentation     Test file for WCAG 2.1 Robust criteria (Guideline 4.1 - Compatible)

Library    Browser
Library    RequestsLibrary
Library    ../../src/WCAGLibrary/robust/compatible.py

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A or AA))
${COMPLIANCE_LEVEL}=    AA

*** Test Cases ***
Verify Compatibility Compliance
    Run Keyword And Continue On Failure    Test Compatible Level A Compliance
    Run Keyword And Continue On Failure    Test Compatible Level AA Compliance
    Generate Compatible Compliance Report

*** Keywords ***
Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}

Test Compatible Level A Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Compatibility Level A    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Compatible Level AA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Compatibility Level AA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Compatible Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Compatibility Compliance Report    ${html}    ${URL}    ${COMPLIANCE_LEVEL}
    Log    ${report}