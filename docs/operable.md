# Operable Guidelines

User interface components and navigation must be operable.

## Guideline 2.1: Keyboard Accessible

Make all functionality available from a keyboard.

### Success Criterion 2.1.1: Keyboard (Level A)

All functionality of the content is operable through a keyboard interface without requiring specific timings for individual keystrokes.

#### Robot Framework Keyword

```robot
Check2_1_1_KeyboardOperable
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_1_1_KeyboardOperable    url=https://example.com
```

#### What It Checks

- Interactive elements without keyboard access
- Elements with click handlers but no keyboard handlers
- Custom controls without proper keyboard support
- Missing tabindex on interactive elements
- Div/span elements with onclick handlers
- Elements that require mouse-only interaction

### Success Criterion 2.1.2: No Keyboard Trap (Level A)

If keyboard focus can be moved to a component of the page using a keyboard interface, then focus can be moved away from that component using only a keyboard interface.

#### Robot Framework Keyword

```robot
Check2_1_2_NoKeyboardTrap
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_1_2_NoKeyboardTrap    url=https://example.com
```

#### What It Checks

- Modal dialogs without proper focus management
- Custom widgets that trap keyboard focus
- Elements with tabindex=-1 that shouldn't be
- Focus loops within components
- Missing escape mechanisms

### Success Criterion 2.1.3: Keyboard (No Exception) (Level AAA)

All functionality of the content is operable through a keyboard interface without requiring specific timings for individual keystrokes.

#### Robot Framework Keyword

```robot
Check2_1_3_KeyboardNoException
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_1_3_KeyboardNoException    url=https://example.com
```

### Success Criterion 2.1.4: Character Key Shortcuts (Level A)

If a keyboard shortcut is implemented using only letter, punctuation, number, or symbol characters, then at least one of the following is true: shortcut can be turned off, remapped, or is only active when focused.

#### Robot Framework Keyword

```robot
Check2_1_4_CharacterKeyShortcuts
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_1_4_CharacterKeyShortcuts    url=https://example.com
```

### Aggregate Level Checks

```robot
# Check all Level A criteria for Keyboard Accessible
CheckKeyboardAccessibilityLevelA    url=https://example.com

# Check all Level AA criteria (same as A for this guideline)
CheckKeyboardAccessibilityLevelAA    url=https://example.com

# Check all Level AAA criteria
CheckKeyboardAccessibilityLevelAAA    url=https://example.com
```

## Guideline 2.4: Navigable

Provide ways to help users navigate, find content, and determine where they are.

### Success Criterion 2.4.1: Bypass Blocks (Level A)

A mechanism is available to bypass blocks of content that are repeated on multiple Web pages.

#### Robot Framework Keyword

```robot
Check2_4_1_BypassBlocks
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_1_BypassBlocks    url=https://example.com
```

#### What It Checks

- Skip navigation links
- ARIA landmarks
- Proper heading structure
- Main content landmarks

### Success Criterion 2.4.2: Page Titled (Level A)

Web pages have titles that describe topic or purpose.

#### Robot Framework Keyword

```robot
Check2_4_2_PageTitled
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_2_PageTitled    url=https://example.com
```

#### What It Checks

- Presence of `<title>` element
- Non-empty title content
- Descriptive and meaningful titles
- Unique titles per page

### Success Criterion 2.4.4: Link Purpose (In Context) (Level A)

The purpose of each link can be determined from the link text alone or from the link text together with its programmatically determined link context.

#### Robot Framework Keyword

```robot
Check2_4_4_LinkPurpose
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_4_LinkPurpose    url=https://example.com
```

#### What It Checks

- Generic link text ("click here", "read more")
- Links with only icon/image content
- Links without accessible names
- Duplicate link texts with different destinations

### Success Criterion 2.4.5: Multiple Ways (Level AA)

More than one way is available to locate a Web page within a set of Web pages.

#### Robot Framework Keyword

```robot
Check2_4_5_MultipleWays
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_5_MultipleWays    url=https://example.com
```

### Success Criterion 2.4.6: Headings and Labels (Level AA)

Headings and labels describe topic or purpose.

#### Robot Framework Keyword

```robot
Check2_4_6_HeadingsAndLabels
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_6_HeadingsAndLabels    url=https://example.com
```

#### What It Checks

- Empty headings
- Generic headings ("Section 1")
- Descriptive form labels
- Label clarity and specificity

### Success Criterion 2.4.7: Focus Visible (Level AA)

Any keyboard operable user interface has a mode of operation where the keyboard focus indicator is visible.

#### Robot Framework Keyword

```robot
Check2_4_7_FocusVisible
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_7_FocusVisible    url=https://example.com
```

#### What It Checks

- CSS that removes focus outlines
- outline: none without alternatives
- Custom focus indicators
- Focus visibility in high contrast mode


### Success Criterion 2.4.8: Location (Level AAA)

Information about the user's location within a set of Web pages is available.

#### Robot Framework Keyword

```robot
Check2_4_8_Location
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_8_Location    url=https://example.com
```

#### What It Checks

- Presence of breadcrumb navigation
- Site map availability
- Visual indicators of current location
- Navigation highlighting current page
- Hierarchical page structure indicators

### Success Criterion 2.4.9: Link Purpose (Link Only) (Level AAA)

A mechanism is available to allow the purpose of each link to be identified from link text alone.

#### Robot Framework Keyword

```robot
Check2_4_9_LinkPurposeLinkOnly
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_9_LinkPurposeLinkOnly    url=https://example.com
```

#### What It Checks

- Links with empty text
- Very short link text (≤4 characters)
- Generic link text ("click here", "read more", "more")
- Links where text is just a URL
- Non-descriptive link text
- Links requiring surrounding context to understand

### Success Criterion 2.4.10: Section Headings (Level AAA)

Section headings are used to organize the content.

#### Robot Framework Keyword

```robot
Check2_4_10_SectionHeadings
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check2_4_10_SectionHeadings    url=https://example.com
```

#### What It Checks

- Presence of heading elements (h1-h6)
- Sections without headings
- Heading hierarchy (no skipped levels)
- Logical heading structure
- Article and section elements with headings

### Aggregate Level Checks

```robot
# Check all Level A criteria for Navigable
VerifyGuideline2_4_ComplianceA    url=https://example.com

# Check all Level AA criteria for Navigable (includes A)
VerifyGuideline2_4_ComplianceAA    url=https://example.com

# Check all Level AAA criteria for Navigable (includes A and AA)
VerifyGuideline2_4_ComplianceAAA    url=https://example.com
```
---
## Return Format

All check functions return a list of dictionaries with the following structure:

```python
[
    {
        'criterion': '2.1.1',
        'criterion_name': 'Keyboard',
        'level': 'A',
        'element_info': '<div onclick="...">Click me</div>',
        'issue': 'Interactive element without keyboard access',
        'recommendation': 'Add keyboard event handlers or use semantic button element'
    }
]
```
