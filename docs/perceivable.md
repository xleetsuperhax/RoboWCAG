# Perceivable Guidelines

Information and user interface components must be presentable to users in ways they can perceive.

## Guideline 1.1: Text Alternatives

Provide text alternatives for any non-text content so that it can be changed into other forms people need, such as large print, braille, speech, symbols or simpler language.

### Success Criterion 1.1.1: Non-text Content (Level A)

All non-text content that is presented to the user has a text alternative that serves the equivalent purpose.


#### Robot Framework Keywords

##### Main Check Function

```robot
Check1_1_1_NonTextContent
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check1_1_1_NonTextContent    url=https://example.com
```

##### Specialized Check Functions which comprise Check1_1_1NonTextContent

```robot
# Check only images
CheckImageAltText    url=https://example.com

# Check multimedia (audio/video)
CheckMultimediaAlternatives    url=https://example.com

# Check iframes
CheckIframeAlternatives    url=https://example.com

# Check CAPTCHA implementations
CheckCaptchaAlternatives    url=https://example.com
```

## Guideline 1.3: Adaptable

Create content that can be presented in different ways (for example simpler layout) without losing information or structure.

### Success Criterion 1.3.1: Info and Relationships (Level A)

Information, structure, and relationships conveyed through presentation can be programmatically determined or are available in text.

#### Robot Framework Keyword

```robot
Check1_3_1_InfoAndRelationships
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_3_1_InfoAndRelationships    url=https://example.com
```

#### What It Checks

- Form labels properly associated with inputs
- Table headers properly defined
- Heading hierarchy and structure
- List structure (ul, ol, dl)
- Semantic HTML usage
- ARIA labels and roles
- Landmark regions

### Success Criterion 1.3.2: Meaningful Sequence (Level A)

When the sequence in which content is presented affects its meaning, a correct reading sequence can be programmatically determined.

#### Robot Framework Keyword

```robot
Check1_3_2_MeaningfulSequence
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_3_2_MeaningfulSequence    url=https://example.com
```

#### What It Checks

- Tab order matches visual order
- CSS positioning doesn't break reading order
- Floated elements maintain logical sequence
- Flex/grid layouts preserve content order

### Success Criterion 1.3.3: Sensory Characteristics (Level A)

Instructions provided for understanding and operating content do not rely solely on sensory characteristics of components.

#### Robot Framework Keyword

```robot
Check1_3_3_SensoryCharacteristics
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_3_3_SensoryCharacteristics    url=https://example.com
```

#### What It Checks

- Instructions referencing shape only ("Click the round button")
- Instructions referencing size only ("Click the large button")
- Instructions referencing location only ("Click the button on the right")
- Instructions referencing color only ("Click the red button")
- Instructions referencing sound only ("Wait for the beep")

### Success Criterion 1.3.4: Orientation (Level AA)

Content does not restrict its view and operation to a single display orientation, unless a specific display orientation is essential.

#### Robot Framework Keyword

```robot
Check1_3_4_Orientation
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_3_4_Orientation    url=https://example.com
```

### Success Criterion 1.3.5: Identify Input Purpose (Level AA)

The purpose of each input field collecting information about the user can be programmatically determined.

#### Robot Framework Keyword

```robot
Check1_3_5_IdentifyInputPurpose
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_3_5_IdentifyInputPurpose    url=https://example.com
```

#### What It Checks

- Autocomplete attributes on user information fields
- Proper autocomplete tokens (name, email, tel, etc.)
- Input types matching their purpose

### Success Criterion 1.3.6: Identify Purpose (Level AAA)

In content implemented using markup languages, the purpose of User Interface Components, icons, and regions can be programmatically determined.

#### Robot Framework Keyword

```robot
Check1_3_6_IdentifyPurpose
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_3_6_IdentifyPurpose    url=https://example.com
```

### Aggregate Level Checks

```robot
# Check all Level A criteria for Adaptable
VerifyGuideline1_3_ComplianceA    url=https://example.com

# Check all Level AA criteria for Adaptable (includes A)
VerifyGuideline1_3_ComplianceAA   url=https://example.com

# Check all Level AAA criteria for Adaptable (includes A and AA)
VerifyGuideline1_3_ComplianceAA    url=https://example.com
```

---

## Guideline 1.4: Distinguishable

Make it easier for users to see and hear content including separating foreground from background.

### Success Criterion 1.4.1: Use of Color (Level A)

Color is not used as the only visual means of conveying information, indicating an action, prompting a response, or distinguishing a visual element.

#### Robot Framework Keyword

```robot
Check1_4_1_UseOfColor
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_4_1_UseOfColor    url=https://example.com
```

### Success Criterion 1.4.2: Audio Control (Level A)

If any audio on a Web page plays automatically for more than 3 seconds, either a mechanism is available to pause or stop the audio, or a mechanism is available to control audio volume independently from the overall system volume level.

#### Robot Framework Keyword

```robot
Check1_4_2_AudioControl
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_4_2_AudioControl    url=https://example.com
```

### Success Criterion 1.4.3: Contrast (Minimum) (Level AA)

The visual presentation of text and images of text has a contrast ratio of at least 4.5:1, except for large text (3:1), incidental text, and logos.

**Note:** This check requires an API key for full functionality or a screenshot for visual analysis.

#### Robot Framework Keyword

```robot
Check1_4_3_ContrastMinimum
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}    screenshot=${EMPTY}
    
*** Example ***
Check1_4_3_ContrastMinimum    url=https://example.com    api_key=${API_KEY}
```

### Success Criterion 1.4.4: Resize Text (Level AA)

Except for captions and images of text, text can be resized without assistive technology up to 200 percent without loss of content or functionality.

#### Robot Framework Keyword

```robot
Check1_4_4_ResizeText
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_4_4_ResizeText    url=https://example.com
```

### Success Criterion 1.4.5: Images of Text (Level AA)

If the technologies being used can achieve the visual presentation, text is used to convey information rather than images of text.

#### Robot Framework Keyword

```robot
Check1_4_5_ImagesOfText
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check1_4_5_ImagesOfText    url=https://example.com    api_key=${API_KEY}
```

### Success Criterion 1.4.6: Contrast (Enhanced) (Level AAA)

The visual presentation of text and images of text has a contrast ratio of at least 7:1, except for large text (at least 4.5:1), incidental text, and logos.

**Note:** This is a stricter version of 1.4.3 (Contrast Minimum). Requires API key or screenshot for full functionality.

#### Robot Framework Keyword

```robot
Check1_4_6_ContrastEnhanced
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}    screenshot=${EMPTY}
    
*** Example ***
Check1_4_6_ContrastEnhanced    url=https://example.com    api_key=${API_KEY}
```

#### What It Checks

- Text with contrast ratio less than 7:1 (normal text)
- Large text with contrast ratio less than 4.5:1
- Elements with medium gray text colors
- Light text on light backgrounds
- Dark text on dark backgrounds

### Success Criterion 1.4.8: Visual Presentation (Level AAA)

For the visual presentation of blocks of text, a mechanism is available to achieve proper formatting and readability.

#### Robot Framework Keyword

```robot
Check1_4_8_VisualPresentation
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_4_8_VisualPresentation    url=https://example.com
```

#### What It Checks

- Line width exceeding 80 characters (40 for CJK)
- Justified text alignment
- Line spacing less than 1.5
- Paragraph spacing less than 1.5 times line spacing
- Fixed width containers preventing text reflow
- User control of foreground and background colors

### Success Criterion 1.4.9: Images of Text (No Exception) (Level AAA)

Images of text are only used for pure decoration or where a particular presentation of text is essential to the information being conveyed (e.g., logos).

**Note:** This is a stricter version of 1.4.5 with no exceptions beyond decoration and essential presentation. Requires API key for image analysis.

#### Robot Framework Keyword

```robot
Check1_4_9_ImagesOfTextNoException
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check1_4_9_ImagesOfTextNoException    url=https://example.com    api_key=${API_KEY}
```

#### What It Checks

- Any images containing text
- Screenshots with text
- Images of styled text (even if styling is "essential")
- Decorative images (allowed exception)
- Logos (allowed exception)

### Success Criterion 1.4.10: Reflow (Level AA)

Content can be presented without loss of information or functionality, and without requiring scrolling in two dimensions for viewport sizes of 320 CSS pixels (equivalent to 400% zoom).

#### Robot Framework Keyword

```robot
Check1_4_10_Reflow
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_4_10_Reflow    url=https://example.com
```

### Success Criterion 1.4.11: Non-text Contrast (Level AA)

The visual presentation of UI components and graphical objects has a contrast ratio of at least 3:1 against adjacent colors.

#### Robot Framework Keyword

```robot
Check1_4_11_NonTextContrast
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    screenshot=${EMPTY}
    
*** Example ***
Check1_4_11_NonTextContrast    url=https://example.com
```

### Success Criterion 1.4.12: Text Spacing (Level AA)

No loss of content or functionality occurs when line height, paragraph spacing, letter spacing, and word spacing are adjusted.

#### Robot Framework Keyword

```robot
Check1_4_12_TextSpacing
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_4_12_TextSpacing    url=https://example.com
```

### Success Criterion 1.4.13: Content on Hover or Focus (Level AA)

Where receiving and then removing pointer hover or keyboard focus triggers additional content to become visible and then hidden, the additional content is dismissible, hoverable, and persistent.

#### Robot Framework Keyword

```robot
Check1_4_13_ContentOnHoverOrFocus
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check1_4_13_ContentOnHoverOrFocus    url=https://example.com
```

### Aggregate Level Checks

```robot
# Check all Level A criteria for Distinguishable
VerifyGuideline1_4_ComplianceA    url=https://example.com    api_key=${API_KEY}

# Check all Level AA criteria for Distinguishable (includes A)
VerifyGuideline1_4_ComplianceAA    url=https://example.com    api_key=${API_KEY}

# Check all Level AAA criteria for Distinguishable (includes A and AA)
VerifyGuideline1_4_ComplianceAAA    url=https://example.com    api_key=${API_KEY}
```

---
## Return Format

All check functions return a list of dictionaries with the following structure:

```python
[
    {
        'criterion': '1.1.1',
        'criterion_name': 'Non-text Content',
        'level': 'A',
        'element_info': '<img src="..." />',
        'issue': 'Image missing alt attribute',
        'recommendation': 'Add an alt attribute describing the image content'
    }
]
```
