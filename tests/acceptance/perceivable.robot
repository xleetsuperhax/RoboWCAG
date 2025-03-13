*** Settings ***
Library    ../../src/WCAGLibrary/perceivable/text_alternatives.py
Library    Browser
Library    RequestsLibrary

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html


*** Test Cases ***
Test Text Alternatives Compliance
    Run Keyword And Continue On Failure    Verify Text Alternatives Compliance
    Run Keyword And Continue On Failure    Generate Text Compliance Report

*** Keywords ***
Verify Text Alternatives Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Text Alternatives Compliance     ${html}
    Should Be True    ${compliance}[overall_pass]

Generate Text Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Text Alternatives Compliance Report    ${html}
    Log    ${report}

Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}
