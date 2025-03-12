*** Settings ***
Documentation     Initial testing to get the tests up and running, will remove this later but this will act as the first hold.

Library    Browser
Library    RequestsLibrary
Library    ../../src/WCAGLibrary/operable/keyboard_accessible.py
Library    ../../src/WCAGLibrary/operable/navigable.py

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A, AA or AAA))
${COMPLIANCE_LEVEL}=    AAA

*** Test Cases ***
Verify Keyboard Compliance
    Run Keyword And Continue On Failure    Test Keyboard Level A Compliance
    Run Keyword And Continue On Failure    Test Keyboard Level AA Compliance    
    Run Keyword And Continue On Failure    Test Keyboard Level AAA Compliance
    Generate Keyboard Compliance Report

Verify Navigation Compliance
    Run Keyword And Continue On Failure    Test Navigation Level A Compliance
    Run Keyword And Continue On Failure    Test Navigation Level AA Compliance
    Run Keyword And Continue On Failure    Test Navigation Level AAA Compliance
    Generate Navigation Compliance Report
    
*** Keywords ***
Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}

##                           ##
##    Keyboard-accessible    ##
##                           ##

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
    ${report}=    Generate Keyboard Accessibility Compliance Report    ${html}    ${URL}    ${COMPLIANCE_LEVEL}
    Log    ${report}

##                 ##
##    Navigable    ##
##                 ##

Test Navigation Level A Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Navigable Accessibility Level A    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Navigation Level AA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Navigable Accessibility Level AA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Navigation Level AAA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Navigable Accessibility Level AAA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Navigation Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Navigable Accessibility Compliance Report    ${html}    ${URL}    ${COMPLIANCE_LEVEL}
    Log    ${report}