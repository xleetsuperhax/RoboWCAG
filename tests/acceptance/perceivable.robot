*** Settings ***
Documentation     Test for WCAG 2.1 Perceivable criteria (Guideline 1.1 to 1.4)

Library    Browser
Library    RoboWCAG.perceivable.text_alternatives
Library    RoboWCAG.perceivable.adaptable
Library    RoboWCAG.perceivable.distinguishable
Library    OperatingSystem
Library    base64


*** Variables ***
#Change this URL to the website you want to test, 
#leaving this empty / removing this variable will test the current page in focus
${URL}=    https://webtestingcourse.dequecloud.com/
# Set this to your API key if available
${CLAUDE_API_KEY}=    ${EMPTY}

*** Test Cases ***
# High-level Compliance Tests for Guideline 1.1 - Text Alternatives
Verify Text Alternatives Compliance
    Run Keyword And Continue On Failure    Test Text Alternatives Level A Compliance

# High-level Compliance Tests for Guideline 1.3 - Adaptable
Verify Adaptable Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level A Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level AA Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level AAA Compliance

# High-level Compliance Tests for Guideline 1.4 - Distinguishable
Verify Distinguishable Compliance
    Run Keyword And Continue On Failure    Test Distinguishable Level A Compliance
    Run Keyword And Continue On Failure    Test Distinguishable Level AA Compliance
    Run Keyword And Continue On Failure    Test Distinguishable Level AAA Compliance

#Test single keyword
Test Singular Keyword
    Run Keyword And Continue On Failure    Test Use Of Color

#Image recognition image testing
Test Image keywords
    Run Keyword And Continue On Failure    Test Images Of Text No Exception
    Run Keyword And Continue On Failure    Test Images Of Text
    Run Keyword And Continue On Failure    Test Contrast Enhanced
    Run Keyword And Continue On Failure    Test Contrast Minimum
    Run Keyword And Continue On Failure    Test Use Of Color

*** Keywords ***
##                           ##
##    Text Alternatives      ##
##                           ##

Test Non Text Content
    ${issues}=    Check1_1_1_NonTextContent    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Non-text content issues found

Test Text Alternatives Level A Compliance
    ${compliance}=    VerifyGuideline1_1_ComplianceA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

##                 ##
##    Adaptable    ##
##                 ##

Test Info And Relationships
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

Test Orientation
    ${issues}=    Check1_3_4_Orientation    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Orientation issues found

Test Input Purpose
    ${issues}=    Check1_3_5_InputPurpose    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Input purpose issues found

Test Identify Purpose
    ${issues}=    Check1_3_6_IdentifyPurpose    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Identify purpose issues found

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

##                       ##
##    Distinguishable    ##
##                       ##

Test Use Of Color
    New Page     url=${URL}  
    ${Screenshot}=    Take Screenshot  
    ${issues}=    Check1_4_1_UseOfColor    api_key=${CLAUDE_API_KEY}    screenshot=${Screenshot}
    Take Screenshot
    Log    ${issues}
    Should Be Empty    ${issues}    Use of color issues found

Test Audio Control
    ${issues}=    Check1_4_2_AudioControl    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Audio control issues found

Test Contrast Minimum
    ${issues}=    Check1_4_3_ContrastMinimum    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Contrast minimum issues found

Test Resize Text
    ${issues}=    Check1_4_4_ResizeText    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Resize text issues found

Test Images Of Text
    ${issues}=    Check1_4_5_ImagesOfText    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Images of text issues found

Test Contrast Enhanced
    ${issues}=    Check1_4_6_ContrastEnhanced    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Text contrast issues found

Test Visual Presentation
    ${issues}=    Check1_4_8_VisualPresentation    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Visual presentation issues found

Test Images Of Text No Exception
    ${issues}=    Check1_4_9_ImagesOfTextNoException    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${issues}
    Should Be Empty    ${issues}    Images of text issues found

Test Reflow
    ${issues}=    Check1_4_10_Reflow    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Reflow issues found

Test Non Text Contrast
    ${issues}=    Check1_4_11_NonTextContrast    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Non-text contrast issues found

Test Text Spacing
    ${issues}=    Check1_4_12_TextSpacing    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Text spacing issues found

Test Content On Hover Or Focus
    ${issues}=    Check1_4_13_ContentOnHoverOrFocus    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Content on hover or focus issues found

Test Distinguishable Level A Compliance
    ${compliance}=    VerifyGuideline1_4_ComplianceA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Distinguishable Level AA Compliance
    ${compliance}=    VerifyGuideline1_4_ComplianceAA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Distinguishable Level AAA Compliance
    ${compliance}=    VerifyGuideline1_4_ComplianceAAA    source=${URL}    api_key=${CLAUDE_API_KEY}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]