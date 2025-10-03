*** Settings ***
Documentation     Test for WCAG 2.1 Operable criteria

Library    Browser
#Library    RoboWCAG.operable.keyboard_accessible
#Library    RoboWCAG.operable.navigable

Library    RoboWCAG

*** Variables ***
#Change this URL to the website you want to test, 
#leaving this empty / removing this variable will test the current page in focus
${URL}=    https://broken-workshop.dequelabs.com/

*** Test Cases ***
# High-level Compliance Tests
Verify Keyboard Compliance
    Run Keyword And Continue On Failure    Test Keyboard Level A Compliance
    Run Keyword And Continue On Failure    Test Keyboard Level AA Compliance    
    Run Keyword And Continue On Failure    Test Keyboard Level AAA Compliance

Verify Navigation Compliance
    Run Keyword And Continue On Failure    Test Navigation Level A Compliance
    Run Keyword And Continue On Failure    Test Navigation Level AA Compliance
    Run Keyword And Continue On Failure    Test Navigation Level AAA Compliance

# Specific Keyboard Criteria Tests
Test Keyboard Operability
    ${issues}=    Check2_1_1_KeyboardOperable    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Keyboard operability issues found

Test No Keyboard Trap
    ${issues}=    Check2_1_2_KeyboardTrap    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Keyboard trap issues found

Test Keyboard No Exception
    ${issues}=    Check2_1_3_KeyboardNoException   source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Keyboard no exception issues found

Test Character Key Shortcuts
    ${issues}=    Check2_1_4_CharacterKeyShortcuts    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Character key shortcuts issues found

# Specific Navigation Criteria Tests
Test Bypass Blocks
    ${issues}=    Check2_4_1_BypassBlocks   source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Bypass blocking issues found

Test Page Title
    ${issues}=    Check2_4_2_PageTitle    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Page title issues found

Test Link Purpose In Context
    ${issues}=    Check2_4_4_LinkPurposeInContext    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Link purpose in context issues found

Test Multiple Ways
    ${issues}=    Check2_4_5_MultipleWays    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Multiple ways issues found

Test Headings And Labels
    ${issues}=    Check2_4_6_HeadingsAndLabels   source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Headings and labels issues found

Test Focus Visible
    ${issues}=    Check2_4_7_FocusVisible    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Focus Visible issues found

Test Location Issues
    ${issues}=    Check2_4_8_Location   source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Location issues found

Test Link Purpose Link Only
    ${issues}=    Check2_4_9_LinkPurposeLinkOnly    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Link Purpose link only issues found

Test Section Headings
    ${issues}=    Check2_4_10_SectionHeadings    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Section headings issues found
    
    
        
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