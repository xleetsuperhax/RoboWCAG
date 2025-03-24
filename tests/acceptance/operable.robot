*** Settings ***
Documentation     Test for WCAG 2.1 Operable criteria (Guideline 2.1 - Keyboard Accessible and 2.4 - Navigable)

Library    Browser
Library    ../../src/RoboWCAG/operable/keyboard_accessible.py
Library    ../../src/RoboWCAG/operable/navigable.py

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A, AA or AAA))
${COMPLIANCE_LEVEL}=    AAA

*** Test Cases ***
# High-level Compliance Tests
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

# Specific Keyboard Criteria Tests
Test Keyboard Operability
    ${issues}=    Check Keyboard Operable    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Keyboard operability issues found

Test No Keyboard Trap
    ${issues}=    Check No Keyboard Trap    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Keyboard trap issues found

# Specific Navigation Criteria Tests
Test Page Title
    ${issues}=    Check Page Titled    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Page title issues found

Test Focus Order
    ${issues}=    Check Focus Order    source=${URL}
    Log    ${issues}    
    Should Be Empty    ${issues}    Focus order issues found
    
*** Keywords ***
##                           ##
##    Keyboard-accessible    ##
##                           ##

Test Keyboard Level A Compliance
    ${compliance}=    Check Keyboard Accessibility Level A    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Keyboard Level AA Compliance
    ${compliance}=    Check Keyboard Accessibility Level AA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Keyboard Level AAA Compliance
    ${compliance}=    Check Keyboard Accessibility Level AAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Keyboard Compliance Report
    ${report}=    Generate Keyboard Accessibility Compliance Report    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}

##                 ##
##    Navigable    ##
##                 ##

Test Navigation Level A Compliance
    ${compliance}=    Check Navigable Accessibility Level A    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Navigation Level AA Compliance
    ${compliance}=    Check Navigable Accessibility Level AA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Navigation Level AAA Compliance
    ${compliance}=    Check Navigable Accessibility Level AAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Navigation Compliance Report
    ${report}=    Generate Navigable Accessibility Compliance Report    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}
