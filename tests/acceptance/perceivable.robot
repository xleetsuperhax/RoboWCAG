*** Settings ***
Documentation     Initial testing to get the tests up and running, will remove this later but this will act as the first hold.

Library    Browser
Library    RequestsLibrary
Library    ../../src/WCAGLibrary/perceivable/adaptable.py

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html

#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' ) when defining the level (A, AA or AAA)
${COMPLIANCE_LEVEL}=    AAA

*** Test Cases ***
Verify Keyboard Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level A Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level AA Compliance    
    Run Keyword And Continue On Failure    Test Adaptable Level AAA Compliance
    Generate Adaptable Compliance Report
    
*** Keywords ***
Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}

##                 ##
##    Adaptable    ##
##                 ##
Test Adaptable Level A Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Adaptable Accessibility Level A    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Adaptable Level AA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Adaptable Accessibility Level AA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Adaptable Level AAA Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Adaptable Accessibility Level AAA    ${html}    ${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Adaptable Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Adaptable Accessibility Compliance Report    ${html}    ${URL}    ${COMPLIANCE_LEVEL}
    Log    ${report}