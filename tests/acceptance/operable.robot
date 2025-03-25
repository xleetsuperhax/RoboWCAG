*** Settings ***
Documentation     Test for WCAG 2.1 Operable criteria

Library    Browser
Library    RoboWCAG.operable.keyboard_accessible
Library    RoboWCAG.operable.navigable

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A, AA or AAA))
${COMPLIANCE_LEVEL}=    AA
${CLAUDE_API_KEY}=    ${EMPTY}  # Set this to your API key if available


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
    ${issues}=    Check2_1_1_KeyboardOperable    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Keyboard operability issues found

Test No Keyboard Trap
    ${issues}=    Check2_1_2_KeyboardTrap    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Keyboard trap issues found

# Specific Navigation Criteria Tests
Test Page Title
    ${issues}=    Check2_4_2_PageTitle    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Page title issues found

Test Focus Order
    ${issues}=    Check2_4_3_FocusOrder    source=${URL}
    Log    ${issues}    
    Should Be Empty    ${issues}    Focus order issues found
    
*** Keywords ***
##                           ##
##    Keyboard-accessible    ##
##                           ##

Test Keyboard Level A Compliance
    ${compliance}=    VerifyGuideline2_1_ComplianceA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Keyboard Level AA Compliance
    ${compliance}=    VerifyGuideline2_1_ComplianceAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Keyboard Level AAA Compliance
    ${compliance}=    VerifyGuideline2_1_ComplianceAAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Keyboard Compliance Report
    ${report}=    Generate2_1_ComplianceReport    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}

##                 ##
##    Navigable    ##
##                 ##

Test Navigation Level A Compliance
    ${compliance}=    VerifyGuideline2_4_ComplianceA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Navigation Level AA Compliance
    ${compliance}=    VerifyGuideline2_4_ComplianceAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Navigation Level AAA Compliance
    ${compliance}=    VerifyGuideline2_4_ComplianceAAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Navigation Compliance Report
    ${report}=    Generate2_4_ComplianceReport    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}