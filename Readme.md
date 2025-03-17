# WCAG Test Library

A Python library for testing web content against the Web Content Accessibility Guidelines (WCAG) 2.1. This library provides automated testing tools to help identify potential accessibility issues in web applications.

## Features

- Tests web content against WCAG 2.1 success criteria
- Organized by WCAG principles: Perceivable, Operable, Understandable, Robust
- Provides both Python API and Robot Framework keywords
- Comprehensive reporting of accessibility issues
- Configurable testing levels (A, AA, AAA)

## Installation

```bash
pip install wcag-test-library
```

Or install from the source:

```bash
git clone https://github.com/yourusername/wcag_test_library.git
cd wcag_test_library
pip install -e .
```

## Quick Start

### Python API

```python
from WCAGLibrary.operable import keyboard_accessible

# Analyze a web page
html_content = """<html><body><div onclick="doSomething()">Click me</div></body></html>"""
results = keyboard_accessible.analyze_keyboard_accessibility(html_content)

# Generate a report
report = keyboard_accessible.generate_accessibility_report(html_content, include_html=True)
print(report)
```

### Robot Framework

```robotframework
*** Settings ***
Library    WCAGLibrary.operable.keyboard_accessible
Library    WCAGLibrary.operable.navigable

*** Test Cases ***
Test Keyboard Accessibility Level A
    ${html}=    Get Page HTML    https://example.com
    ${compliance}=    Check Keyboard Accessibility Level A    ${html}
    Should Be True    ${compliance}[overall_pass]
```

## Structure

The library is organized according to the four main WCAG principles:

1. **Perceivable**: Information and user interface components must be presentable to users in ways they can perceive.
   - Text Alternatives
   - Time-based Media
   - Adaptable
   - Distinguishable

2. **Operable**: User interface components and navigation must be operable.
   - Keyboard Accessible
   - Enough Time
   - Seizures
   - Navigable
   - Input Modalities

3. **Understandable**: Information and the operation of the user interface must be understandable.
   - Readable
   - Predictable
   - Input Assistance

4. **Robust**: Content must be robust enough that it can be interpreted reliably by a wide variety of user agents, including assistive technologies.
   - Compatible

## License

MIT License