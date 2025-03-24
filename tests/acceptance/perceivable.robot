*** Settings ***
Documentation     Test for WCAG 2.1 Perceivable criteria

Library    Browser
Library    RoboWCAG.perceivable.text_alternatives
Library    RoboWCAG.perceivable.adaptable

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A, AA or AAA))
${COMPLIANCE_LEVEL}=    AAA
${API_KEY}=    ${EMPTY}    # Set your API key here if needed for language analysis

*** Test Cases ***
Verify Text Alternatives Compliance
    Run Keyword And Continue On Failure    Test Text Alternatives Level A Compliance
    Generate Text Alternatives Compliance Report

Verify Adaptable Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level A Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level AA Compliance    
    Run Keyword And Continue On Failure    Test Adaptable Level AAA Compliance
    Generate Adaptable Compliance Report

Test Non-text Content
    ${issues}=    Check1_1_1_NonTextContent    source=${URL}    api_key=${API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Non-text content issues found

# Adaptable Content Tests
Test Info and Relationships
    ${issues}=    Check1_3_1_InfoAndRelationships    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Info and relationships issues found

Test Meaningful Sequence
    ${issues}=    Check1_3_2_MeaningfulSequence    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Meaningful sequence issues found

Test Sensory Characteristics
    ${issues}=    Check1_3_3_SensoryCharacteristics    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Sensory characteristics issues found

*** Keywords ***
##                    ##
##  Text Alternatives ##
##                    ##

Test Text Alternatives Level A Compliance
    ${compliance}=    VerifyGuideline1_1_ComplianceA    source=${URL}    api_key=${API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Text Alternatives Compliance Report
    ${report}=    Generate1_1_ComplianceReport    source=${URL}    api_key=${API_KEY}    level=${COMPLIANCE_LEVEL}
    Log    ${report}

##            ##
##  Adaptable ##
##            ##

Test Adaptable Level A Compliance
    ${compliance}=    VerifyGuideline1_3_ComplianceA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Adaptable Level AA Compliance
    ${compliance}=    VerifyGuideline1_3_ComplianceAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Adaptable Level AAA Compliance
    ${compliance}=    VerifyGuideline1_3_ComplianceAAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Adaptable Compliance Report
    ${report}=    Generate1_3_ComplianceReport    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}
