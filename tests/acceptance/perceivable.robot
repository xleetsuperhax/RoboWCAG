*** Settings ***
Documentation     Test for WCAG 2.1 Perceivable criteria (Guideline 1.1 to 1.4)

Library    Browser
Library    RoboWCAG.perceivable.text_alternatives
Library    RoboWCAG.perceivable.adaptable
Library    RoboWCAG.perceivable.distinguishable

*** Variables ***
${URL}=    https://ttbasics.com/4G_example.html
#https://www.york.ac.uk/teaching/cws/wws/webpage1.html
#https://ttbasics.com/4G_example.html
#Change this URL to the website you want to test, leaving this empty / removing this variable will test the current page in focus

#IMPORTANT: Do not put quotation marks ("" or '' when defining the level (A, AA or AAA))
${COMPLIANCE_LEVEL}=    AA
${CLAUDE_API_KEY}=    ${EMPTY}  # Set this to your API key if available

*** Test Cases ***
# High-level Compliance Tests for Guideline 1.1 - Text Alternatives
Verify Text Alternatives Compliance
    Run Keyword And Continue On Failure    Test Text Alternatives Level A Compliance
    Generate Text Alternatives Compliance Report

# High-level Compliance Tests for Guideline 1.3 - Adaptable
Verify Adaptable Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level A Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level AA Compliance
    Run Keyword And Continue On Failure    Test Adaptable Level AAA Compliance
    Generate Adaptable Compliance Report

# High-level Compliance Tests for Guideline 1.4 - Distinguishable
Verify Distinguishable Compliance
    Run Keyword And Continue On Failure    Test Distinguishable Level A Compliance
    Run Keyword And Continue On Failure    Test Distinguishable Level AA Compliance
    Run Keyword And Continue On Failure    Test Distinguishable Level AAA Compliance
    Generate Distinguishable Compliance Report

# Specific Text Alternatives Criteria Tests (Guideline 1.1)
Test Non Text Content
    ${issues}=    Check1_1_1_NonTextContent    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Non-text content issues found

Test Image Alt Text
    ${issues}=    CheckImageAltText    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Image alt text issues found

Test Multimedia Alternatives
    ${issues}=    CheckMultimediaAlternatives    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Multimedia alternatives issues found

Test Iframe Alternatives
    ${issues}=    CheckIframeAlternatives    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Iframe alternatives issues found

# Specific Adaptable Criteria Tests (Guideline 1.3)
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

# Specific Distinguishable Criteria Tests (Guideline 1.4)
Test Use Of Color
    ${issues}=    Check1_4_1_UseOfColor    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Use of color issues found

Test Audio Control
    ${issues}=    Check1_4_2_AudioControl    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Audio control issues found

Test Contrast Minimum
    ${issues}=    Check1_4_3_ContrastMinimum    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Contrast minimum issues found

Test Resize Text
    ${issues}=    Check1_4_4_ResizeText    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Resize text issues found

Test Images Of Text
    ${issues}=    Check1_4_5_ImagesOfText    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Images of text issues found

Test Contrast Enhanced
    Run Keyword If    '${COMPLIANCE_LEVEL}' == 'AAA'    Test Contrast Enhanced AAA
    
Test Visual Presentation
    Run Keyword If    '${COMPLIANCE_LEVEL}' == 'AAA'    Test Visual Presentation AAA
    
Test Images Of Text No Exception
    Run Keyword If    '${COMPLIANCE_LEVEL}' == 'AAA'    Test Images Of Text No Exception AAA
    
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

*** Keywords ***
##                           ##
##    Text Alternatives     ##
##                           ##

Test Text Alternatives Level A Compliance
    ${compliance}=    VerifyGuideline1_1_ComplianceA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Text Alternatives Compliance Report
    ${report}=    Generate1_1_ComplianceReport    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}

##                 ##
##    Adaptable    ##
##                 ##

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

##                       ##
##    Distinguishable    ##
##                       ##

Test Distinguishable Level A Compliance
    ${compliance}=    VerifyGuideline1_4_ComplianceA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Distinguishable Level AA Compliance
    ${compliance}=    VerifyGuideline1_4_ComplianceAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Test Distinguishable Level AAA Compliance
    ${compliance}=    VerifyGuideline1_4_ComplianceAAA    source=${URL}
    Log    ${compliance}
    Should Be True    ${compliance}[overall_pass]

Generate Distinguishable Compliance Report
    ${report}=    Generate1_4_ComplianceReport    source=${URL}    level=${COMPLIANCE_LEVEL}
    Log    ${report}

# AAA level test keywords
Test Contrast Enhanced AAA
    ${issues}=    Check1_4_6_ContrastEnhanced    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Contrast enhanced issues found

Test Visual Presentation AAA
    ${issues}=    Check1_4_8_VisualPresentation    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Visual presentation issues found

Test Images Of Text No Exception AAA
    ${issues}=    Check1_4_9_ImagesOfTextNoException    source=${URL}
    Log    ${issues}
    Should Be Empty    ${issues}    Images of text no exception issues found