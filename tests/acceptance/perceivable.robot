*** Settings ***
Documentation     Initial testing to get the tests up and running, will remove this later but this will act as the first hold.

Library    ../../src/WCAGLibrary/perceivable/text_alternatives.py
Library    ../../src/WCAGLibrary/perceivable/adaptable.py
Library    Browser
Library    RequestsLibrary

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' ) when defining the level (A, AA or AAA)
${COMPLIANCE_LEVEL}=    AAA

*** Test Cases ***

Test Text Alternatives Compliance
    Run Keyword And Continue On Failure    Verify Text Alternatives Compliance
    Run Keyword And Continue On Failure    Generate Text Compliance Report

Test Adaptable Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level A Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level AA Compliance    
    Run Keyword And Continue On Failure    Test Adaptable Level AAA Compliance
    Generate Adaptable Compliance Report

*** Keywords ***
##                    ##
##  Text Alternatives ##
##                    ##

Verify Text Alternatives Compliance
    ${html}=    Get HTML Content    ${URL}
    ${compliance}=    Check Text Alternatives Compliance     ${html}
    Should Be True    ${compliance}[overall_pass]

Generate Text Compliance Report
    ${html}=    Get HTML Content    ${URL}
    ${report}=    Generate Text Alternatives Compliance Report    ${html}
    Log    ${report}

##            ##
##  Adaptable ##
##            ##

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

Get HTML Content
    [Arguments]    ${url}
    ${response}=    GET    ${url}
    [Return]    ${response.text}
    