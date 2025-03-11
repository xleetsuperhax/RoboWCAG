*** Settings ***
Documentation     Initial testing to get the tests up and running, will remove this later but this will act as the first hold.

Library    Browser
Library    RequestsLibrary
Library    ../../src/WCAGLibrary/operable/keyboard_accessible.py

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html

#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

*** Test Cases ***
Test Level A Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Keyboard Accessibility Level A    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Level AA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Keyboard Accessibility Level AA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Level AAA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Keyboard Accessibility Level AAA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Detailed Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Keyboard Accessibility Compliance Report    ${html}    ${URL}    level=A
    Log    ${report}

*** Keywords ***
Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}