# Understandable Guidelines

Information and the operation of the user interface must be understandable.

## Guideline 3.1: Readable

Make text content readable and understandable.

### Success Criterion 3.1.1: Language of Page (Level A)

The default human language of each Web page can be programmatically determined.

#### Robot Framework Keyword

```robot
Check3_1_1_LanguageOfPage
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check3_1_1_LanguageOfPage    url=https://example.com
```

#### What It Checks

- Presence of lang attribute on `<html>` element
- Valid BCP 47 language code format
- Non-empty language code
- Proper language specification

#### Common Issues Found

- Missing lang attribute on html element
- Invalid language codes
- Generic or incorrect language codes
- Empty lang attributes

### Success Criterion 3.1.2: Language of Parts (Level AA)

The human language of each passage or phrase in the content can be programmatically determined.

**Note:** Full functionality requires an API key for language detection.

#### Robot Framework Keyword

```robot
Check3_1_2_LanguageOfParts
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check3_1_2_LanguageOfParts    url=https://example.com    api_key=${API_KEY}
```

#### What It Checks

- Lang attributes on elements with foreign language content
- Proper language specification for passages
- Language switching within content
- Quotes and phrases in different languages

### Success Criterion 3.1.3: Unusual Words (Level AAA)

A mechanism is available for identifying specific definitions of words or phrases used in an unusual or restricted way, including idioms and jargon.

**Note:** Requires an API key for advanced text analysis.

#### Robot Framework Keyword

```robot
Check3_1_3_UnusualWords
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check3_1_3_UnusualWords    url=https://example.com    api_key=${API_KEY}
```

### Success Criterion 3.1.4: Abbreviations (Level AAA)

A mechanism for identifying the expanded form or meaning of abbreviations is available.

#### Robot Framework Keyword

```robot
Check3_1_4_Abbreviations
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_1_4_Abbreviations    url=https://example.com
```

#### What It Checks

- `<abbr>` elements with title attributes
- Abbreviations without definitions
- Acronyms requiring explanation
- First use of abbreviations with definitions

### Success Criterion 3.1.5: Reading Level (Level AAA)

When text requires reading ability more advanced than the lower secondary education level, supplemental content or an alternative version is available.

**Note:** Requires an API key for readability analysis.

#### Robot Framework Keyword

```robot
Check3_1_5_ReadingLevel
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check3_1_5_ReadingLevel    url=https://example.com    api_key=${API_KEY}
```

### Success Criterion 3.1.6: Pronunciation (Level AAA)

A mechanism is available for identifying specific pronunciation of words where meaning of the words is ambiguous without knowing the pronunciation.

#### Robot Framework Keyword

```robot
Check3_1_6_Pronunciation
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_1_6_Pronunciation    url=https://example.com
```

### Aggregate Level Checks

```robot
# Check all Level A criteria for Readable
CheckReadableLevelA    url=https://example.com

# Check all Level AA criteria for Readable (includes A)
CheckReadableLevelAA    url=https://example.com    api_key=${API_KEY}

# Check all Level AAA criteria for Readable (includes A and AA)
CheckReadableLevelAAA    url=https://example.com    api_key=${API_KEY}
```

---

## Guideline 3.2: Predictable

Make Web pages appear and operate in predictable ways.

### Success Criterion 3.2.1: On Focus (Level A)

When any user interface component receives focus, it does not initiate a change of context.

#### Robot Framework Keyword

```robot
Check3_2_1_OnFocus
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_2_1_OnFocus    url=https://example.com
```

#### What It Checks

- Focus events that trigger navigation
- Focus events that submit forms
- Focus events that open new windows
- Automatic form submission on focus
- Unexpected context changes on focus

### Success Criterion 3.2.2: On Input (Level A)

Changing the setting of any user interface component does not automatically cause a change of context unless the user has been advised of the behavior before using the component.

#### Robot Framework Keyword

```robot
Check3_2_2_OnInput
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_2_2_OnInput    url=https://example.com
```

#### What It Checks

- Select dropdowns with auto-submit
- Radio buttons triggering navigation
- Checkboxes causing context changes
- Input fields with automatic submission
- Absence of submit buttons

### Success Criterion 3.2.3: Consistent Navigation (Level AA)

Navigational mechanisms that are repeated on multiple Web pages occur in the same relative order each time they are repeated.

#### Robot Framework Keyword

```robot
Check3_2_3_ConsistentNavigation
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_2_3_ConsistentNavigation    url=https://example.com
```

### Success Criterion 3.2.4: Consistent Identification (Level AA)

Components that have the same functionality are identified consistently.

#### Robot Framework Keyword

```robot
Check3_2_4_ConsistentIdentification
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_2_4_ConsistentIdentification    url=https://example.com
```

#### What It Checks

- Inconsistent icon usage
- Different labels for same functionality
- Varying button text for identical actions
- Inconsistent form field labels

### Success Criterion 3.2.5: Change on Request (Level AAA)

Changes of context are initiated only by user request or a mechanism is available to turn off such changes.

#### Robot Framework Keyword

```robot
Check3_2_5_ChangeOnRequest
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_2_5_ChangeOnRequest    url=https://example.com
```

---

## Guideline 3.3: Input Assistance

Help users avoid and correct mistakes.

### Success Criterion 3.3.1: Error Identification (Level A)

If an input error is automatically detected, the item that is in error is identified and the error is described to the user in text.

**Note:** Full functionality requires an API key for form analysis.

#### Robot Framework Keyword

```robot
Check3_3_1_ErrorIdentification
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check3_3_1_ErrorIdentification    url=https://example.com    api_key=${API_KEY}
```

#### What It Checks

- Form validation error messages
- Required field indicators
- Error message associations with fields
- aria-invalid attributes
- aria-describedby for error messages
- Visual error indicators

### Success Criterion 3.3.2: Labels or Instructions (Level A)

Labels or instructions are provided when content requires user input.

#### Robot Framework Keyword

```robot
Check3_3_2_LabelsOrInstructions
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_3_2_LabelsOrInstructions    url=https://example.com
```

#### What It Checks

- Form inputs with labels
- Label associations (for/id)
- Placeholder as sole label (anti-pattern)
- Required field indicators
- Format instructions
- Input constraints

### Success Criterion 3.3.3: Error Suggestion (Level AA)

If an input error is automatically detected and suggestions for correction are known, then the suggestions are provided to the user.

**Note:** Full functionality requires an API key.

#### Robot Framework Keyword

```robot
Check3_3_3_ErrorSuggestion
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}    api_key=${EMPTY}
    
*** Example ***
Check3_3_3_ErrorSuggestion    url=https://example.com    api_key=${API_KEY}
```

#### What It Checks

- Error messages with correction suggestions
- Format examples for invalid input
- Helpful error messages
- Constructive feedback

### Success Criterion 3.3.4: Error Prevention (Legal, Financial, Data) (Level AA)

For Web pages that cause legal commitments or financial transactions, submissions can be reversed, checked, or confirmed.

#### Robot Framework Keyword

```robot
Check3_3_4_ErrorPreventionLegal
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_3_4_ErrorPreventionLegal    url=https://example.com
```

#### What It Checks

- Confirmation pages before submission
- Review and edit capability
- Reversible submissions
- Explicit confirmation checkboxes
- Warning messages for critical actions

### Success Criterion 3.3.5: Help (Level AAA)

Context-sensitive help is available.

#### Robot Framework Keyword

```robot
Check3_3_5_Help
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_3_5_Help    url=https://example.com
```

#### What It Checks

- Help links or buttons
- Context-sensitive help content
- Tooltips and help text
- Instructions near complex inputs

### Success Criterion 3.3.6: Error Prevention (All) (Level AAA)

For Web pages that require the user to submit information, submissions can be reversed, checked, or confirmed.

#### Robot Framework Keyword

```robot
Check3_3_6_ErrorPreventionAll
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check3_3_6_ErrorPreventionAll    url=https://example.com
```

### Aggregate Level Checks

```robot
# Check all Level A criteria for Input Assistance
CheckInputAssistanceLevelA    url=https://example.com

# Check all Level AA criteria for Input Assistance (includes A)
CheckInputAssistanceLevelAA    url=https://example.com    api_key=${API_KEY}

# Check all Level AAA criteria for Input Assistance (includes A and AA)
CheckInputAssistanceLevelAAA    url=https://example.com    api_key=${API_KEY}
```

---

## Return Format

All check functions return a list of dictionaries with the following structure:

```python
[
    {
        'criterion': '3.1.1',
        'criterion_name': 'Language of Page',
        'level': 'A',
        'element_info': '<html>',
        'issue': 'Missing lang attribute on html element',
        'recommendation': 'Add lang attribute to html element (e.g., <html lang="en">)'
    }
]
```