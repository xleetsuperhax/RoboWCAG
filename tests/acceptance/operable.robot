*** Settings ***
Documentation     Initial testing to get the tests up and running, will remove this later but this will act as the first hold.

Library    Browser
Library    RequestsLibrary
Library    ../../src/WCAGLibrary/operable/keyboard_accessible.py
Library    ../../src/WCAGLibrary/operable/navigable.py

*** Variables ***
${URL}=    https://www.york.ac.uk/teaching/cws/wws/webpage1.html
${level}=    'A'

#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

*** Test Cases ***
Verify Keyboard Compliance
    Test Keyboard Level A Compliance
    Test Keyboard Level AA Compliance    
    Test Keyboard Level AAA Compliance
    Generate Keyboard Compliance Report

*** Keywords ***
Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}

Test Keyboard Level A Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Keyboard Accessibility Level A    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Keyboard Level AA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Keyboard Accessibility Level AA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Keyboard Level AAA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Keyboard Accessibility Level AAA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Keyboard Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Keyboard Accessibility Compliance Report    ${html}    ${URL}    ${level}
    Log    ${report}