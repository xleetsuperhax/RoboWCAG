*** Settings ***
Documentation     Initial testing to get the tests up and running, will remove this later but this will act as the first hold.

Library    Browser
Library    RequestsLibrary
Library    ../../src/WCAGLibrary/operable/keyboard_accessible.py

*** Variables ***
${URL}=    https://broken-workshop.dequelabs.com/

*** Test Cases ***
Test Basic functionality
    New Browser    chromium    headless=False
    New Page    https://broken-workshop.dequelabs.com/
    Take Screenshot

Check Keyboard Accessibility
    ${html}=    Get HTML Content    ${URL}
    ${results}=    Analyze Keyboard Accessibility    ${html}    ${URL}
    Log    ${results}
    
    # Or generate a full report
    ${report}=    Generate Accessibility Report    ${html}    ${URL}    include_html=${FALSE}
    Log    ${report}

Test Module Loading
    ${result}=    test function
    Log To Console    ${result}

*** Keywords ***
Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}