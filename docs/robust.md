# Robust Guidelines

Content must be robust enough that it can be interpreted by a wide variety of user agents, including assistive technologies.

## Guideline 4.1: Compatible

Maximize compatibility with current and future user agents, including assistive technologies.

### Success Criterion 4.1.1: Parsing (Level A)

In content implemented using markup languages, elements have complete start and end tags, elements are nested according to their specifications, elements do not contain duplicate attributes, and any IDs are unique.

#### Robot Framework Keyword

```robot
Check4_1_1_Parsing
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check4_1_1_Parsing    url=https://example.com
```

#### What It Checks

- Duplicate ID attributes
- Duplicate attributes on the same element
- Invalid HTML nesting
- Unclosed tags
- Malformed attributes
- Invalid element nesting (e.g., forms within forms)
- Proper list structure
- Valid definition lists

### Success Criterion 4.1.2: Name, Role, Value (Level A)

For all user interface components, the name and role can be programmatically determined; states, properties, and values that can be set by the user can be programmatically set; and notification of changes to these items is available to user agents, including assistive technologies.

#### Robot Framework Keyword

```robot
Check4_1_2_NameRoleValue
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check4_1_2_NameRoleValue    url=https://example.com
```

#### What It Checks

- Interactive elements with accessible names
- Proper ARIA roles
- Valid ARIA attributes
- Required ARIA attributes for roles
- aria-label or aria-labelledby on custom controls
- Form inputs with labels
- Buttons with text or aria-label
- Links with accessible text
- Custom widgets with proper ARIA

### Success Criterion 4.1.3: Status Messages (Level AA)

In content implemented using markup languages, status messages can be programmatically determined through role or properties such that they can be presented to the user by assistive technologies without receiving focus.

#### Robot Framework Keyword

```robot
Check4_1_3_StatusMessages
    [Arguments]    source=${None}    html_content=${EMPTY}    url=${EMPTY}
    
*** Example ***
Check4_1_3_StatusMessages    url=https://example.com
```

#### What It Checks

- Elements with status message roles
- aria-live regions
- role="status"
- role="alert"
- role="log"
- aria-live="polite" or "assertive"
- Dynamic content updates
- Success/error message announcements


### Aggregate Level Checks

```robot
# Check all Level A criteria for Compatible
VerifyGuideline4_1_ComplianceA    url=https://example.com

# Check all Level AA criteria for Compatible (includes A)
VerifyGuideline4_1_ComplianceAA    url=https://example.com
```

## Return Format

All check functions return a list of dictionaries with the following structure:

```python
[
    {
        'criterion': '4.1.1',
        'criterion_name': 'Parsing',
        'level': 'A',
        'element_info': '<div id="duplicate">',
        'issue': 'Duplicate ID found: duplicate',
        'recommendation': 'Ensure all IDs are unique within the page'
    }
]
```
